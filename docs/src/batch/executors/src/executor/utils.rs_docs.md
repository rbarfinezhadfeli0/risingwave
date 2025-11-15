# Documentation: utils.rs

## File Metadata
- **Path:** `src/batch/executors/src/executor/utils.rs`
- **Type:** .rs
- **Size:** 8659 characters, 291 lines
- **Language:** RS

## Original Source

```rs
// Copyright 2025 RisingWave Labs
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//     http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

use core::ops::{Bound, RangeBounds};

use futures::StreamExt;
use futures::stream::BoxStream;
use futures_async_stream::try_stream;
use itertools::Itertools;
use risingwave_common::array::DataChunk;
use risingwave_common::catalog::Schema;
use risingwave_common::row::{OwnedRow, Row};
use risingwave_common::types::DataType;
use risingwave_common::util::value_encoding::deserialize_datum;
use risingwave_pb::batch_plan::{PbScanRange, scan_range};
use risingwave_pb::plan_common::StorageTableDesc;
use risingwave_storage::StateStore;
use risingwave_storage::table::batch_table::BatchTable;

use crate::error::{BatchError, Result};
use crate::executor::{BoxedDataChunkStream, Executor};

pub type BoxedDataChunkListStream = BoxStream<'static, Result<Vec<DataChunk>>>;

/// Read at least `rows` rows.
#[try_stream(boxed, ok = Vec<DataChunk>, error = BatchError)]
pub async fn batch_read(mut stream: BoxedDataChunkStream, rows: usize) {
    let mut cnt = 0;
    let mut chunk_list = vec![];
    while let Some(build_chunk) = stream.next().await {
        let build_chunk = build_chunk?;
        cnt += build_chunk.cardinality();
        chunk_list.push(build_chunk);
        if cnt < rows {
            continue;
        } else {
            yield chunk_list;
            cnt = 0;
            chunk_list = vec![];
        }
    }
    if !chunk_list.is_empty() {
        yield chunk_list;
    }
}

pub struct BufferChunkExecutor {
    schema: Schema,
    chunk_list: Vec<DataChunk>,
}

impl Executor for BufferChunkExecutor {
    fn schema(&self) -> &Schema {
        &self.schema
    }

    fn identity(&self) -> &str {
        "BufferChunkExecutor"
    }

    fn execute(self: Box<Self>) -> BoxedDataChunkStream {
        self.do_execute()
    }
}

impl BufferChunkExecutor {
    pub fn new(schema: Schema, chunk_list: Vec<DataChunk>) -> Self {
        Self { schema, chunk_list }
    }

    #[try_stream(boxed, ok = DataChunk, error = BatchError)]
    async fn do_execute(self) {
        for chunk in self.chunk_list {
            yield chunk
        }
    }
}

pub struct DummyExecutor {
    pub schema: Schema,
}

impl Executor for DummyExecutor {
    fn schema(&self) -> &Schema {
        &self.schema
    }

    fn identity(&self) -> &str {
        "dummy"
    }

    fn execute(self: Box<Self>) -> BoxedDataChunkStream {
        DummyExecutor::do_nothing()
    }
}

impl DummyExecutor {
    #[try_stream(boxed, ok = DataChunk, error = BatchError)]
    async fn do_nothing() {}
}

pub struct WrapStreamExecutor {
    schema: Schema,
    stream: BoxedDataChunkStream,
}

impl WrapStreamExecutor {
    pub fn new(schema: Schema, stream: BoxedDataChunkStream) -> Self {
        Self { schema, stream }
    }
}

impl Executor for WrapStreamExecutor {
    fn schema(&self) -> &Schema {
        &self.schema
    }

    fn identity(&self) -> &str {
        "WrapStreamExecutor"
    }

    fn execute(self: Box<Self>) -> BoxedDataChunkStream {
        self.stream
    }
}

/// Range for batch scan.
pub struct ScanRange {
    /// The prefix of the primary key.
    pub pk_prefix: OwnedRow,

    /// The range bounds of the next column.
    pub next_col_bounds: (Bound<OwnedRow>, Bound<OwnedRow>),
}
impl ScanRange {
    /// Create a scan range from the prost representation.
    pub fn new(scan_range: PbScanRange, pk_types: Vec<DataType>) -> Result<Self> {
        let mut index = 0;
        let pk_prefix = OwnedRow::new(
            scan_range
                .eq_conds
                .iter()
                .map(|v| {
                    let ty = pk_types.get(index).unwrap();
                    index += 1;
                    deserialize_datum(v.as_slice(), ty)
                })
                .try_collect()?,
        );
        if scan_range.lower_bound.is_none() && scan_range.upper_bound.is_none() {
            return Ok(Self {
                pk_prefix,
                ..Self::full()
            });
        }

        let build_bound = |bound: &scan_range::Bound, mut index| -> Result<Bound<OwnedRow>> {
            let next_col_bounds = OwnedRow::new(
                bound
                    .value
                    .iter()
                    .map(|v| {
                        let ty = pk_types.get(index).unwrap();
                        index += 1;
                        deserialize_datum(v.as_slice(), ty)
                    })
                    .try_collect()?,
            );
            if bound.inclusive {
                Ok(Bound::Included(next_col_bounds))
            } else {
                Ok(Bound::Excluded(next_col_bounds))
            }
        };

        let next_col_bounds: (Bound<OwnedRow>, Bound<OwnedRow>) = match (
            scan_range.lower_bound.as_ref(),
            scan_range.upper_bound.as_ref(),
        ) {
            (Some(lb), Some(ub)) => (build_bound(lb, index)?, build_bound(ub, index)?),
            (None, Some(ub)) => (Bound::Unbounded, build_bound(ub, index)?),
            (Some(lb), None) => (build_bound(lb, index)?, Bound::Unbounded),
            (None, None) => unreachable!(),
        };
        Ok(Self {
            pk_prefix,
            next_col_bounds,
        })
    }

    /// Create a scan range for full table scan.
    pub fn full() -> Self {
        Self {
            pk_prefix: OwnedRow::default(),
            next_col_bounds: (Bound::Unbounded, Bound::Unbounded),
        }
    }

    pub fn convert_to_range_bounds<S: StateStore>(
        self,
        table: &BatchTable<S>,
    ) -> impl RangeBounds<OwnedRow> {
        let ScanRange {
            pk_prefix,
            next_col_bounds,
        } = self;

        // The len of a valid pk_prefix should be less than or equal pk's num.
        let order_type = table.pk_serializer().get_order_types()[pk_prefix.len()];
        let (start_bound, end_bound) = if order_type.is_ascending() {
            (next_col_bounds.0, next_col_bounds.1)
        } else {
            (next_col_bounds.1, next_col_bounds.0)
        };

        let start_bound_is_bounded = !matches!(start_bound, Bound::Unbounded);
        let end_bound_is_bounded = !matches!(end_bound, Bound::Unbounded);

        let build_bound = |other_bound_is_bounded: bool, bound, order_type_nulls| {
            match bound {
                Bound::Unbounded => {
                    if other_bound_is_bounded && order_type_nulls {
                        // `NULL`s are at the start bound side, we should exclude them to meet SQL semantics.
                        Bound::Excluded(OwnedRow::new(vec![None]))
                    } else {
                        // Both start and end are unbounded, so we need to select all rows.
                        Bound::Unbounded
                    }
                }
                Bound::Included(x) => Bound::Included(x),
                Bound::Excluded(x) => Bound::Excluded(x),
            }
        };
        let start_bound = build_bound(
            end_bound_is_bounded,
            start_bound,
            order_type.nulls_are_first(),
        );
        let end_bound = build_bound(
            start_bound_is_bounded,
            end_bound,
            order_type.nulls_are_last(),
        );
        (start_bound, end_bound)
    }
}

pub fn build_scan_ranges_from_pb(
    scan_ranges: &Vec<PbScanRange>,
    table_desc: &StorageTableDesc,
) -> Result<Vec<ScanRange>> {
    if scan_ranges.is_empty() {
        Ok(vec![ScanRange::full()])
    } else {
        Ok(scan_ranges
            .iter()
            .map(|scan_range| build_scan_range_from_pb(scan_range, table_desc))
            .try_collect()?)
    }
}

pub fn build_scan_range_from_pb(
    scan_range: &PbScanRange,
    table_desc: &StorageTableDesc,
) -> Result<ScanRange> {
    let pk_types = table_desc
        .pk
        .iter()
        .map(|order| {
            DataType::from(
                table_desc.columns[order.column_index as usize]
                    .column_type
                    .as_ref()
                    .unwrap(),
            )
        })
        .collect_vec();
    ScanRange::new(scan_range.clone(), pk_types)
}

```

## High-Level Overview

This file (`utils.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 291
- Total characters: 8659
- Identifiers found: 87

### Extracted Identifiers

The following 87 identifiers were extracted from this file:

- `BatchError`
- `BatchTable`
- `BoxStream`
- `BoxedDataChunkListStream`
- `BoxedDataChunkStream`
- `BufferChunkExecutor`
- `DataChunk`
- `DataType`
- `DummyExecutor`
- `Excluded`
- `Included`
- `OwnedRow`
- `PbScanRange`
- `RangeBounds`
- `RisingWave`
- `ScanRange`
- `Some`
- `StateStore`
- `StorageTableDesc`
- `StreamExt`
- `WrapStreamExecutor`
- `as_ref`
- `as_slice`
- `batch_plan`
- `batch_read`
- `batch_table`
- `build_bound`
- `build_chunk`
- `build_scan_range_from_pb`
- `build_scan_ranges_from_pb`
- `cardinality`
- `chunk_list`
- `clone`
- `collect_vec`
- `column_index`
- `column_type`
- `convert_to_range_bounds`
- `default`
- `deserialize_datum`
- `do_execute`
- `do_nothing`
- `end_bound`
- `end_bound_is_bounded`
- `eq_conds`
- `execute`
- `from`
- `full`
- `futures_async_stream`
- `get`
- `get_order_types`

_(... and 37 more)_

## Code Structure

### Functions/Methods (19 found)

- `batch_read()`
- `schema()`
- `identity()`
- `execute()`
- `new()`
- `do_execute()`
- `schema()`
- `identity()`
- `execute()`
- `do_nothing()`
- `new()`
- `schema()`
- `identity()`
- `execute()`
- `new()`
- `full()`
- `convert_to_range_bounds()`
- `build_scan_ranges_from_pb()`
- `build_scan_range_from_pb()`

### Types/Classes (4 found)

- `BufferChunkExecutor`
- `DummyExecutor`
- `WrapStreamExecutor`
- `ScanRange`

## Usage Notes

This file is part of the RisingWave distributed SQL database system. For specific usage:

1. Review the code comments within the source
2. Check related files in the same directory
3. Refer to the repository documentation

## Related Files

See the folder index for related files in the same directory.

## Testing

Refer to the repository's test suite for testing this component. Tests may be located in:
- `tests/` directory
- Inline tests (for Rust files: `#[cfg(test)]` modules)
- Separate test files following the language's conventions

---

*Generated by Repo Book Generator v1.0.0*

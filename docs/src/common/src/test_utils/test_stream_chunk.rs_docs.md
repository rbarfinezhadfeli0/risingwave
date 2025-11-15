# Documentation: test_stream_chunk.rs

## File Metadata
- **Path:** `src/common/src/test_utils/test_stream_chunk.rs`
- **Type:** .rs
- **Size:** 4808 characters, 180 lines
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

use std::sync::Arc;

use itertools::Itertools;

use crate::array::{I32Array, Op, StreamChunk};
use crate::catalog::{Field, Schema};
use crate::row::OwnedRow;
use crate::test_prelude::StreamChunkTestExt;
use crate::types::{DataType, Datum, ScalarImpl};

pub trait TestStreamChunk {
    fn stream_chunk(&self) -> StreamChunk;

    fn cardinality(&self) -> usize;

    fn schema(&self) -> Schema;

    fn pk_indices(&self) -> Vec<usize> {
        unimplemented!()
    }

    fn data_types(&self) -> Vec<DataType> {
        self.schema().data_types()
    }

    fn op_at(&self, idx: usize) -> Op;

    fn row_at(&self, idx: usize) -> OwnedRow;

    fn row_with_op_at(&self, idx: usize) -> (Op, OwnedRow) {
        (self.op_at(idx), self.row_at(idx))
    }

    fn value_at(&self, row_idx: usize, col_idx: usize) -> Datum {
        self.row_at(row_idx)[col_idx].clone()
    }
}

pub struct BigStreamChunk(StreamChunk);

impl BigStreamChunk {
    #[expect(clippy::if_same_then_else)]
    #[expect(clippy::needless_bool)]
    pub fn new(capacity: usize) -> Self {
        let ops = (0..capacity)
            .map(|i| {
                if i % 20 == 0 || i % 20 == 1 {
                    Op::UpdateDelete
                } else if i % 20 == 2 {
                    Op::UpdateInsert
                } else if i % 2 == 0 {
                    Op::Insert
                } else {
                    Op::Delete
                }
            })
            .collect_vec();

        let visibility = (0..capacity)
            .map(|i| {
                if i % 20 == 1 {
                    false
                } else if i % 20 == 10 {
                    false
                } else {
                    true
                }
            })
            .collect_vec()
            .into_iter()
            .collect();

        let col = Arc::new(I32Array::from_iter(std::iter::repeat_n(114_514, capacity)).into());

        let chunk = StreamChunk::with_visibility(ops, vec![col], visibility);

        Self(chunk)
    }
}

impl TestStreamChunk for BigStreamChunk {
    fn stream_chunk(&self) -> StreamChunk {
        self.0.clone()
    }

    fn cardinality(&self) -> usize {
        self.0.cardinality()
    }

    fn schema(&self) -> Schema {
        Schema::new(vec![Field::with_name(DataType::Int32, "v")])
    }

    fn op_at(&self, i: usize) -> Op {
        self.0.ops()[i]
    }

    fn row_at(&self, _idx: usize) -> OwnedRow {
        OwnedRow::new(vec![Some(ScalarImpl::Int32(114_514))])
    }
}

pub struct WhatEverStreamChunk;

impl TestStreamChunk for WhatEverStreamChunk {
    fn stream_chunk(&self) -> StreamChunk {
        StreamChunk::from_pretty(
            "   i    f       I
            +   1    4.0     5
            -   2    .       6
            +   .    3.5     7 D
            U-  3    2.2     8
            U+  4    1.8     9
        ",
        )
    }

    fn cardinality(&self) -> usize {
        4
    }

    fn pk_indices(&self) -> Vec<usize> {
        vec![0]
    }

    fn schema(&self) -> Schema {
        let field1 = Field::with_name(DataType::Int32, "pk");
        let field2 = Field::with_name(DataType::Float32, "v2");
        let field3 = Field::with_name(DataType::Int64, "v3");
        let fields = vec![field1, field2, field3];
        Schema::new(fields)
    }

    fn op_at(&self, idx: usize) -> Op {
        match idx {
            0 => Op::Insert,
            1 => Op::Delete,
            2 => Op::UpdateDelete,
            3 => Op::UpdateInsert,
            _ => unreachable!(),
        }
    }

    fn row_at(&self, idx: usize) -> OwnedRow {
        match idx {
            0 => OwnedRow::new(vec![
                Some(1i32.into()),
                Some(4.0f32.into()),
                Some(5i64.into()),
            ]),
            1 => OwnedRow::new(vec![Some(2i32.into()), None, Some(6i64.into())]),
            2 => OwnedRow::new(vec![
                Some(3i32.into()),
                Some(2.2f32.into()),
                Some(8i64.into()),
            ]),
            3 => OwnedRow::new(vec![
                Some(4i32.into()),
                Some(1.8f32.into()),
                Some(9i64.into()),
            ]),
            _ => unreachable!(),
        }
    }
}

```

## High-Level Overview

This file (`test_stream_chunk.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 180
- Total characters: 4808
- Identifiers found: 42

### Extracted Identifiers

The following 42 identifiers were extracted from this file:

- `BigStreamChunk`
- `DataType`
- `Int32`
- `OwnedRow`
- `RisingWave`
- `ScalarImpl`
- `Self`
- `Some`
- `StreamChunk`
- `StreamChunkTestExt`
- `TestStreamChunk`
- `UpdateDelete`
- `UpdateInsert`
- `WhatEverStreamChunk`
- `cardinality`
- `clone`
- `col_idx`
- `collect`
- `collect_vec`
- `data_types`
- `expect`
- `from_iter`
- `from_pretty`
- `if_same_then_else`
- `into`
- `into_iter`
- `map`
- `needless_bool`
- `new`
- `op_at`
- `ops`
- `pk_indices`
- `repeat_n`
- `row_at`
- `row_idx`
- `row_with_op_at`
- `schema`
- `stream_chunk`
- `test_prelude`
- `value_at`
- `with_name`
- `with_visibility`

## Code Structure

### Functions/Methods (21 found)

- `stream_chunk()`
- `cardinality()`
- `schema()`
- `pk_indices()`
- `data_types()`
- `op_at()`
- `row_at()`
- `row_with_op_at()`
- `value_at()`
- `new()`
- `stream_chunk()`
- `cardinality()`
- `schema()`
- `op_at()`
- `row_at()`
- `stream_chunk()`
- `cardinality()`
- `pk_indices()`
- `schema()`
- `op_at()`
- `row_at()`

### Types/Classes (3 found)

- `TestStreamChunk`
- `BigStreamChunk`
- `WhatEverStreamChunk`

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

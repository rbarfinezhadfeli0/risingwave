# Documentation: parquet_parser.rs

## File Metadata
- **Path:** `src/connector/src/parser/parquet_parser.rs`
- **Type:** .rs
- **Size:** 9270 characters, 191 lines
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

use futures_async_stream::try_stream;
use prometheus::core::GenericCounter;
use risingwave_common::array::arrow::arrow_array_iceberg::RecordBatch;
use risingwave_common::array::arrow::{IcebergArrowConvert, is_parquet_schema_match_source_schema};
use risingwave_common::array::{ArrayBuilderImpl, DataChunk, StreamChunk};
use risingwave_common::metrics::LabelGuardedMetric;
use risingwave_common::types::{Datum, ScalarImpl};

use crate::parser::ConnectorResult;
use crate::source::SourceColumnDesc;
/// `ParquetParser` is responsible for converting the incoming `record_batch_stream`
/// into a `streamChunk`.
#[derive(Debug)]
pub struct ParquetParser {
    rw_columns: Vec<SourceColumnDesc>,
    file_name: String,
    offset: usize,
}

impl ParquetParser {
    pub fn new(
        rw_columns: Vec<SourceColumnDesc>,
        file_name: String,
        offset: usize,
    ) -> ConnectorResult<Self> {
        Ok(Self {
            rw_columns,
            file_name,
            offset,
        })
    }

    #[try_stream(boxed, ok = StreamChunk, error = crate::error::ConnectorError)]
    pub async fn into_stream(
        mut self,
        record_batch_stream: parquet::arrow::async_reader::ParquetRecordBatchStream<
            tokio_util::compat::Compat<opendal::FuturesAsyncReader>,
        >,
        file_source_input_row_count_metrics: Option<
            LabelGuardedMetric<GenericCounter<prometheus::core::AtomicU64>>,
        >,
        parquet_source_skip_row_count_metrics: Option<
            LabelGuardedMetric<GenericCounter<prometheus::core::AtomicU64>>,
        >,
    ) {
        #[for_await]
        for record_batch in record_batch_stream {
            let record_batch: RecordBatch = record_batch?;
            // Convert each record batch into a stream chunk according to user defined schema.
            let chunk: StreamChunk = self.convert_record_batch_to_stream_chunk(
                record_batch,
                file_source_input_row_count_metrics.clone(),
                parquet_source_skip_row_count_metrics.clone(),
            )?;

            yield chunk;
        }
    }

    fn inc_offset(&mut self) {
        self.offset += 1;
    }

    /// The function `convert_record_batch_to_stream_chunk` is designed to transform the given `RecordBatch` into a `StreamChunk`.
    ///
    /// For each column in the source column:
    /// - If the column's schema matches a column in the `RecordBatch` (both the data type and column name are the same),
    ///   the corresponding records are converted into a column of the `StreamChunk`.
    /// - If the column's schema does not match, null values are inserted.
    /// - Hidden columns are handled separately by filling in the appropriate fields to ensure the data chunk maintains the correct format.
    /// - If a column in the Parquet file does not exist in the source schema, it is skipped.
    ///
    /// # Arguments
    ///
    /// * `record_batch` - The `RecordBatch` to be converted into a `StreamChunk`.
    ///
    /// # Returns
    ///
    /// A `StreamChunk` containing the converted data from the `RecordBatch`.
    ///
    /// The hidden columns that must be included here are `_rw_file` and `_rw_offset`.
    /// Depending on whether the user specifies a primary key (pk), there may be an additional hidden column `row_id`.
    /// Therefore, the maximum number of hidden columns is three.
    fn convert_record_batch_to_stream_chunk(
        &mut self,
        record_batch: RecordBatch,
        file_source_input_row_count_metrics: Option<
            LabelGuardedMetric<GenericCounter<prometheus::core::AtomicU64>>,
        >,
        parquet_source_skip_row_count_metrics: Option<
            LabelGuardedMetric<GenericCounter<prometheus::core::AtomicU64>>,
        >,
    ) -> Result<StreamChunk, crate::error::ConnectorError> {
        const MAX_HIDDEN_COLUMN_NUMS: usize = 3;
        let column_size = self.rw_columns.len();
        let mut chunk_columns = Vec::with_capacity(self.rw_columns.len() + MAX_HIDDEN_COLUMN_NUMS);

        for source_column in self.rw_columns.clone() {
            match source_column.column_type {
                crate::source::SourceColumnType::Normal => {
                    let rw_data_type: &risingwave_common::types::DataType =
                        &source_column.data_type;
                    let rw_column_name = &source_column.name;

                    if let Some(parquet_column) = record_batch.column_by_name(rw_column_name)
                        && is_parquet_schema_match_source_schema(
                            parquet_column.data_type(),
                            rw_data_type,
                        )
                    {
                        let arrow_field =
                            IcebergArrowConvert.to_arrow_field(rw_column_name, rw_data_type)?;
                        let array_impl = IcebergArrowConvert
                            .array_from_arrow_array(&arrow_field, parquet_column)?;
                        chunk_columns.push(Arc::new(array_impl));
                    } else {
                        // Handle additional columns, for file source, the additional columns are offset and file name;
                        // for columns defined in the user schema but not present in the parquet file, fill with null.
                        let column = if let Some(additional_column_type) =
                            &source_column.additional_column.column_type
                        {
                            match additional_column_type {
                                risingwave_pb::plan_common::additional_column::ColumnType::Offset(_) => {
                                    let mut array_builder = ArrayBuilderImpl::with_type(column_size, source_column.data_type.clone());
                                    for _ in 0..record_batch.num_rows() {
                                        let datum: Datum = Some(ScalarImpl::Utf8((self.offset).to_string().into()));
                                        self.inc_offset();
                                        array_builder.append(datum);
                                    }
                                    Arc::new(array_builder.finish())
                                }
                                risingwave_pb::plan_common::additional_column::ColumnType::Filename(_) => {
                                    let mut array_builder = ArrayBuilderImpl::with_type(column_size, source_column.data_type.clone());
                                    let datum: Datum = Some(ScalarImpl::Utf8(self.file_name.clone().into()));
                                    array_builder.append_n(record_batch.num_rows(), datum);
                                    Arc::new(array_builder.finish())
                                }
                                _ => unreachable!(),
                            }
                        } else {
                            // For columns defined in the source schema but not present in the Parquet file, null values are filled in.
                            let mut array_builder =
                                ArrayBuilderImpl::with_type(column_size, rw_data_type.clone());
                            array_builder.append_n_null(record_batch.num_rows());
                            if let Some(metrics) = parquet_source_skip_row_count_metrics.clone() {
                                metrics.inc_by(record_batch.num_rows() as u64);
                            }
                            Arc::new(array_builder.finish())
                        };
                        chunk_columns.push(column);
                    }
                }
                crate::source::SourceColumnType::RowId => {
                    let mut array_builder =
                        ArrayBuilderImpl::with_type(column_size, source_column.data_type.clone());
                    let datum: Datum = None;
                    array_builder.append_n(record_batch.num_rows(), datum);
                    let res = array_builder.finish();
                    let column = Arc::new(res);
                    chunk_columns.push(column);
                }
                // The following fields are only used in CDC source
                crate::source::SourceColumnType::Offset | crate::source::SourceColumnType::Meta => {
                    unreachable!()
                }
            }
        }
        if let Some(metrics) = file_source_input_row_count_metrics {
            metrics.inc_by(record_batch.num_rows() as u64);
        }

        let data_chunk = DataChunk::new(chunk_columns.clone(), record_batch.num_rows());
        Ok(data_chunk.into())
    }
}

```

## High-Level Overview

This file (`parquet_parser.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 191
- Total characters: 9270
- Identifiers found: 77

### Extracted Identifiers

The following 77 identifiers were extracted from this file:

- `ArrayBuilderImpl`
- `ColumnType`
- `ConnectorError`
- `ConnectorResult`
- `DataChunk`
- `DataType`
- `Filename`
- `FuturesAsyncReader`
- `GenericCounter`
- `IcebergArrowConvert`
- `LabelGuardedMetric`
- `Offset`
- `ParquetParser`
- `ParquetRecordBatchStream`
- `RecordBatch`
- `RisingWave`
- `RowId`
- `ScalarImpl`
- `Some`
- `SourceColumnDesc`
- `SourceColumnType`
- `StreamChunk`
- `Utf8`
- `additional_column`
- `additional_column_type`
- `and`
- `append`
- `append_n`
- `append_n_null`
- `array_builder`
- `array_from_arrow_array`
- `array_impl`
- `arrow_array_iceberg`
- `arrow_field`
- `async_reader`
- `chunk_columns`
- `clone`
- `column_by_name`
- `column_size`
- `column_type`
- `convert_record_batch_to_stream_chunk`
- `data_chunk`
- `data_type`
- `derive`
- `file_name`
- `file_source_input_row_count_metrics`
- `finish`
- `for_await`
- `futures_async_stream`
- `inc_by`

_(... and 27 more)_

## Code Structure

### Functions/Methods (4 found)

- `new()`
- `into_stream()`
- `inc_offset()`
- `convert_record_batch_to_stream_chunk()`

### Types/Classes (1 found)

- `ParquetParser`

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

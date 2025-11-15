# Documentation: gcs_file_scan.rs

## File Metadata
- **Path:** `src/batch/executors/src/executor/gcs_file_scan.rs`
- **Type:** .rs
- **Size:** 3973 characters, 120 lines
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

use futures_async_stream::try_stream;
use futures_util::stream::StreamExt;
use risingwave_common::array::DataChunk;
use risingwave_common::catalog::{Field, Schema};
use risingwave_connector::source::iceberg::{
    FileScanBackend, extract_bucket_and_file_name, new_gcs_operator, read_parquet_file,
};
use risingwave_pb::batch_plan::file_scan_node;
use risingwave_pb::batch_plan::plan_node::NodeBody;

use crate::error::BatchError;
use crate::executor::{BoxedExecutor, BoxedExecutorBuilder, Executor, ExecutorBuilder};

#[derive(PartialEq, Debug)]
pub enum FileFormat {
    Parquet,
}

/// Gcs file scan executor. Currently only support parquet file format.
pub struct GcsFileScanExecutor {
    file_format: FileFormat,
    file_location: Vec<String>,
    gcs_credential: String,
    batch_size: usize,
    schema: Schema,
    identity: String,
}

impl Executor for GcsFileScanExecutor {
    fn schema(&self) -> &risingwave_common::catalog::Schema {
        &self.schema
    }

    fn identity(&self) -> &str {
        &self.identity
    }

    fn execute(self: Box<Self>) -> super::BoxedDataChunkStream {
        self.do_execute().boxed()
    }
}

impl GcsFileScanExecutor {
    pub fn new(
        file_format: FileFormat,
        file_location: Vec<String>,
        gcs_credential: String,
        batch_size: usize,
        schema: Schema,
        identity: String,
    ) -> Self {
        Self {
            file_format,
            file_location,
            gcs_credential,
            batch_size,
            schema,
            identity,
        }
    }

    #[try_stream(ok = DataChunk, error = BatchError)]
    async fn do_execute(self: Box<Self>) {
        assert_eq!(self.file_format, FileFormat::Parquet);
        for file in self.file_location {
            let (bucket, file_name) = extract_bucket_and_file_name(&file, &FileScanBackend::Gcs)?;
            let op = new_gcs_operator(self.gcs_credential.clone(), bucket.clone())?;
            let chunk_stream =
                read_parquet_file(op, file_name, None, None, self.batch_size, 0, None, None)
                    .await?;
            #[for_await]
            for stream_chunk in chunk_stream {
                let stream_chunk = stream_chunk?;
                let (data_chunk, _) = stream_chunk.into_parts();
                yield data_chunk;
            }
        }
    }
}

pub struct GcsFileScanExecutorBuilder {}

impl BoxedExecutorBuilder for GcsFileScanExecutorBuilder {
    async fn new_boxed_executor(
        source: &ExecutorBuilder<'_>,
        _inputs: Vec<BoxedExecutor>,
    ) -> crate::error::Result<BoxedExecutor> {
        let file_scan_node = try_match_expand!(
            source.plan_node().get_node_body().unwrap(),
            NodeBody::GcsFileScan
        )?;

        Ok(Box::new(GcsFileScanExecutor::new(
            match file_scan_node::FileFormat::try_from(file_scan_node.file_format).unwrap() {
                file_scan_node::FileFormat::Parquet => FileFormat::Parquet,
                file_scan_node::FileFormat::Unspecified => unreachable!(),
            },
            file_scan_node.file_location.clone(),
            file_scan_node.credential.clone(),
            source.context().get_config().developer.chunk_size,
            Schema::from_iter(file_scan_node.columns.iter().map(Field::from)),
            source.plan_node().get_identity().clone(),
        )))
    }
}

```

## High-Level Overview

This file (`gcs_file_scan.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 120
- Total characters: 3973
- Identifiers found: 59

### Extracted Identifiers

The following 59 identifiers were extracted from this file:

- `BatchError`
- `BoxedDataChunkStream`
- `BoxedExecutor`
- `BoxedExecutorBuilder`
- `DataChunk`
- `ExecutorBuilder`
- `FileFormat`
- `FileScanBackend`
- `GcsFileScan`
- `GcsFileScanExecutor`
- `GcsFileScanExecutorBuilder`
- `NodeBody`
- `PartialEq`
- `RisingWave`
- `StreamExt`
- `assert_eq`
- `batch_plan`
- `batch_size`
- `boxed`
- `chunk_size`
- `chunk_stream`
- `clone`
- `context`
- `data_chunk`
- `derive`
- `do_execute`
- `execute`
- `extract_bucket_and_file_name`
- `file_format`
- `file_location`
- `file_name`
- `file_scan_node`
- `for_await`
- `from_iter`
- `futures_async_stream`
- `futures_util`
- `gcs_credential`
- `get_config`
- `get_identity`
- `get_node_body`
- `identity`
- `into_parts`
- `iter`
- `let`
- `map`
- `new`
- `new_boxed_executor`
- `new_gcs_operator`
- `plan_node`
- `read_parquet_file`

_(... and 9 more)_

## Code Structure

### Functions/Methods (6 found)

- `schema()`
- `identity()`
- `execute()`
- `new()`
- `do_execute()`
- `new_boxed_executor()`

### Types/Classes (3 found)

- `FileFormat`
- `GcsFileScanExecutor`
- `GcsFileScanExecutorBuilder`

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

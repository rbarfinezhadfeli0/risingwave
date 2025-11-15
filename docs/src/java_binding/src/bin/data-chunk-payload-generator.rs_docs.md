# Documentation: data-chunk-payload-generator.rs

## File Metadata
- **Path:** `src/java_binding/src/bin/data-chunk-payload-generator.rs`
- **Type:** .rs
- **Size:** 3123 characters, 93 lines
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

use std::env;
use std::io::Write;

use prost::Message;
use risingwave_common::array::{Op, StreamChunk};
use risingwave_common::row::OwnedRow;
use risingwave_common::types::{DataType, F32, F64, ScalarImpl, Timestamp};
use risingwave_common::util::chunk_coalesce::DataChunkBuilder;

fn build_row(index: usize) -> OwnedRow {
    let mut row_value = Vec::with_capacity(10);
    row_value.push(Some(ScalarImpl::Int16(index as i16)));
    row_value.push(Some(ScalarImpl::Int32(index as i32)));
    row_value.push(Some(ScalarImpl::Int64(index as i64)));
    row_value.push(Some(ScalarImpl::Float32(F32::from(index as f32))));
    row_value.push(Some(ScalarImpl::Float64(F64::from(index as f64))));
    row_value.push(Some(ScalarImpl::Bool(index % 3 == 0)));
    row_value.push(Some(ScalarImpl::Utf8(
        format!("{}", index).repeat((index % 10) + 1).into(),
    )));
    row_value.push(Some(ScalarImpl::Timestamp(
        Timestamp::from_timestamp_uncheck(index as _, 0),
    )));
    row_value.push(Some(ScalarImpl::Decimal(index.into())));
    row_value.push(if index % 5 == 0 {
        None
    } else {
        Some(ScalarImpl::Int64(index as i64))
    });

    OwnedRow::new(row_value)
}

fn main() {
    let args: Vec<String> = env::args().collect();
    let mut flag = false;
    let mut row_count: usize = 30000;
    if args.len() > 1 {
        flag = true;
        row_count = args[1].parse().unwrap();
    }
    let data_types = vec![
        DataType::Int16,
        DataType::Int32,
        DataType::Int64,
        DataType::Float32,
        DataType::Float64,
        DataType::Boolean,
        DataType::Varchar,
        DataType::Timestamp,
        DataType::Decimal,
        DataType::Int64,
    ];
    let mut ops = Vec::with_capacity(row_count);
    let mut builder = DataChunkBuilder::new(data_types, row_count * 1024);
    for i in 0..row_count {
        assert!(
            builder.append_one_row(build_row(i)).is_none(),
            "should not finish"
        );
        // In unit test, it does not support delete operation
        if flag || i % 2 == 0 {
            ops.push(Op::Insert);
        } else {
            ops.push(Op::Delete);
        }
    }

    let data_chunk = builder.consume_all().expect("should not be empty");
    let stream_chunk = StreamChunk::from_parts(ops, data_chunk);
    let prost_stream_chunk = stream_chunk.to_protobuf();

    let payload = Message::encode_to_vec(&prost_stream_chunk);

    std::io::stdout()
        .write_all(&payload)
        .expect("should success");
}

```

## High-Level Overview

This file (`data-chunk-payload-generator.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 93
- Total characters: 3123
- Identifiers found: 47

### Extracted Identifiers

The following 47 identifiers were extracted from this file:

- `Bool`
- `DataChunkBuilder`
- `DataType`
- `Decimal`
- `Float32`
- `Float64`
- `Int16`
- `Int32`
- `Int64`
- `OwnedRow`
- `RisingWave`
- `ScalarImpl`
- `Some`
- `StreamChunk`
- `Timestamp`
- `Utf8`
- `append_one_row`
- `args`
- `build_row`
- `chunk_coalesce`
- `collect`
- `consume_all`
- `data_chunk`
- `data_types`
- `encode_to_vec`
- `expect`
- `from`
- `from_parts`
- `from_timestamp_uncheck`
- `into`
- `is_none`
- `len`
- `main`
- `new`
- `parse`
- `prost_stream_chunk`
- `push`
- `repeat`
- `risingwave_common`
- `row_count`
- `row_value`
- `stdout`
- `stream_chunk`
- `to_protobuf`
- `unwrap`
- `with_capacity`
- `write_all`

## Code Structure

### Functions/Methods (2 found)

- `build_row()`
- `main()`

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

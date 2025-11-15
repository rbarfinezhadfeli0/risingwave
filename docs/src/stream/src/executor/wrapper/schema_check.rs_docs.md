# Documentation: schema_check.rs

## File Metadata
- **Path:** `src/stream/src/executor/wrapper/schema_check.rs`
- **Type:** .rs
- **Size:** 3945 characters, 118 lines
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

use crate::executor::error::StreamExecutorError;
use crate::executor::{ExecutorInfo, Message, MessageStream};

/// Streams wrapped by `schema_check` will check the passing stream chunk against the expected
/// schema.
#[try_stream(ok = Message, error = StreamExecutorError)]
pub async fn schema_check(info: Arc<ExecutorInfo>, input: impl MessageStream) {
    #[for_await]
    for message in input {
        let message = message?;

        match &message {
            Message::Chunk(chunk) => risingwave_common::util::schema_check::schema_check(
                info.schema.fields().iter().map(|f| &f.data_type),
                chunk.columns(),
            ),
            Message::Watermark(watermark) => {
                let expected = info.schema.fields()[watermark.col_idx].data_type();
                let found = &watermark.data_type;
                if &expected != found {
                    Err(format!(
                        "watermark type mismatched: expected {expected}, found {found}"
                    ))
                } else {
                    Ok(())
                }
            }
            Message::Barrier(_) => Ok(()),
        }
        .unwrap_or_else(|e| panic!("schema check failed on {:?}: {}", info, e));

        yield message;
    }
}

#[cfg(test)]
mod tests {
    use assert_matches::assert_matches;
    use futures::{StreamExt, pin_mut};
    use risingwave_common::array::StreamChunk;
    use risingwave_common::array::stream_chunk::StreamChunkTestExt;
    use risingwave_common::catalog::{Field, Schema};
    use risingwave_common::types::DataType;
    use risingwave_common::util::epoch::test_epoch;

    use super::*;
    use crate::executor::test_utils::MockSource;

    #[tokio::test]
    async fn test_schema_ok() {
        let schema = Schema {
            fields: vec![
                Field::unnamed(DataType::Int64),
                Field::unnamed(DataType::Float64),
            ],
        };

        let (mut tx, source) = MockSource::channel();
        let source = source.into_executor(schema, vec![1]);
        tx.push_chunk(StreamChunk::from_pretty(
            "   I     F
            + 100 200.0
            +  10  14.0
            +   4 300.0",
        ));
        tx.push_barrier(test_epoch(1), false);

        let checked = schema_check(source.info().clone().into(), source.execute());
        pin_mut!(checked);

        assert_matches!(checked.next().await.unwrap().unwrap(), Message::Chunk(_));
        assert_matches!(checked.next().await.unwrap().unwrap(), Message::Barrier(_));
    }

    #[should_panic]
    #[tokio::test]
    async fn test_schema_bad() {
        let schema = Schema {
            fields: vec![
                Field::unnamed(DataType::Int64),
                Field::unnamed(DataType::Float64),
            ],
        };

        let (mut tx, source) = MockSource::channel();
        let source = source.into_executor(schema, vec![1]);
        tx.push_chunk(StreamChunk::from_pretty(
            "   I   I
            + 100 200
            +  10  14
            +   4 300",
        ));
        tx.push_barrier(test_epoch(1), false);

        let checked = schema_check(source.info().clone().into(), source.execute());
        pin_mut!(checked);
        checked.next().await.unwrap().unwrap();
    }
}

```

## High-Level Overview

This file (`schema_check.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 118
- Total characters: 3945
- Identifiers found: 48

### Extracted Identifiers

The following 48 identifiers were extracted from this file:

- `Barrier`
- `Chunk`
- `DataType`
- `Err`
- `ExecutorInfo`
- `MessageStream`
- `MockSource`
- `RisingWave`
- `StreamChunk`
- `StreamChunkTestExt`
- `StreamExecutorError`
- `StreamExt`
- `Watermark`
- `assert_matches`
- `cfg`
- `channel`
- `clone`
- `col_idx`
- `columns`
- `data_type`
- `execute`
- `fields`
- `for_await`
- `from_pretty`
- `futures_async_stream`
- `info`
- `into`
- `into_executor`
- `iter`
- `let`
- `map`
- `mismatched`
- `next`
- `pin_mut`
- `push_barrier`
- `push_chunk`
- `risingwave_common`
- `schema_check`
- `should_panic`
- `stream_chunk`
- `test_epoch`
- `test_schema_bad`
- `test_schema_ok`
- `test_utils`
- `try_stream`
- `unnamed`
- `unwrap`
- `unwrap_or_else`

## Code Structure

### Functions/Methods (3 found)

- `schema_check()`
- `test_schema_ok()`
- `test_schema_bad()`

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

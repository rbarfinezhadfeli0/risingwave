# Documentation: expand.rs

## File Metadata
- **Path:** `src/stream/src/executor/expand.rs`
- **Type:** .rs
- **Size:** 3970 characters, 129 lines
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

use risingwave_common::array::{Array, I64Array};

use crate::executor::prelude::*;

pub struct ExpandExecutor {
    input: Executor,
    column_subsets: Vec<Vec<usize>>,
}

impl ExpandExecutor {
    pub fn new(input: Executor, column_subsets: Vec<Vec<usize>>) -> Self {
        Self {
            input,
            column_subsets,
        }
    }

    #[try_stream(ok = Message, error = StreamExecutorError)]
    async fn execute_inner(self) {
        #[for_await]
        for msg in self.input.execute() {
            let input = match msg? {
                Message::Chunk(c) => c,
                m => {
                    yield m;
                    continue;
                }
            };
            for (i, subsets) in self.column_subsets.iter().enumerate() {
                let flags =
                    I64Array::from_iter(std::iter::repeat_n(i as i64, input.capacity())).into_ref();
                let (mut columns, vis) = input.data_chunk().keep_columns(subsets).into_parts();
                columns.extend(input.columns().iter().cloned());
                columns.push(flags);
                let chunk = StreamChunk::with_visibility(input.ops(), columns, vis);
                yield Message::Chunk(chunk);
            }
        }
    }
}

impl Debug for ExpandExecutor {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("ExpandExecutor")
            .field("column_subsets", &self.column_subsets)
            .finish()
    }
}

impl Execute for ExpandExecutor {
    fn execute(self: Box<Self>) -> BoxedMessageStream {
        self.execute_inner().boxed()
    }
}

#[cfg(test)]
mod tests {
    use futures::StreamExt;
    use risingwave_common::array::{StreamChunk, StreamChunkTestExt};
    use risingwave_common::catalog::{Field, Schema};
    use risingwave_common::types::DataType;

    use super::ExpandExecutor;
    use crate::executor::test_utils::MockSource;
    use crate::executor::{Execute, PkIndices};

    #[tokio::test]
    async fn test_expand() {
        let chunk1 = StreamChunk::from_pretty(
            " I I I
            + 1 4 1
            + 5 2 2 D
            + 6 6 3
            - 7 5 4",
        );
        let source = MockSource::with_chunks(vec![chunk1]).into_executor(
            Schema::new(vec![
                Field::unnamed(DataType::Int64),
                Field::unnamed(DataType::Int64),
                Field::unnamed(DataType::Int64),
            ]),
            PkIndices::new(),
        );

        let column_subsets = vec![vec![0, 1], vec![1, 2]];
        let mut expand = ExpandExecutor::new(source, column_subsets)
            .boxed()
            .execute();

        let chunk = expand.next().await.unwrap().unwrap().into_chunk().unwrap();
        assert_eq!(
            chunk,
            StreamChunk::from_pretty(
                " I I I I I I I
                + 1 4 . 1 4 1 0
                + 5 2 . 5 2 2 0 D
                + 6 6 . 6 6 3 0
                - 7 5 . 7 5 4 0"
            )
        );

        let chunk = expand.next().await.unwrap().unwrap().into_chunk().unwrap();
        assert_eq!(
            chunk,
            StreamChunk::from_pretty(
                " I I I I I I I
                + . 4 1 1 4 1 1
                + . 2 2 5 2 2 1 D
                + . 6 3 6 6 3 1
                - . 5 4 7 5 4 1"
            )
        );
    }
}

```

## High-Level Overview

This file (`expand.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 129
- Total characters: 3970
- Identifiers found: 51

### Extracted Identifiers

The following 51 identifiers were extracted from this file:

- `BoxedMessageStream`
- `Chunk`
- `DataType`
- `ExpandExecutor`
- `MockSource`
- `PkIndices`
- `RisingWave`
- `StreamChunk`
- `StreamChunkTestExt`
- `StreamExecutorError`
- `StreamExt`
- `assert_eq`
- `boxed`
- `capacity`
- `cfg`
- `cloned`
- `column_subsets`
- `columns`
- `data_chunk`
- `debug_struct`
- `enumerate`
- `execute`
- `execute_inner`
- `extend`
- `field`
- `finish`
- `fmt`
- `for`
- `for_await`
- `from_iter`
- `from_pretty`
- `into_chunk`
- `into_executor`
- `into_parts`
- `into_ref`
- `iter`
- `keep_columns`
- `let`
- `new`
- `next`
- `ops`
- `push`
- `repeat_n`
- `risingwave_common`
- `test_expand`
- `test_utils`
- `try_stream`
- `unnamed`
- `unwrap`
- `with_chunks`

_(... and 1 more)_

## Code Structure

### Functions/Methods (5 found)

- `new()`
- `execute_inner()`
- `fmt()`
- `execute()`
- `test_expand()`

### Types/Classes (1 found)

- `ExpandExecutor`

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

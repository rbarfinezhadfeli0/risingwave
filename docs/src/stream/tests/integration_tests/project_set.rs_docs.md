# Documentation: project_set.rs

## File Metadata
- **Path:** `src/stream/tests/integration_tests/project_set.rs`
- **Type:** .rs
- **Size:** 3267 characters, 105 lines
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

use multimap::MultiMap;
use risingwave_common::util::epoch::test_epoch;
use risingwave_expr::table_function::repeat;
use risingwave_stream::executor::project::ProjectSetExecutor;
use risingwave_stream::task::ActorEvalErrorReport;

use crate::prelude::*;

const CHUNK_SIZE: usize = 1024;

fn create_executor() -> (MessageSender, BoxedMessageStream) {
    let schema = Schema {
        fields: vec![
            Field::unnamed(DataType::Int64),
            Field::unnamed(DataType::Int64),
        ],
    };
    let (tx, source) = MockSource::channel();
    let source = source.into_executor(schema, PkIndices::new());

    let test_expr = build_from_pretty("(add:int8 $0:int8 $1:int8)");
    let test_expr_watermark = build_from_pretty("(add:int8 $0:int8 1:int8)");
    let tf1 = repeat(build_from_pretty("1:int4").into_inner(), 1);
    let tf2 = repeat(build_from_pretty("2:int4").into_inner(), 2);

    let project_set = ProjectSetExecutor::new(
        ActorContext::for_test(123),
        source,
        vec![
            test_expr.into(),
            test_expr_watermark.into(),
            tf1.into(),
            tf2.into(),
        ],
        CHUNK_SIZE,
        MultiMap::from_iter(std::iter::once((0, 1))),
        vec![],
        ActorEvalErrorReport {
            actor_context: ActorContext::for_test(123),
            identity: "ProjectSetExecutor".into(),
        },
    );
    (tx, project_set.boxed().execute())
}

#[tokio::test]
async fn test_project_set() {
    let (mut tx, mut project_set) = create_executor();

    tx.push_barrier(test_epoch(1), false);
    tx.push_chunk(StreamChunk::from_pretty(
        " I I
        + 1 4
        + 2 5
        + 3 6",
    ));
    tx.push_int64_watermark(0, 3);
    tx.push_chunk(StreamChunk::from_pretty(
        " I I
        + 7 8
        - 3 6",
    ));

    check_until_pending(
        &mut project_set,
        expect_test::expect![[r#"
            - !barrier 1
            - !chunk |-
              +---+---+---+---+---+---+
              | + | 0 | 5 | 2 | 1 | 2 |
              | + | 1 | 5 | 2 |   | 2 |
              | + | 0 | 7 | 3 | 1 | 2 |
              | + | 1 | 7 | 3 |   | 2 |
              | + | 0 | 9 | 4 | 1 | 2 |
              | + | 1 | 9 | 4 |   | 2 |
              +---+---+---+---+---+---+
            - !watermark
              col_idx: 2
              val: '4'
            - !chunk |-
              +---+---+----+---+---+---+
              | + | 0 | 15 | 8 | 1 | 2 |
              | + | 1 | 15 | 8 |   | 2 |
              | - | 0 | 9  | 4 | 1 | 2 |
              | - | 1 | 9  | 4 |   | 2 |
              +---+---+----+---+---+---+
        "#]],
        SnapshotOptions::default(),
    );
}

```

## High-Level Overview

This file (`project_set.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 105
- Total characters: 3267
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `ActorContext`
- `ActorEvalErrorReport`
- `BoxedMessageStream`
- `DataType`
- `MessageSender`
- `MockSource`
- `MultiMap`
- `PkIndices`
- `ProjectSetExecutor`
- `RisingWave`
- `SnapshotOptions`
- `StreamChunk`
- `actor_context`
- `boxed`
- `build_from_pretty`
- `channel`
- `check_until_pending`
- `col_idx`
- `create_executor`
- `default`
- `execute`
- `expect_test`
- `for_test`
- `from_iter`
- `from_pretty`
- `into`
- `into_executor`
- `into_inner`
- `let`
- `new`
- `once`
- `project_set`
- `push_barrier`
- `push_chunk`
- `push_int64_watermark`
- `repeat`
- `risingwave_common`
- `risingwave_expr`
- `risingwave_stream`
- `table_function`
- `test_epoch`
- `test_expr`
- `test_expr_watermark`
- `test_project_set`
- `unnamed`

## Code Structure

### Functions/Methods (2 found)

- `create_executor()`
- `test_project_set()`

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

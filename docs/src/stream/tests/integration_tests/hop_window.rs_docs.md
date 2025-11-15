# Documentation: hop_window.rs

## File Metadata
- **Path:** `src/stream/tests/integration_tests/hop_window.rs`
- **Type:** .rs
- **Size:** 6568 characters, 229 lines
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

use risingwave_common::types::test_utils::IntervalTestExt;
use risingwave_common::types::{Interval, Timestamp};
use risingwave_expr::expr::NonStrictExpression;
use risingwave_expr::expr::test_utils::make_hop_window_expression;
use risingwave_stream::executor::HopWindowExecutor;

use crate::prelude::*;

const TIME_COL_IDX: usize = 2;
const CHUNK_SIZE: usize = 256;

fn create_executor(output_indices: Vec<usize>) -> (MessageSender, BoxedMessageStream) {
    let (tx, source) = MockSource::channel();
    let source = source.into_executor(
        Schema::new(vec![
            Field::unnamed(DataType::Int64),
            Field::unnamed(DataType::Int64),
            Field::with_name(DataType::Timestamp, "created_at"),
        ]),
        vec![0],
    );

    let window_slide = Interval::from_minutes(15);
    let window_size = Interval::from_minutes(30);
    let offset = Interval::from_minutes(0);
    let (window_start_exprs, window_end_exprs) = make_hop_window_expression(
        DataType::Timestamp,
        TIME_COL_IDX,
        window_size,
        window_slide,
        offset,
    )
    .unwrap();

    (
        tx,
        HopWindowExecutor::new(
            ActorContext::for_test(123),
            source,
            TIME_COL_IDX,
            window_slide,
            window_size,
            window_start_exprs
                .into_iter()
                .map(NonStrictExpression::for_test)
                .collect(),
            window_end_exprs
                .into_iter()
                .map(NonStrictExpression::for_test)
                .collect(),
            output_indices,
            CHUNK_SIZE,
        )
        .boxed()
        .execute(),
    )
}

fn push_watermarks(tx: &mut MessageSender) {
    tx.push_watermark(
        TIME_COL_IDX,
        DataType::Timestamp,
        "2023-07-06 18:27:03".parse::<Timestamp>().unwrap().into(),
    );
    tx.push_watermark(
        TIME_COL_IDX,
        DataType::Timestamp,
        "2023-07-06 18:29:59".parse::<Timestamp>().unwrap().into(),
    );
    tx.push_watermark(
        TIME_COL_IDX,
        DataType::Timestamp,
        "2023-07-06 18:30:00".parse::<Timestamp>().unwrap().into(),
    );
    tx.push_watermark(0, DataType::Int64, 100.into());
    tx.push_watermark(
        TIME_COL_IDX,
        DataType::Timestamp,
        "2023-07-06 18:43:40".parse::<Timestamp>().unwrap().into(),
    );
    tx.push_watermark(
        TIME_COL_IDX,
        DataType::Timestamp,
        "2023-07-06 18:50:00".parse::<Timestamp>().unwrap().into(),
    );
}

#[tokio::test]
async fn test_watermark_full_output() {
    let (mut tx, mut hop) = create_executor((0..5).collect());

    push_watermarks(&mut tx);

    check_until_pending(
        &mut hop,
        expect![[r#"
            - !watermark
              col_idx: 3
              val: 2023-07-06 18:00:00
            - !watermark
              col_idx: 4
              val: 2023-07-06 18:30:00
            - !watermark
              col_idx: 3
              val: 2023-07-06 18:00:00
            - !watermark
              col_idx: 4
              val: 2023-07-06 18:30:00
            - !watermark
              col_idx: 3
              val: 2023-07-06 18:15:00
            - !watermark
              col_idx: 4
              val: 2023-07-06 18:45:00
            - !watermark
              col_idx: 0
              val: '100'
            - !watermark
              col_idx: 3
              val: 2023-07-06 18:15:00
            - !watermark
              col_idx: 4
              val: 2023-07-06 18:45:00
            - !watermark
              col_idx: 3
              val: 2023-07-06 18:30:00
            - !watermark
              col_idx: 4
              val: 2023-07-06 19:00:00
        "#]],
        SnapshotOptions::default(),
    );
}

#[tokio::test]
async fn test_watermark_output_indices1() {
    let output_indices = vec![4, 1, 0, 2]; // 4 is `window_end` column
    let (mut tx, mut hop) = create_executor(output_indices);

    push_watermarks(&mut tx);

    check_until_pending(
        &mut hop,
        expect![[r#"
            - !watermark
              col_idx: 0
              val: 2023-07-06 18:30:00
            - !watermark
              col_idx: 0
              val: 2023-07-06 18:30:00
            - !watermark
              col_idx: 0
              val: 2023-07-06 18:45:00
            - !watermark
              col_idx: 2
              val: '100'
            - !watermark
              col_idx: 0
              val: 2023-07-06 18:45:00
            - !watermark
              col_idx: 0
              val: 2023-07-06 19:00:00
        "#]],
        SnapshotOptions::default(),
    );
}

#[tokio::test]
async fn test_watermark_output_indices2() {
    let output_indices = vec![3, 4, 1, 0, 2]; // 3 is `window_start` column, 4 is `window_end`
    let (mut tx, mut hop) = create_executor(output_indices);

    push_watermarks(&mut tx);

    check_until_pending(
        &mut hop,
        expect![[r#"
            - !watermark
              col_idx: 0
              val: 2023-07-06 18:00:00
            - !watermark
              col_idx: 1
              val: 2023-07-06 18:30:00
            - !watermark
              col_idx: 0
              val: 2023-07-06 18:00:00
            - !watermark
              col_idx: 1
              val: 2023-07-06 18:30:00
            - !watermark
              col_idx: 0
              val: 2023-07-06 18:15:00
            - !watermark
              col_idx: 1
              val: 2023-07-06 18:45:00
            - !watermark
              col_idx: 3
              val: '100'
            - !watermark
              col_idx: 0
              val: 2023-07-06 18:15:00
            - !watermark
              col_idx: 1
              val: 2023-07-06 18:45:00
            - !watermark
              col_idx: 0
              val: 2023-07-06 18:30:00
            - !watermark
              col_idx: 1
              val: 2023-07-06 19:00:00
        "#]],
        SnapshotOptions::default(),
    );
}

```

## High-Level Overview

This file (`hop_window.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 229
- Total characters: 6568
- Identifiers found: 47

### Extracted Identifiers

The following 47 identifiers were extracted from this file:

- `ActorContext`
- `BoxedMessageStream`
- `DataType`
- `HopWindowExecutor`
- `IntervalTestExt`
- `MessageSender`
- `MockSource`
- `NonStrictExpression`
- `RisingWave`
- `SnapshotOptions`
- `boxed`
- `channel`
- `check_until_pending`
- `col_idx`
- `collect`
- `create_executor`
- `created_at`
- `default`
- `execute`
- `for_test`
- `from_minutes`
- `into`
- `into_executor`
- `into_iter`
- `let`
- `make_hop_window_expression`
- `map`
- `new`
- `output_indices`
- `push_watermark`
- `push_watermarks`
- `risingwave_common`
- `risingwave_expr`
- `risingwave_stream`
- `test_utils`
- `test_watermark_full_output`
- `test_watermark_output_indices1`
- `test_watermark_output_indices2`
- `unnamed`
- `unwrap`
- `window_end`
- `window_end_exprs`
- `window_size`
- `window_slide`
- `window_start`
- `window_start_exprs`
- `with_name`

## Code Structure

### Functions/Methods (5 found)

- `create_executor()`
- `push_watermarks()`
- `test_watermark_full_output()`
- `test_watermark_output_indices1()`
- `test_watermark_output_indices2()`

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

# Documentation: filter.rs

## File Metadata
- **Path:** `src/batch/executors/src/executor/aggregation/filter.rs`
- **Type:** .rs
- **Size:** 5572 characters, 172 lines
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

use std::ops::Range;
use std::sync::Arc;

use risingwave_common::array::StreamChunk;
use risingwave_common::types::{DataType, Datum};
use risingwave_expr::Result;
use risingwave_expr::aggregate::{AggregateFunction, AggregateState, BoxedAggregateFunction};
use risingwave_expr::expr::Expression;

/// A special aggregator that filters out rows that do not satisfy the given _condition_
/// and feeds the rows that satisfy to the _inner_ aggregator.
pub struct Filter {
    condition: Arc<dyn Expression>,
    inner: BoxedAggregateFunction,
}

impl Filter {
    pub fn new(condition: Arc<dyn Expression>, inner: BoxedAggregateFunction) -> Self {
        assert_eq!(condition.return_type(), DataType::Boolean);
        Self { condition, inner }
    }
}

#[async_trait::async_trait]
impl AggregateFunction for Filter {
    fn return_type(&self) -> DataType {
        self.inner.return_type()
    }

    fn create_state(&self) -> Result<AggregateState> {
        self.inner.create_state()
    }

    async fn update(&self, state: &mut AggregateState, input: &StreamChunk) -> Result<()> {
        self.update_range(state, input, 0..input.capacity()).await
    }

    async fn update_range(
        &self,
        state: &mut AggregateState,
        input: &StreamChunk,
        range: Range<usize>,
    ) -> Result<()> {
        let bitmap = self
            .condition
            .eval(input.data_chunk())
            .await?
            .as_bool()
            .to_bitmap();
        let mut input1 = input.clone();
        input1.set_visibility(input.visibility() & &bitmap);
        self.inner.update_range(state, &input1, range).await
    }

    async fn get_result(&self, state: &AggregateState) -> Result<Datum> {
        self.inner.get_result(state).await
    }
}

#[cfg(test)]
mod tests {
    use risingwave_common::test_prelude::StreamChunkTestExt;
    use risingwave_expr::aggregate::{AggCall, build_append_only};
    use risingwave_expr::expr::{ExpressionBoxExt, LiteralExpression, build_from_pretty};

    use super::*;

    #[tokio::test]
    async fn test_selective_agg_always_true() -> Result<()> {
        let condition = LiteralExpression::new(DataType::Boolean, Some(true.into())).boxed();
        let agg = Filter::new(
            condition.into(),
            build_append_only(&AggCall::from_pretty("(count:int8 $0:int8)")).unwrap(),
        );
        let mut state = agg.create_state()?;

        let chunk = StreamChunk::from_pretty(
            " I
            + 9
            + 5
            + 6
            + 1",
        );

        agg.update_range(&mut state, &chunk, 0..1).await?;
        assert_eq!(agg.get_result(&state).await?.unwrap().into_int64(), 1);

        agg.update_range(&mut state, &chunk, 2..4).await?;
        assert_eq!(agg.get_result(&state).await?.unwrap().into_int64(), 3);

        agg.update(&mut state, &chunk).await?;
        assert_eq!(agg.get_result(&state).await?.unwrap().into_int64(), 7);

        Ok(())
    }

    #[tokio::test]
    async fn test_selective_agg() -> Result<()> {
        let expr = build_from_pretty("(greater_than:boolean $0:int8 5:int8)");
        let agg = Filter::new(
            expr.into(),
            build_append_only(&AggCall::from_pretty("(count:int8 $0:int8)")).unwrap(),
        );
        let mut state = agg.create_state()?;

        let chunk = StreamChunk::from_pretty(
            " I
            + 9
            + 5
            + 6
            + 1",
        );

        agg.update_range(&mut state, &chunk, 0..1).await?;
        assert_eq!(agg.get_result(&state).await?.unwrap().into_int64(), 1);

        agg.update_range(&mut state, &chunk, 1..2).await?; // should be filtered out
        assert_eq!(agg.get_result(&state).await?.unwrap().into_int64(), 1);

        agg.update_range(&mut state, &chunk, 2..4).await?; // only 6 should be applied
        assert_eq!(agg.get_result(&state).await?.unwrap().into_int64(), 2);

        agg.update(&mut state, &chunk).await?;
        assert_eq!(agg.get_result(&state).await?.unwrap().into_int64(), 4);

        Ok(())
    }

    #[tokio::test]
    async fn test_selective_agg_null_condition() -> Result<()> {
        let expr = build_from_pretty("(equal:boolean $0:int8 null:int8)");
        let agg = Filter::new(
            expr.into(),
            build_append_only(&AggCall::from_pretty("(count:int8 $0:int8)")).unwrap(),
        );
        let mut state = agg.create_state()?;

        let chunk = StreamChunk::from_pretty(
            " I
            + 9
            + 5
            + 6
            + 1",
        );

        agg.update_range(&mut state, &chunk, 0..1).await?;
        assert_eq!(agg.get_result(&state).await?.unwrap().into_int64(), 0);

        agg.update_range(&mut state, &chunk, 2..4).await?;
        assert_eq!(agg.get_result(&state).await?.unwrap().into_int64(), 0);

        agg.update(&mut state, &chunk).await?;
        assert_eq!(agg.get_result(&state).await?.unwrap().into_int64(), 0);

        Ok(())
    }
}

```

## High-Level Overview

This file (`filter.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 172
- Total characters: 5572
- Identifiers found: 43

### Extracted Identifiers

The following 43 identifiers were extracted from this file:

- `AggCall`
- `AggregateFunction`
- `AggregateState`
- `BoxedAggregateFunction`
- `DataType`
- `ExpressionBoxExt`
- `Filter`
- `LiteralExpression`
- `RisingWave`
- `Some`
- `StreamChunk`
- `StreamChunkTestExt`
- `as_bool`
- `assert_eq`
- `async_trait`
- `boxed`
- `build_append_only`
- `build_from_pretty`
- `capacity`
- `cfg`
- `clone`
- `create_state`
- `data_chunk`
- `eval`
- `from_pretty`
- `get_result`
- `greater_than`
- `into`
- `into_int64`
- `new`
- `return_type`
- `risingwave_common`
- `risingwave_expr`
- `set_visibility`
- `test_prelude`
- `test_selective_agg`
- `test_selective_agg_always_true`
- `test_selective_agg_null_condition`
- `to_bitmap`
- `unwrap`
- `update`
- `update_range`
- `visibility`

## Code Structure

### Functions/Methods (9 found)

- `new()`
- `return_type()`
- `create_state()`
- `update()`
- `update_range()`
- `get_result()`
- `test_selective_agg_always_true()`
- `test_selective_agg()`
- `test_selective_agg_null_condition()`

### Types/Classes (1 found)

- `Filter`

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

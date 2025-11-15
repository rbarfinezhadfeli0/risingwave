# Documentation: array_agg.rs

## File Metadata
- **Path:** `src/expr/impl/src/aggregate/array_agg.rs`
- **Type:** .rs
- **Size:** 3031 characters, 93 lines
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

use risingwave_common::array::ArrayBuilderImpl;
use risingwave_common::types::{Datum, ListValue, ScalarRefImpl};
use risingwave_common_estimate_size::EstimateSize;
use risingwave_expr::aggregate;
use risingwave_expr::aggregate::AggStateDyn;
use risingwave_expr::expr::Context;

#[aggregate("array_agg(any) -> anyarray")]
fn array_agg(state: &mut ArrayAggState, value: Option<ScalarRefImpl<'_>>, ctx: &Context) {
    state
        .0
        .get_or_insert_with(|| ctx.arg_types[0].create_array_builder(1))
        .append(value);
}

#[derive(Debug, Clone, Default)]
struct ArrayAggState(Option<ArrayBuilderImpl>);

impl EstimateSize for ArrayAggState {
    fn estimated_heap_size(&self) -> usize {
        self.0.estimated_heap_size()
    }
}

impl AggStateDyn for ArrayAggState {}

/// Finishes aggregation and returns the result.
impl From<&ArrayAggState> for Datum {
    fn from(state: &ArrayAggState) -> Self {
        state
            .0
            .as_ref()
            .map(|b| ListValue::new(b.clone().finish()).into())
    }
}

#[cfg(test)]
mod tests {
    use risingwave_common::array::{ListValue, StreamChunk};
    use risingwave_common::test_prelude::StreamChunkTestExt;
    use risingwave_expr::Result;
    use risingwave_expr::aggregate::{AggCall, build_append_only};

    #[tokio::test]
    async fn test_array_agg_basic() -> Result<()> {
        let chunk = StreamChunk::from_pretty(
            " i
            + 123
            + 456
            + 789",
        );
        let array_agg = build_append_only(&AggCall::from_pretty("(array_agg:int4[] $0:int4)"))?;
        let mut state = array_agg.create_state()?;
        array_agg.update(&mut state, &chunk).await?;
        let actual = array_agg.get_result(&state).await?;
        assert_eq!(actual, Some(ListValue::from_iter([123, 456, 789]).into()));
        Ok(())
    }

    #[tokio::test]
    async fn test_array_agg_empty() -> Result<()> {
        let array_agg = build_append_only(&AggCall::from_pretty("(array_agg:int4[] $0:int4)"))?;
        let mut state = array_agg.create_state()?;

        assert_eq!(array_agg.get_result(&state).await?, None);

        let chunk = StreamChunk::from_pretty(
            " i
            + .",
        );
        array_agg.update(&mut state, &chunk).await?;
        assert_eq!(
            array_agg.get_result(&state).await?,
            Some(ListValue::from_iter([None::<i32>]).into())
        );
        Ok(())
    }
}

```

## High-Level Overview

This file (`array_agg.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 93
- Total characters: 3031
- Identifiers found: 40

### Extracted Identifiers

The following 40 identifiers were extracted from this file:

- `AggCall`
- `AggStateDyn`
- `ArrayAggState`
- `ArrayBuilderImpl`
- `EstimateSize`
- `ListValue`
- `RisingWave`
- `ScalarRefImpl`
- `Some`
- `StreamChunk`
- `StreamChunkTestExt`
- `aggregate`
- `append`
- `arg_types`
- `array_agg`
- `as_ref`
- `assert_eq`
- `build_append_only`
- `cfg`
- `clone`
- `create_array_builder`
- `create_state`
- `derive`
- `estimated_heap_size`
- `finish`
- `from`
- `from_iter`
- `from_pretty`
- `get_or_insert_with`
- `get_result`
- `into`
- `map`
- `new`
- `risingwave_common`
- `risingwave_common_estimate_size`
- `risingwave_expr`
- `test_array_agg_basic`
- `test_array_agg_empty`
- `test_prelude`
- `update`

## Code Structure

### Functions/Methods (5 found)

- `array_agg()`
- `estimated_heap_size()`
- `from()`
- `test_array_agg_basic()`
- `test_array_agg_empty()`

### Types/Classes (1 found)

- `ArrayAggState`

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

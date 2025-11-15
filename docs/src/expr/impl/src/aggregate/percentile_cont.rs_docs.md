# Documentation: percentile_cont.rs

## File Metadata
- **Path:** `src/expr/impl/src/aggregate/percentile_cont.rs`
- **Type:** .rs
- **Size:** 4121 characters, 140 lines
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

use risingwave_common::array::*;
use risingwave_common::row::Row;
use risingwave_common::types::*;
use risingwave_common_estimate_size::EstimateSize;
use risingwave_expr::aggregate::{AggCall, AggStateDyn, AggregateFunction, AggregateState};
use risingwave_expr::{Result, build_aggregate};

/// Computes the continuous percentile, a value corresponding to the specified fraction within the
/// ordered set of aggregated argument values. This will interpolate between adjacent input items if
/// needed.
///
/// ```slt
/// statement ok
/// create table t(x int, y bigint, z real, w double, v varchar);
///
/// statement ok
/// insert into t values(1,10,100,1000,'10000'),(2,20,200,2000,'20000'),(3,30,300,3000,'30000');
///
/// query R
/// select percentile_cont(0.45) within group (order by x desc) from t;
/// ----
/// 2.1
///
/// query R
/// select percentile_cont(0.45) within group (order by y desc) from t;
/// ----
/// 21
///
/// query R
/// select percentile_cont(0.45) within group (order by z desc) from t;
/// ----
/// 210
///
/// query R
/// select percentile_cont(0.45) within group (order by w desc) from t;
/// ----
/// 2100
///
/// query R
/// select percentile_cont(NULL) within group (order by w desc) from t;
/// ----
/// NULL
///
/// statement ok
/// drop table t;
/// ```
#[build_aggregate("percentile_cont(float8) -> float8")]
fn build(agg: &AggCall) -> Result<Box<dyn AggregateFunction>> {
    let fraction = agg.direct_args[0]
        .literal()
        .map(|x| (*x.as_float64()).into());
    Ok(Box::new(PercentileCont { fraction }))
}

pub struct PercentileCont {
    fraction: Option<f64>,
}

#[derive(Debug, Default, EstimateSize)]
struct State(Vec<f64>);

impl AggStateDyn for State {}

impl PercentileCont {
    fn add_datum(&self, state: &mut State, datum_ref: DatumRef<'_>) {
        if let Some(datum) = datum_ref.to_owned_datum() {
            state.0.push((*datum.as_float64()).into());
        }
    }
}

#[async_trait::async_trait]
impl AggregateFunction for PercentileCont {
    fn return_type(&self) -> DataType {
        DataType::Float64
    }

    fn create_state(&self) -> Result<AggregateState> {
        Ok(AggregateState::Any(Box::<State>::default()))
    }

    async fn update(&self, state: &mut AggregateState, input: &StreamChunk) -> Result<()> {
        let state = state.downcast_mut();
        for (_, row) in input.rows() {
            self.add_datum(state, row.datum_at(0));
        }
        Ok(())
    }

    async fn update_range(
        &self,
        state: &mut AggregateState,
        input: &StreamChunk,
        range: Range<usize>,
    ) -> Result<()> {
        let state = state.downcast_mut();
        for (_, row) in input.rows_in(range) {
            self.add_datum(state, row.datum_at(0));
        }
        Ok(())
    }

    async fn get_result(&self, state: &AggregateState) -> Result<Datum> {
        let state = &state.downcast_ref::<State>().0;
        Ok(
            if let Some(fraction) = self.fraction
                && !state.is_empty()
            {
                let rn = fraction * (state.len() - 1) as f64;
                let crn = f64::ceil(rn);
                let frn = f64::floor(rn);
                let result = if crn == frn {
                    state[crn as usize]
                } else {
                    (crn - rn) * state[frn as usize] + (rn - frn) * state[crn as usize]
                };
                Some(result.into())
            } else {
                None
            },
        )
    }
}

```

## High-Level Overview

This file (`percentile_cont.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 140
- Total characters: 4121
- Identifiers found: 49

### Extracted Identifiers

The following 49 identifiers were extracted from this file:

- `AggCall`
- `AggStateDyn`
- `AggregateFunction`
- `AggregateState`
- `Any`
- `DataType`
- `DatumRef`
- `EstimateSize`
- `PercentileCont`
- `RisingWave`
- `Some`
- `State`
- `StreamChunk`
- `add_datum`
- `as_float64`
- `async_trait`
- `build`
- `build_aggregate`
- `ceil`
- `create_state`
- `datum_at`
- `datum_ref`
- `default`
- `derive`
- `direct_args`
- `downcast_mut`
- `downcast_ref`
- `floor`
- `for`
- `get_result`
- `group`
- `into`
- `is_empty`
- `len`
- `literal`
- `map`
- `new`
- `percentile_cont`
- `push`
- `return_type`
- `risingwave_common`
- `risingwave_common_estimate_size`
- `risingwave_expr`
- `rows`
- `rows_in`
- `to_owned_datum`
- `update`
- `update_range`
- `values`

## Code Structure

### Functions/Methods (7 found)

- `build()`
- `add_datum()`
- `return_type()`
- `create_state()`
- `update()`
- `update_range()`
- `get_result()`

### Types/Classes (2 found)

- `PercentileCont`
- `State`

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

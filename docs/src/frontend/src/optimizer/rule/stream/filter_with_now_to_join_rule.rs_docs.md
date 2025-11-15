# Documentation: filter_with_now_to_join_rule.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/rule/stream/filter_with_now_to_join_rule.rs`
- **Type:** .rs
- **Size:** 3756 characters, 115 lines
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

use risingwave_common::types::DataType;
use risingwave_pb::plan_common::JoinType;

use crate::expr::{ExprRewriter, FunctionCall, InputRef};
use crate::optimizer::PlanRef;
use crate::optimizer::plan_node::generic::{self, GenericPlanRef};
use crate::optimizer::plan_node::{LogicalFilter, LogicalJoin, LogicalNow};
use crate::optimizer::property::{analyze_monotonicity, monotonicity_variants};
use crate::optimizer::rule::{BoxedRule, Rule};
use crate::utils::Condition;

/// Convert `LogicalFilter` with now in predicate to left-semi `LogicalJoin`
/// Only applies to stream.
pub struct FilterWithNowToJoinRule {}
impl Rule for FilterWithNowToJoinRule {
    fn apply(&self, plan: PlanRef) -> Option<PlanRef> {
        let filter: &LogicalFilter = plan.as_logical_filter()?;

        let lhs_len = filter.base.schema().len();

        let mut now_filters = vec![];
        let mut remainder = vec![];

        // If the `now` is not a valid dynamic filter expression, we will not push it down.
        filter.predicate().conjunctions.iter().for_each(|expr| {
            if let Some((input_expr, cmp, now_expr)) = expr.as_now_comparison_cond() {
                // ensure that this expression is increasing
                use monotonicity_variants::*;
                if matches!(analyze_monotonicity(&now_expr), Inherent(NonDecreasing)) {
                    now_filters.push(
                        FunctionCall::new(cmp, vec![input_expr, now_expr])
                            .unwrap()
                            .into(),
                    );
                } else {
                    remainder.push(expr.clone());
                }
            } else {
                remainder.push(expr.clone());
            }
        });

        // Ignore no now filter
        if now_filters.is_empty() {
            return None;
        }
        let mut new_plan = plan.inputs()[0].clone();

        let mut rewriter = NowAsInputRef::new(lhs_len);
        for now_filter in now_filters {
            let now_filter = rewriter.rewrite_expr(now_filter);
            new_plan = LogicalJoin::new(
                new_plan,
                LogicalNow::new(generic::Now::update_current(plan.ctx())).into(),
                JoinType::LeftSemi,
                Condition {
                    conjunctions: vec![now_filter],
                },
            )
            .into()
        }

        if !remainder.is_empty() {
            new_plan = LogicalFilter::new(
                new_plan,
                Condition {
                    conjunctions: remainder,
                },
            )
            .into();
        }

        Some(new_plan)
    }
}

impl FilterWithNowToJoinRule {
    pub fn create() -> BoxedRule {
        Box::new(FilterWithNowToJoinRule {})
    }
}

struct NowAsInputRef {
    index: usize,
}
impl ExprRewriter for NowAsInputRef {
    fn rewrite_now(&mut self, _: crate::expr::Now) -> crate::expr::ExprImpl {
        InputRef {
            index: self.index,
            data_type: DataType::Timestamptz,
        }
        .into()
    }
}

impl NowAsInputRef {
    fn new(lhs_len: usize) -> Self {
        Self { index: lhs_len }
    }
}

```

## High-Level Overview

This file (`filter_with_now_to_join_rule.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 115
- Total characters: 3756
- Identifiers found: 52

### Extracted Identifiers

The following 52 identifiers were extracted from this file:

- `BoxedRule`
- `DataType`
- `ExprImpl`
- `ExprRewriter`
- `FilterWithNowToJoinRule`
- `FunctionCall`
- `GenericPlanRef`
- `Inherent`
- `InputRef`
- `JoinType`
- `LeftSemi`
- `LogicalFilter`
- `LogicalJoin`
- `LogicalNow`
- `NonDecreasing`
- `NowAsInputRef`
- `PlanRef`
- `RisingWave`
- `Some`
- `analyze_monotonicity`
- `apply`
- `as_logical_filter`
- `as_now_comparison_cond`
- `clone`
- `create`
- `ctx`
- `data_type`
- `for_each`
- `input_expr`
- `inputs`
- `into`
- `is_empty`
- `iter`
- `len`
- `lhs_len`
- `monotonicity_variants`
- `new`
- `new_plan`
- `now_expr`
- `now_filter`
- `now_filters`
- `plan_common`
- `plan_node`
- `predicate`
- `push`
- `rewrite_expr`
- `rewrite_now`
- `risingwave_common`
- `risingwave_pb`
- `schema`

_(... and 2 more)_

## Code Structure

### Functions/Methods (4 found)

- `apply()`
- `create()`
- `rewrite_now()`
- `new()`

### Types/Classes (2 found)

- `FilterWithNowToJoinRule`
- `NowAsInputRef`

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

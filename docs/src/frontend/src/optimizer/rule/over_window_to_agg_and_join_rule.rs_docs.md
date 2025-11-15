# Documentation: over_window_to_agg_and_join_rule.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/rule/over_window_to_agg_and_join_rule.rs`
- **Type:** .rs
- **Size:** 3882 characters, 108 lines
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

use itertools::Itertools;
use risingwave_expr::window_function::WindowFuncKind;
use risingwave_pb::expr::expr_node::Type;
use risingwave_pb::plan_common::JoinType;

use super::{BoxedRule, Rule};
use crate::PlanRef;
use crate::expr::{AggCall, ExprImpl, FunctionCall, InputRef, OrderBy};
use crate::optimizer::plan_node::{
    LogicalAgg, LogicalJoin, LogicalProject, LogicalShare, PlanTreeNodeUnary,
};
use crate::utils::{Condition, GroupBy};
pub struct OverWindowToAggAndJoinRule;

impl OverWindowToAggAndJoinRule {
    pub fn create() -> BoxedRule {
        Box::new(OverWindowToAggAndJoinRule)
    }
}

impl Rule for OverWindowToAggAndJoinRule {
    fn apply(&self, plan: PlanRef) -> Option<PlanRef> {
        let over_window = plan.as_logical_over_window()?;
        let window_functions = over_window.window_functions();
        if window_functions.iter().any(|window| {
            !(window.order_by.is_empty()
                && window.frame.bounds.start_is_unbounded()
                && window.frame.bounds.end_is_unbounded())
        }) {
            return None;
        }
        // This rule should be applied after OverWindowSplitByWindowRule.
        let group_exprs: Vec<ExprImpl> = window_functions[0]
            .partition_by
            .iter()
            .map(|x| x.clone().into())
            .collect_vec();
        let mut select_exprs = group_exprs.clone();
        for func in window_functions {
            if let WindowFuncKind::Aggregate(kind) = &func.kind {
                let agg_call = AggCall::new(
                    kind.clone(),
                    func.args.iter().map(|x| x.clone().into()).collect_vec(),
                    false,
                    OrderBy::any(),
                    Condition::true_cond(),
                    vec![],
                )
                .ok()?;
                select_exprs.push(agg_call.into());
            } else {
                return None;
            }
        }

        let input_len = over_window.input().schema().len();
        let mut out_fields = (0..input_len).collect_vec();
        for i in 0..window_functions.len() {
            out_fields.push(input_len + group_exprs.len() + i);
        }
        let common_input = LogicalShare::create(over_window.input());
        let (agg, ..) = LogicalAgg::create(
            select_exprs,
            GroupBy::GroupKey(group_exprs),
            None,
            common_input.clone(),
        )
        .ok()?;
        let on_clause = window_functions[0].partition_by.iter().enumerate().fold(
            Condition::true_cond(),
            |on_clause, (idx, x)| {
                on_clause.and(Condition::with_expr(
                    FunctionCall::new(
                        Type::Equal,
                        vec![
                            x.clone().into(),
                            InputRef::new(idx + input_len, x.data_type.clone()).into(),
                        ],
                    )
                    .unwrap()
                    .into(),
                ))
            },
        );
        Some(
            LogicalProject::with_out_col_idx(
                LogicalJoin::new(common_input, agg, JoinType::Inner, on_clause).into(),
                out_fields.into_iter(),
            )
            .into(),
        )
    }
}

```

## High-Level Overview

This file (`over_window_to_agg_and_join_rule.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 108
- Total characters: 3882
- Identifiers found: 65

### Extracted Identifiers

The following 65 identifiers were extracted from this file:

- `AggCall`
- `Aggregate`
- `BoxedRule`
- `ExprImpl`
- `FunctionCall`
- `GroupBy`
- `GroupKey`
- `InputRef`
- `JoinType`
- `LogicalAgg`
- `LogicalJoin`
- `LogicalProject`
- `LogicalShare`
- `OrderBy`
- `OverWindowSplitByWindowRule`
- `OverWindowToAggAndJoinRule`
- `PlanRef`
- `PlanTreeNodeUnary`
- `RisingWave`
- `Some`
- `WindowFuncKind`
- `agg_call`
- `and`
- `any`
- `apply`
- `as_logical_over_window`
- `clone`
- `collect_vec`
- `common_input`
- `create`
- `data_type`
- `end_is_unbounded`
- `enumerate`
- `expr_node`
- `fold`
- `group_exprs`
- `input`
- `input_len`
- `into`
- `into_iter`
- `is_empty`
- `iter`
- `len`
- `let`
- `map`
- `new`
- `on_clause`
- `order_by`
- `out_fields`
- `over_window`

_(... and 15 more)_

## Code Structure

### Functions/Methods (2 found)

- `create()`
- `apply()`

### Types/Classes (1 found)

- `OverWindowToAggAndJoinRule`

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

# Documentation: over_window_to_topn_rule.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/rule/over_window_to_topn_rule.rs`
- **Type:** .rs
- **Size:** 8047 characters, 210 lines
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

use fixedbitset::FixedBitSet;
use risingwave_common::types::DataType;
use risingwave_expr::window_function::WindowFuncKind;

use super::{BoxedRule, Rule};
use crate::PlanRef;
use crate::expr::{ExprImpl, ExprType, collect_input_refs};
use crate::optimizer::plan_node::generic::GenericPlanRef;
use crate::optimizer::plan_node::{LogicalFilter, LogicalTopN, PlanTreeNodeUnary};
use crate::optimizer::property::Order;
use crate::planner::LIMIT_ALL_COUNT;

/// Transforms the following pattern to group `TopN` (No Ranking Output).
///
/// ```sql
/// -- project - filter - over window
/// SELECT .. FROM
///   (SELECT .., ROW_NUMBER() OVER(PARTITION BY .. ORDER BY ..) rank FROM ..)
/// WHERE rank [ < | <= | > | >= | = ] ..;
/// ```
///
/// Transforms the following pattern to `OverWindow` + group `TopN` (Ranking Output).
/// The `TopN` decreases the number of rows to be processed by the `OverWindow`.
///
/// ```sql
/// -- filter - over window
/// SELECT .., ROW_NUMBER() OVER(PARTITION BY .. ORDER BY ..) rank
/// FROM ..
/// WHERE rank [ < | <= | > | >= | = ] ..;
/// ```
pub struct OverWindowToTopNRule;

impl OverWindowToTopNRule {
    pub fn create() -> BoxedRule {
        Box::new(OverWindowToTopNRule)
    }
}

impl Rule for OverWindowToTopNRule {
    fn apply(&self, plan: PlanRef) -> Option<PlanRef> {
        let ctx = plan.ctx();
        let (project, plan) = {
            if let Some(project) = plan.as_logical_project() {
                (Some(project), project.input())
            } else {
                (None, plan)
            }
        };
        let filter = plan.as_logical_filter()?;
        let plan = filter.input();
        // The filter is directly on top of the over window after predicate pushdown.
        let over_window = plan.as_logical_over_window()?;

        if over_window.window_functions().len() != 1 {
            // Queries with multiple window function calls are not supported yet.
            return None;
        }
        let window_func = &over_window.window_functions()[0];
        if !window_func.kind.is_numbering() {
            // Only rank functions can be converted to TopN.
            return None;
        }

        let output_len = over_window.schema().len();
        let window_func_pos = output_len - 1;

        let with_ties = match window_func.kind {
            // Only `ROW_NUMBER` and `RANK` can be optimized to TopN now.
            WindowFuncKind::RowNumber => false,
            WindowFuncKind::Rank => true,
            WindowFuncKind::DenseRank => {
                ctx.warn_to_user("`dense_rank` is not supported in Top-N pattern, will fallback to inefficient implementation");
                return None;
            }
            _ => unreachable!("window functions other than rank functions should not reach here"),
        };

        let (rank_pred, other_pred) = {
            let predicate = filter.predicate();
            let mut rank_col = FixedBitSet::with_capacity(output_len);
            rank_col.set(window_func_pos, true);
            predicate.clone().split_disjoint(&rank_col)
        };

        let (limit, offset) = handle_rank_preds(&rank_pred.conjunctions, window_func_pos)?;

        if offset > 0 && with_ties {
            tracing::warn!("Failed to optimize with ties and offset");
            ctx.warn_to_user("group topN with ties and offset is not supported, see https://www.risingwave.dev/docs/current/sql-pattern-topn/ for more information");
            return None;
        }

        let topn: PlanRef = LogicalTopN::new(
            over_window.input(),
            limit,
            offset,
            with_ties,
            Order {
                column_orders: window_func.order_by.to_vec(),
            },
            window_func.partition_by.iter().map(|i| i.index).collect(),
        )
        .into();
        let filter = LogicalFilter::create(topn, other_pred);

        let plan = if let Some(project) = project {
            let referred_cols = collect_input_refs(output_len, project.exprs());
            if !referred_cols.contains(window_func_pos) {
                // No Ranking Output
                project.clone_with_input(filter).into()
            } else {
                // Ranking Output, with project
                project
                    .clone_with_input(over_window.clone_with_input(filter).into())
                    .into()
            }
        } else {
            // Ranking Output, without project
            ctx.warn_to_user("It can be inefficient to output ranking number in Top-N, see https://www.risingwave.dev/docs/current/sql-pattern-topn/ for more information");
            over_window.clone_with_input(filter).into()
        };
        Some(plan)
    }
}

/// Returns `None` if the conditions are too complex or invalid. `Some((limit, offset))` otherwise.
fn handle_rank_preds(rank_preds: &[ExprImpl], window_func_pos: usize) -> Option<(u64, u64)> {
    if rank_preds.is_empty() {
        return None;
    }

    // rank >= lb
    let mut lb: Option<i64> = None;
    // rank <= ub
    let mut ub: Option<i64> = None;
    // rank == eq
    let mut eq: Option<i64> = None;

    for cond in rank_preds {
        if let Some((input_ref, cmp, v)) = cond.as_comparison_const() {
            assert_eq!(input_ref.index, window_func_pos);
            let v = v.cast_implicit(DataType::Int64).ok()?.fold_const().ok()??;
            let v = *v.as_int64();
            match cmp {
                ExprType::LessThanOrEqual => ub = ub.map_or(Some(v), |ub| Some(ub.min(v))),
                ExprType::LessThan => ub = ub.map_or(Some(v - 1), |ub| Some(ub.min(v - 1))),
                ExprType::GreaterThan => lb = lb.map_or(Some(v + 1), |lb| Some(lb.max(v + 1))),
                ExprType::GreaterThanOrEqual => lb = lb.map_or(Some(v), |lb| Some(lb.max(v))),
                _ => unreachable!(),
            }
        } else if let Some((input_ref, v)) = cond.as_eq_const() {
            assert_eq!(input_ref.index, window_func_pos);
            let v = v.cast_implicit(DataType::Int64).ok()?.fold_const().ok()??;
            let v = *v.as_int64();
            if let Some(eq) = eq
                && eq != v
            {
                tracing::warn!(
                    "Failed to optimize rank predicate with conflicting equal conditions."
                );
                return None;
            }
            eq = Some(v)
        } else {
            // TODO: support between and in
            tracing::warn!("Failed to optimize complex rank predicate {:?}", cond);
            return None;
        }
    }

    // Note: rank functions start from 1
    if let Some(eq) = eq {
        if eq < 1 {
            tracing::warn!(
                "Failed to optimize rank predicate with invalid predicate rank={}.",
                eq
            );
            return None;
        }
        let lb = lb.unwrap_or(i64::MIN);
        let ub = ub.unwrap_or(i64::MAX);
        if !(lb <= eq && eq <= ub) {
            tracing::warn!("Failed to optimize rank predicate with conflicting bounds.");
            return None;
        }
        Some((1, (eq - 1) as u64))
    } else {
        match (lb, ub) {
            (Some(lb), Some(ub)) => Some(((ub - lb + 1).max(0) as u64, (lb - 1).max(0) as u64)),
            (Some(lb), None) => Some((LIMIT_ALL_COUNT, (lb - 1).max(0) as u64)),
            (None, Some(ub)) => Some((ub.max(0) as u64, 0)),
            (None, None) => unreachable!(),
        }
    }
}

```

## High-Level Overview

This file (`over_window_to_topn_rule.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 210
- Total characters: 8047
- Identifiers found: 83

### Extracted Identifiers

The following 83 identifiers were extracted from this file:

- `BoxedRule`
- `DataType`
- `DenseRank`
- `ExprImpl`
- `ExprType`
- `FixedBitSet`
- `GenericPlanRef`
- `GreaterThan`
- `GreaterThanOrEqual`
- `LessThan`
- `LessThanOrEqual`
- `LogicalFilter`
- `OVER`
- `OverWindow`
- `OverWindowToTopNRule`
- `PlanRef`
- `PlanTreeNodeUnary`
- `ROW_NUMBER`
- `RisingWave`
- `RowNumber`
- `Some`
- `WindowFuncKind`
- `apply`
- `as_comparison_const`
- `as_eq_const`
- `as_int64`
- `as_logical_filter`
- `as_logical_over_window`
- `as_logical_project`
- `assert_eq`
- `calls`
- `cast_implicit`
- `clone`
- `clone_with_input`
- `collect`
- `collect_input_refs`
- `column_orders`
- `contains`
- `create`
- `ctx`
- `dense_rank`
- `exprs`
- `fold_const`
- `handle_rank_preds`
- `input`
- `input_ref`
- `into`
- `is_empty`
- `is_numbering`
- `iter`

_(... and 33 more)_

## Code Structure

### Functions/Methods (3 found)

- `create()`
- `apply()`
- `handle_rank_preds()`

### Types/Classes (1 found)

- `OverWindowToTopNRule`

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

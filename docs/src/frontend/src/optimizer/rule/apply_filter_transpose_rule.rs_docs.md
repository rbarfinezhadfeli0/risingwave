# Documentation: apply_filter_transpose_rule.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/rule/apply_filter_transpose_rule.rs`
- **Type:** .rs
- **Size:** 3150 characters, 107 lines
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

use itertools::{Either, Itertools};
use risingwave_pb::plan_common::JoinType;

use super::{ApplyOffsetRewriter, BoxedRule, Rule};
use crate::expr::ExprRewriter;
use crate::optimizer::PlanRef;
use crate::optimizer::plan_node::{LogicalApply, LogicalFilter, PlanTreeNodeUnary};
use crate::utils::Condition;

/// Transpose `LogicalApply` and `LogicalFilter`.
///
/// Before:
///
/// ```text
///     LogicalApply
///    /            \
///  Domain      LogicalFilter
///                  |
///                Input
/// ```
///
/// After:
///
/// ```text
///    LogicalFilter
///          |
///     LogicalApply
///    /            \
///  Domain        Input
/// ```
pub struct ApplyFilterTransposeRule {}
impl Rule for ApplyFilterTransposeRule {
    fn apply(&self, plan: PlanRef) -> Option<PlanRef> {
        let apply = plan.as_logical_apply()?;
        let (left, right, on, join_type, correlated_id, correlated_indices, max_one_row) =
            apply.clone().decompose();

        if max_one_row {
            return None;
        }

        assert_eq!(join_type, JoinType::Inner);
        let filter = right.as_logical_filter()?;
        let input = filter.input();

        let mut rewriter =
            ApplyOffsetRewriter::new(left.schema().len(), &correlated_indices, correlated_id);
        // Split predicates in LogicalFilter into correlated expressions and uncorrelated
        // expressions.
        let (cor_exprs, uncor_exprs) =
            filter
                .predicate()
                .clone()
                .into_iter()
                .partition_map(|expr| {
                    let expr = rewriter.rewrite_expr(expr);
                    if rewriter.has_correlated_input_ref() {
                        rewriter.reset_state();
                        Either::Left(expr)
                    } else {
                        Either::Right(expr)
                    }
                });

        let new_on = on.and(Condition {
            conjunctions: cor_exprs,
        });
        let new_apply = LogicalApply::create(
            left,
            input,
            join_type,
            new_on,
            apply.correlated_id(),
            correlated_indices,
            false,
        );
        let new_filter = LogicalFilter::new(
            new_apply,
            Condition {
                conjunctions: uncor_exprs,
            },
        )
        .into();
        Some(new_filter)
    }
}

impl ApplyFilterTransposeRule {
    pub fn create() -> BoxedRule {
        Box::new(ApplyFilterTransposeRule {})
    }
}

```

## High-Level Overview

This file (`apply_filter_transpose_rule.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 107
- Total characters: 3150
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `ApplyFilterTransposeRule`
- `ApplyOffsetRewriter`
- `BoxedRule`
- `ExprRewriter`
- `JoinType`
- `Left`
- `LogicalApply`
- `LogicalFilter`
- `PlanRef`
- `PlanTreeNodeUnary`
- `Right`
- `RisingWave`
- `Some`
- `and`
- `apply`
- `as_logical_apply`
- `as_logical_filter`
- `assert_eq`
- `clone`
- `cor_exprs`
- `correlated_id`
- `correlated_indices`
- `create`
- `decompose`
- `has_correlated_input_ref`
- `input`
- `into`
- `into_iter`
- `join_type`
- `len`
- `let`
- `max_one_row`
- `new`
- `new_apply`
- `new_filter`
- `new_on`
- `partition_map`
- `plan_common`
- `plan_node`
- `predicate`
- `reset_state`
- `rewrite_expr`
- `risingwave_pb`
- `schema`
- `uncor_exprs`

## Code Structure

### Functions/Methods (2 found)

- `apply()`
- `create()`

### Types/Classes (1 found)

- `ApplyFilterTransposeRule`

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

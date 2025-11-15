# Documentation: apply_project_transpose_rule.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/rule/apply_project_transpose_rule.rs`
- **Type:** .rs
- **Size:** 3540 characters, 116 lines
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
use risingwave_pb::plan_common::JoinType;

use super::{ApplyOffsetRewriter, BoxedRule, Rule};
use crate::expr::{ExprImpl, ExprRewriter, InputRef};
use crate::optimizer::PlanRef;
use crate::optimizer::plan_node::{LogicalApply, LogicalProject};

/// Transpose `LogicalApply` and `LogicalProject`.
///
/// Before:
///
/// ```text
///     LogicalApply
///    /            \
///  Domain      LogicalProject
///                  |
///                Input
/// ```
///
/// After:
///
/// ```text
///    LogicalProject
///          |
///    LogicalApply
///    /            \
///  Domain        Input
/// ```
pub struct ApplyProjectTransposeRule {}
impl Rule for ApplyProjectTransposeRule {
    fn apply(&self, plan: PlanRef) -> Option<PlanRef> {
        let apply: &LogicalApply = plan.as_logical_apply()?;
        let (left, right, on, join_type, correlated_id, correlated_indices, max_one_row) =
            apply.clone().decompose();
        let project = right.as_logical_project()?;
        assert_eq!(join_type, JoinType::Inner);

        // Insert all the columns of `LogicalApply`'s left at the beginning of the new
        // `LogicalProject`.
        let mut exprs: Vec<ExprImpl> = left
            .schema()
            .data_types()
            .into_iter()
            .enumerate()
            .map(|(index, data_type)| InputRef::new(index, data_type).into())
            .collect();

        let (proj_exprs, proj_input) = project.clone().decompose();

        // replace correlated_input_ref in project exprs
        let mut rewriter =
            ApplyOffsetRewriter::new(left.schema().len(), &correlated_indices, correlated_id);

        let new_proj_exprs: Vec<ExprImpl> = proj_exprs
            .into_iter()
            .map(|expr| rewriter.rewrite_expr(expr))
            .collect_vec();

        exprs.extend(new_proj_exprs.clone());

        let mut rewriter = ApplyOnConditionRewriter {
            left_input_len: left.schema().len(),
            mapping: new_proj_exprs,
        };
        let new_on = on.rewrite_expr(&mut rewriter);
        let new_apply = LogicalApply::create(
            left,
            proj_input,
            join_type,
            new_on,
            correlated_id,
            correlated_indices,
            max_one_row,
        );

        let new_project = LogicalProject::create(new_apply, exprs);
        Some(new_project)
    }
}

impl ApplyProjectTransposeRule {
    pub fn create() -> BoxedRule {
        Box::new(ApplyProjectTransposeRule {})
    }
}

pub struct ApplyOnConditionRewriter {
    pub left_input_len: usize,
    pub mapping: Vec<ExprImpl>,
}

impl ExprRewriter for ApplyOnConditionRewriter {
    fn rewrite_input_ref(&mut self, input_ref: InputRef) -> ExprImpl {
        if input_ref.index >= self.left_input_len {
            self.mapping[input_ref.index() - self.left_input_len].clone()
        } else {
            input_ref.into()
        }
    }
}

```

## High-Level Overview

This file (`apply_project_transpose_rule.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 116
- Total characters: 3540
- Identifiers found: 52

### Extracted Identifiers

The following 52 identifiers were extracted from this file:

- `ApplyOffsetRewriter`
- `ApplyOnConditionRewriter`
- `ApplyProjectTransposeRule`
- `BoxedRule`
- `ExprImpl`
- `ExprRewriter`
- `InputRef`
- `JoinType`
- `LogicalApply`
- `LogicalProject`
- `PlanRef`
- `RisingWave`
- `Some`
- `apply`
- `as_logical_apply`
- `as_logical_project`
- `assert_eq`
- `clone`
- `collect`
- `collect_vec`
- `correlated_id`
- `correlated_indices`
- `correlated_input_ref`
- `create`
- `data_type`
- `data_types`
- `decompose`
- `enumerate`
- `extend`
- `index`
- `input_ref`
- `into`
- `into_iter`
- `join_type`
- `left_input_len`
- `len`
- `let`
- `map`
- `max_one_row`
- `new`
- `new_apply`
- `new_on`
- `new_proj_exprs`
- `new_project`
- `plan_common`
- `plan_node`
- `proj_exprs`
- `proj_input`
- `rewrite_expr`
- `rewrite_input_ref`

_(... and 2 more)_

## Code Structure

### Functions/Methods (3 found)

- `apply()`
- `create()`
- `rewrite_input_ref()`

### Types/Classes (2 found)

- `ApplyProjectTransposeRule`
- `ApplyOnConditionRewriter`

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

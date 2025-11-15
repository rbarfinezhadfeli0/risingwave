# Documentation: pull_up_correlated_predicate_rule.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/rule/pull_up_correlated_predicate_rule.rs`
- **Type:** .rs
- **Size:** 5941 characters, 168 lines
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
use risingwave_common::util::column_index_mapping::ColIndexMapping;

use super::super::plan_node::*;
use super::{BoxedRule, Rule};
use crate::expr::{CorrelatedId, CorrelatedInputRef, Expr, ExprImpl, ExprRewriter, InputRef};
use crate::optimizer::plan_node::generic::GenericPlanRef;
use crate::optimizer::plan_visitor::{PlanCorrelatedIdFinder, PlanVisitor};
use crate::utils::Condition;

/// This rule is for pattern: Apply->Project->Filter.
///
/// To unnest, we just pull predicates contain correlated variables in Filter into Apply, and
/// convert it into corresponding type of Join.
pub struct PullUpCorrelatedPredicateRule {}
impl Rule for PullUpCorrelatedPredicateRule {
    fn apply(&self, plan: PlanRef) -> Option<PlanRef> {
        let apply = plan.as_logical_apply()?;
        let (apply_left, apply_right, apply_on, join_type, correlated_id, _, max_one_row) =
            apply.clone().decompose();

        if max_one_row {
            return None;
        }

        let project = if let Some(project) = apply_right.as_logical_project() {
            project.clone()
        } else {
            LogicalProject::with_mapping(
                apply_right.clone(),
                ColIndexMapping::identity(apply_right.schema().len()),
            )
        };
        let (mut proj_exprs, _) = project.clone().decompose();

        let input = project.input();
        let filter = input.as_logical_filter()?;

        let mut rewriter = Rewriter {
            input_refs: vec![],
            index: proj_exprs.len() + apply_left.schema().fields().len(),
            correlated_id,
        };
        // Split predicates in LogicalFilter into correlated expressions and uncorrelated
        // expressions.
        let (cor_exprs, uncor_exprs) =
            filter
                .predicate()
                .clone()
                .into_iter()
                .partition_map(|expr| {
                    if expr.has_correlated_input_ref_by_correlated_id(correlated_id) {
                        Either::Left(rewriter.rewrite_expr(expr))
                    } else {
                        Either::Right(expr)
                    }
                });
        // Append `InputRef`s in the predicate expression to be pulled to the project, so that they
        // are accessible by the expression after it is pulled.
        proj_exprs.extend(
            rewriter
                .input_refs
                .drain(..)
                .map(|input_ref| input_ref.into()),
        );

        let filter = LogicalFilter::create(
            filter.input(),
            Condition {
                conjunctions: uncor_exprs,
            },
        );

        let project: PlanRef = LogicalProject::new(filter, proj_exprs).into();

        // Check whether correlated_input_ref with same correlated_id exists for the join right
        // side. If yes, bail out and leave for general subquery unnesting to deal with
        let mut plan_correlated_id_finder = PlanCorrelatedIdFinder::default();
        plan_correlated_id_finder.visit(project.clone());
        if plan_correlated_id_finder.contains(&correlated_id) {
            return None;
        }

        // Merge these expressions with LogicalApply into LogicalJoin.
        let on = apply_on.and(Condition {
            conjunctions: cor_exprs,
        });
        Some(
            LogicalJoin::with_output_indices(
                apply_left,
                project,
                join_type,
                on,
                (0..apply.schema().len()).collect(),
            )
            .into(),
        )
    }
}

/// Rewrites a pulled predicate expression. It is pulled from the right of the apply to the `on`
/// clause.
///
/// Rewrites `correlated_input_ref` (referencing left side) to `input_ref` and shifting `input_ref`
/// (referencing right side).
///
/// Also collects all `InputRef`s, which will be added to the project, so that they are accessible
/// by the expression after it is pulled.
struct Rewriter {
    // All uncorrelated `InputRef`s in the expression.
    pub input_refs: Vec<InputRef>,

    pub index: usize,

    pub correlated_id: CorrelatedId,
}

impl ExprRewriter for Rewriter {
    fn rewrite_correlated_input_ref(
        &mut self,
        correlated_input_ref: CorrelatedInputRef,
    ) -> ExprImpl {
        // Convert correlated_input_ref to input_ref.
        // only rewrite the correlated_input_ref with the same correlated_id
        if correlated_input_ref.correlated_id() == self.correlated_id {
            InputRef::new(
                correlated_input_ref.index(),
                correlated_input_ref.return_type(),
            )
            .into()
        } else {
            correlated_input_ref.into()
        }
    }

    fn rewrite_input_ref(&mut self, input_ref: InputRef) -> ExprImpl {
        let data_type = input_ref.return_type();

        // It will be appended to exprs in LogicalProject, so its index remain the same.
        self.input_refs.push(input_ref);

        // Rewrite input_ref's index to its new location.
        let input_ref = InputRef::new(self.index, data_type);
        self.index += 1;
        input_ref.into()
    }
}

impl PullUpCorrelatedPredicateRule {
    pub fn create() -> BoxedRule {
        Box::new(PullUpCorrelatedPredicateRule {})
    }
}

```

## High-Level Overview

This file (`pull_up_correlated_predicate_rule.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 168
- Total characters: 5941
- Identifiers found: 74

### Extracted Identifiers

The following 74 identifiers were extracted from this file:

- `BoxedRule`
- `ColIndexMapping`
- `CorrelatedId`
- `CorrelatedInputRef`
- `ExprImpl`
- `ExprRewriter`
- `GenericPlanRef`
- `InputRef`
- `Left`
- `LogicalApply`
- `LogicalFilter`
- `LogicalJoin`
- `LogicalProject`
- `PlanCorrelatedIdFinder`
- `PlanRef`
- `PlanVisitor`
- `PullUpCorrelatedPredicateRule`
- `Rewriter`
- `Right`
- `RisingWave`
- `Some`
- `and`
- `apply`
- `apply_left`
- `apply_on`
- `apply_right`
- `as_logical_apply`
- `as_logical_filter`
- `as_logical_project`
- `clone`
- `collect`
- `column_index_mapping`
- `contains`
- `cor_exprs`
- `correlated_id`
- `correlated_input_ref`
- `create`
- `data_type`
- `decompose`
- `default`
- `drain`
- `extend`
- `fields`
- `has_correlated_input_ref_by_correlated_id`
- `identity`
- `index`
- `input`
- `input_ref`
- `input_refs`
- `into`

_(... and 24 more)_

## Code Structure

### Functions/Methods (4 found)

- `apply()`
- `rewrite_correlated_input_ref()`
- `rewrite_input_ref()`
- `create()`

### Types/Classes (2 found)

- `PullUpCorrelatedPredicateRule`
- `Rewriter`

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

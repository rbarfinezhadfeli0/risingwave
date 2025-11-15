# Documentation: plan_correlated_id_finder.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_visitor/plan_correlated_id_finder.rs`
- **Type:** .rs
- **Size:** 4751 characters, 143 lines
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

use std::collections::HashSet;

use super::{DefaultBehavior, DefaultValue};
use crate::PlanRef;
use crate::expr::{CorrelatedId, CorrelatedInputRef, ExprVisitor};
use crate::optimizer::plan_node::{
    LogicalAgg, LogicalFilter, LogicalJoin, LogicalProject, LogicalProjectSet,
    LogicalTableFunction, PlanTreeNode,
};
use crate::optimizer::plan_visitor::PlanVisitor;

#[derive(Default)]
pub struct PlanCorrelatedIdFinder {
    correlated_id_set: HashSet<CorrelatedId>,
}

impl PlanCorrelatedIdFinder {
    pub fn contains(&self, correlated_id: &CorrelatedId) -> bool {
        self.correlated_id_set.contains(correlated_id)
    }

    pub fn find_correlated_id(plan: PlanRef, correlated_id: &CorrelatedId) -> bool {
        let mut plan_correlated_id_finder = Self::default();
        plan_correlated_id_finder.visit(plan);
        plan_correlated_id_finder.contains(correlated_id)
    }
}

impl PlanVisitor for PlanCorrelatedIdFinder {
    /// `correlated_input_ref` can only appear in `LogicalProject`, `LogicalFilter`,
    /// `LogicalJoin` or the `filter` clause of `PlanAggCall` of `LogicalAgg` now.
    type Result = ();

    type DefaultBehavior = impl DefaultBehavior<Self::Result>;

    fn default_behavior() -> Self::DefaultBehavior {
        DefaultValue
    }

    fn visit_logical_join(&mut self, plan: &LogicalJoin) {
        let mut finder = ExprCorrelatedIdFinder::default();
        plan.on().visit_expr(&mut finder);
        self.correlated_id_set.extend(finder.correlated_id_set);

        plan.inputs()
            .into_iter()
            .for_each(|input| self.visit(input));
    }

    fn visit_logical_filter(&mut self, plan: &LogicalFilter) {
        let mut finder = ExprCorrelatedIdFinder::default();
        plan.predicate().visit_expr(&mut finder);
        self.correlated_id_set.extend(finder.correlated_id_set);

        plan.inputs()
            .into_iter()
            .for_each(|input| self.visit(input));
    }

    fn visit_logical_project(&mut self, plan: &LogicalProject) {
        let mut finder = ExprCorrelatedIdFinder::default();
        plan.exprs().iter().for_each(|expr| finder.visit_expr(expr));
        self.correlated_id_set.extend(finder.correlated_id_set);

        plan.inputs()
            .into_iter()
            .for_each(|input| self.visit(input));
    }

    fn visit_logical_agg(&mut self, plan: &LogicalAgg) {
        let mut finder = ExprCorrelatedIdFinder::default();
        plan.agg_calls()
            .iter()
            .for_each(|agg_call| agg_call.filter.visit_expr(&mut finder));
        self.correlated_id_set.extend(finder.correlated_id_set);

        plan.inputs()
            .into_iter()
            .for_each(|input| self.visit(input));
    }

    fn visit_logical_project_set(&mut self, plan: &LogicalProjectSet) {
        let mut finder = ExprCorrelatedIdFinder::default();
        plan.select_list()
            .iter()
            .for_each(|expr| finder.visit_expr(expr));
        self.correlated_id_set.extend(finder.correlated_id_set);

        plan.inputs()
            .into_iter()
            .for_each(|input| self.visit(input));
    }

    fn visit_logical_table_function(&mut self, plan: &LogicalTableFunction) {
        let mut finder = ExprCorrelatedIdFinder::default();
        plan.table_function
            .args
            .iter()
            .for_each(|expr| finder.visit_expr(expr));
        self.correlated_id_set.extend(finder.correlated_id_set);

        plan.inputs()
            .into_iter()
            .for_each(|input| self.visit(input));
    }
}

#[derive(Default)]
pub struct ExprCorrelatedIdFinder {
    correlated_id_set: HashSet<CorrelatedId>,
}

impl ExprCorrelatedIdFinder {
    pub fn contains(&self, correlated_id: &CorrelatedId) -> bool {
        self.correlated_id_set.contains(correlated_id)
    }

    pub fn has_correlated_input_ref(&self) -> bool {
        !self.correlated_id_set.is_empty()
    }
}

impl ExprVisitor for ExprCorrelatedIdFinder {
    fn visit_correlated_input_ref(&mut self, correlated_input_ref: &CorrelatedInputRef) {
        self.correlated_id_set
            .insert(correlated_input_ref.correlated_id());
    }
}

```

## High-Level Overview

This file (`plan_correlated_id_finder.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 143
- Total characters: 4751
- Identifiers found: 54

### Extracted Identifiers

The following 54 identifiers were extracted from this file:

- `CorrelatedId`
- `CorrelatedInputRef`
- `DefaultBehavior`
- `DefaultValue`
- `ExprCorrelatedIdFinder`
- `ExprVisitor`
- `HashSet`
- `LogicalAgg`
- `LogicalFilter`
- `LogicalJoin`
- `LogicalProject`
- `LogicalProjectSet`
- `LogicalTableFunction`
- `PlanAggCall`
- `PlanCorrelatedIdFinder`
- `PlanRef`
- `PlanTreeNode`
- `PlanVisitor`
- `Result`
- `RisingWave`
- `agg_call`
- `agg_calls`
- `contains`
- `correlated_id`
- `correlated_id_set`
- `correlated_input_ref`
- `default`
- `default_behavior`
- `derive`
- `exprs`
- `extend`
- `find_correlated_id`
- `for_each`
- `has_correlated_input_ref`
- `inputs`
- `insert`
- `into_iter`
- `is_empty`
- `iter`
- `plan_correlated_id_finder`
- `plan_node`
- `plan_visitor`
- `predicate`
- `select_list`
- `table_function`
- `visit`
- `visit_correlated_input_ref`
- `visit_expr`
- `visit_logical_agg`
- `visit_logical_filter`

_(... and 4 more)_

## Code Structure

### Functions/Methods (12 found)

- `contains()`
- `find_correlated_id()`
- `default_behavior()`
- `visit_logical_join()`
- `visit_logical_filter()`
- `visit_logical_project()`
- `visit_logical_agg()`
- `visit_logical_project_set()`
- `visit_logical_table_function()`
- `contains()`
- `has_correlated_input_ref()`
- `visit_correlated_input_ref()`

### Types/Classes (2 found)

- `PlanCorrelatedIdFinder`
- `ExprCorrelatedIdFinder`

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

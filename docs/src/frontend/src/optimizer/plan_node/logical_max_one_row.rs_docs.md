# Documentation: logical_max_one_row.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/logical_max_one_row.rs`
- **Type:** .rs
- **Size:** 3965 characters, 121 lines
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

use pretty_xmlish::XmlNode;

use super::generic::DistillUnit;
use super::utils::Distill;
use super::{
    BatchMaxOneRow, ColPrunable, ExprRewritable, Logical, PlanBase, PlanRef, PlanTreeNodeUnary,
    PredicatePushdown, ToBatch, ToStream, gen_filter_and_pushdown, generic,
};
use crate::error::Result;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::plan_node::{
    ColumnPruningContext, PredicatePushdownContext, RewriteStreamContext, ToStreamContext,
};
use crate::utils::{ColIndexMapping, Condition};

/// [`LogicalMaxOneRow`] fetches up to one row from the input, returning an error
/// if the input contains more than one row at runtime. Only available in batch mode.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct LogicalMaxOneRow {
    pub base: PlanBase<Logical>,
    pub(super) core: generic::MaxOneRow<PlanRef>,
}

impl LogicalMaxOneRow {
    fn new(core: generic::MaxOneRow<PlanRef>) -> Self {
        let base = PlanBase::new_logical_with_core(&core);
        LogicalMaxOneRow { base, core }
    }

    pub fn create(input: PlanRef) -> PlanRef {
        let core = generic::MaxOneRow { input };
        Self::new(core).into()
    }
}

impl PlanTreeNodeUnary for LogicalMaxOneRow {
    fn input(&self) -> PlanRef {
        self.core.input.clone()
    }

    fn clone_with_input(&self, input: PlanRef) -> Self {
        let core = generic::MaxOneRow { input };
        Self::new(core)
    }

    fn rewrite_with_input(
        &self,
        input: PlanRef,
        input_col_change: ColIndexMapping,
    ) -> (Self, ColIndexMapping) {
        (self.clone_with_input(input), input_col_change)
    }
}
impl_plan_tree_node_for_unary! {LogicalMaxOneRow}

impl Distill for LogicalMaxOneRow {
    fn distill<'a>(&self) -> XmlNode<'a> {
        self.core.distill_with_name("LogicalMaxOneRow")
    }
}

impl ColPrunable for LogicalMaxOneRow {
    fn prune_col(&self, required_cols: &[usize], ctx: &mut ColumnPruningContext) -> PlanRef {
        let new_input = self.input().prune_col(required_cols, ctx);
        self.clone_with_input(new_input).into()
    }
}

impl ExprRewritable for LogicalMaxOneRow {}

impl ExprVisitable for LogicalMaxOneRow {}

impl PredicatePushdown for LogicalMaxOneRow {
    fn predicate_pushdown(
        &self,
        predicate: Condition,
        ctx: &mut PredicatePushdownContext,
    ) -> PlanRef {
        // Filter can not transpose MaxOneRow
        gen_filter_and_pushdown(self, predicate, Condition::true_cond(), ctx)
    }
}

impl ToBatch for LogicalMaxOneRow {
    fn to_batch(&self) -> Result<PlanRef> {
        let input = self.input().to_batch()?;
        let core = generic::MaxOneRow { input };
        Ok(BatchMaxOneRow::new(core).into())
    }
}

impl ToStream for LogicalMaxOneRow {
    fn to_stream(&self, _ctx: &mut ToStreamContext) -> Result<PlanRef> {
        // Check `LogicalOptimizer::gen_optimized_logical_plan_for_stream`.
        unreachable!("should already bail out after subquery unnesting")
    }

    fn logical_rewrite_for_stream(
        &self,
        ctx: &mut RewriteStreamContext,
    ) -> Result<(PlanRef, ColIndexMapping)> {
        let (input, input_col_change) = self.input().logical_rewrite_for_stream(ctx)?;
        let (this, out_col_change) = self.rewrite_with_input(input, input_col_change);
        Ok((this.into(), out_col_change))
    }
}

```

## High-Level Overview

This file (`logical_max_one_row.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 121
- Total characters: 3965
- Identifiers found: 51

### Extracted Identifiers

The following 51 identifiers were extracted from this file:

- `BatchMaxOneRow`
- `ColIndexMapping`
- `ColPrunable`
- `ColumnPruningContext`
- `DistillUnit`
- `ExprRewritable`
- `ExprVisitable`
- `LogicalMaxOneRow`
- `LogicalOptimizer`
- `MaxOneRow`
- `PartialEq`
- `PlanBase`
- `PlanRef`
- `PlanTreeNodeUnary`
- `PredicatePushdown`
- `PredicatePushdownContext`
- `RewriteStreamContext`
- `RisingWave`
- `ToBatch`
- `ToStream`
- `ToStreamContext`
- `XmlNode`
- `clone`
- `clone_with_input`
- `create`
- `derive`
- `distill`
- `distill_with_name`
- `expr_visitable`
- `gen_filter_and_pushdown`
- `gen_optimized_logical_plan_for_stream`
- `impl_plan_tree_node_for_unary`
- `input`
- `input_col_change`
- `into`
- `let`
- `logical_rewrite_for_stream`
- `new`
- `new_input`
- `new_logical_with_core`
- `out_col_change`
- `plan_node`
- `predicate_pushdown`
- `pretty_xmlish`
- `prune_col`
- `pub`
- `required_cols`
- `rewrite_with_input`
- `to_batch`
- `to_stream`

_(... and 1 more)_

## Code Structure

### Functions/Methods (11 found)

- `new()`
- `create()`
- `input()`
- `clone_with_input()`
- `rewrite_with_input()`
- `distill()`
- `prune_col()`
- `predicate_pushdown()`
- `to_batch()`
- `to_stream()`
- `logical_rewrite_for_stream()`

### Types/Classes (1 found)

- `LogicalMaxOneRow`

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

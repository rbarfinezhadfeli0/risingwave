# Documentation: logical_now.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/logical_now.rs`
- **Type:** .rs
- **Size:** 3468 characters, 110 lines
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
use risingwave_common::bail;
use risingwave_common::catalog::Schema;

use super::generic::{self, GenericPlanRef, Mode};
use super::utils::{Distill, childless_record};
use super::{
    ColPrunable, ColumnPruningContext, ExprRewritable, Logical, LogicalFilter, LogicalValues,
    PlanBase, PlanRef, PredicatePushdown, RewriteStreamContext, StreamNow, ToBatch, ToStream,
    ToStreamContext,
};
use crate::error::Result;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::plan_node::utils::column_names_pretty;
use crate::utils::ColIndexMapping;

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct LogicalNow {
    pub base: PlanBase<Logical>,
    core: generic::Now,
}

impl LogicalNow {
    pub fn new(core: generic::Now) -> Self {
        let base = PlanBase::new_logical_with_core(&core);
        Self { base, core }
    }

    pub fn max_one_row(&self) -> bool {
        match self.core.mode {
            Mode::UpdateCurrent => true,
            Mode::GenerateSeries { .. } => false,
        }
    }
}

impl Distill for LogicalNow {
    fn distill<'a>(&self) -> XmlNode<'a> {
        let vec = if self.base.ctx().is_explain_verbose() {
            vec![("output", column_names_pretty(self.schema()))]
        } else {
            vec![]
        };

        childless_record("LogicalNow", vec)
    }
}

impl_plan_tree_node_for_leaf! { LogicalNow }

impl ExprRewritable for LogicalNow {}

impl ExprVisitable for LogicalNow {}

impl PredicatePushdown for LogicalNow {
    fn predicate_pushdown(
        &self,
        predicate: crate::utils::Condition,
        _ctx: &mut super::PredicatePushdownContext,
    ) -> crate::PlanRef {
        LogicalFilter::create(self.clone().into(), predicate)
    }
}

impl ToStream for LogicalNow {
    fn logical_rewrite_for_stream(
        &self,
        _ctx: &mut RewriteStreamContext,
    ) -> Result<(PlanRef, ColIndexMapping)> {
        Ok((self.clone().into(), ColIndexMapping::new(vec![Some(0)], 1)))
    }

    /// `to_stream` is equivalent to `to_stream_with_dist_required(RequiredDist::Any)`
    fn to_stream(&self, _ctx: &mut ToStreamContext) -> Result<PlanRef> {
        Ok(StreamNow::new(self.core.clone()).into())
    }
}

impl ToBatch for LogicalNow {
    fn to_batch(&self) -> Result<PlanRef> {
        bail!("`LogicalNow` can only be converted to stream")
    }
}

/// The trait for column pruning, only logical plan node will use it, though all plan node impl it.
impl ColPrunable for LogicalNow {
    fn prune_col(&self, required_cols: &[usize], _: &mut ColumnPruningContext) -> PlanRef {
        if required_cols.is_empty() {
            LogicalValues::new(vec![], Schema::empty().clone(), self.ctx()).into()
        } else {
            assert_eq!(required_cols, &[0], "we only output one column");
            self.clone().into()
        }
    }
}

```

## High-Level Overview

This file (`logical_now.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 110
- Total characters: 3468
- Identifiers found: 54

### Extracted Identifiers

The following 54 identifiers were extracted from this file:

- `ColIndexMapping`
- `ColPrunable`
- `ColumnPruningContext`
- `ExprRewritable`
- `ExprVisitable`
- `GenerateSeries`
- `GenericPlanRef`
- `LogicalFilter`
- `LogicalNow`
- `LogicalValues`
- `PartialEq`
- `PlanBase`
- `PlanRef`
- `PredicatePushdown`
- `PredicatePushdownContext`
- `RequiredDist`
- `RewriteStreamContext`
- `RisingWave`
- `Some`
- `StreamNow`
- `ToBatch`
- `ToStream`
- `ToStreamContext`
- `UpdateCurrent`
- `XmlNode`
- `assert_eq`
- `childless_record`
- `clone`
- `column_names_pretty`
- `create`
- `ctx`
- `derive`
- `distill`
- `empty`
- `expr_visitable`
- `for`
- `impl_plan_tree_node_for_leaf`
- `into`
- `is_empty`
- `is_explain_verbose`
- `logical_rewrite_for_stream`
- `max_one_row`
- `new`
- `new_logical_with_core`
- `plan_node`
- `predicate_pushdown`
- `pretty_xmlish`
- `prune_col`
- `required_cols`
- `risingwave_common`

_(... and 4 more)_

## Code Structure

### Functions/Methods (8 found)

- `new()`
- `max_one_row()`
- `distill()`
- `predicate_pushdown()`
- `logical_rewrite_for_stream()`
- `to_stream()`
- `to_batch()`
- `prune_col()`

### Types/Classes (2 found)

- `LogicalNow`
- `for`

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

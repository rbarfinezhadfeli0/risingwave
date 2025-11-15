# Documentation: logical_intersect.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/logical_intersect.rs`
- **Type:** .rs
- **Size:** 3556 characters, 115 lines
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
use risingwave_common::catalog::Schema;

use super::utils::impl_distill_by_unit;
use super::{
    ColPrunable, ExprRewritable, Logical, PlanBase, PlanRef, PredicatePushdown, ToBatch, ToStream,
};
use crate::error::Result;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::plan_node::{
    ColumnPruningContext, PlanTreeNode, PredicatePushdownContext, RewriteStreamContext,
    ToStreamContext, generic,
};
use crate::utils::{ColIndexMapping, Condition};

/// `LogicalIntersect` returns the intersect of the rows of its inputs.
/// If `all` is false, it needs to eliminate duplicates.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct LogicalIntersect {
    pub base: PlanBase<Logical>,
    core: generic::Intersect<PlanRef>,
}

impl LogicalIntersect {
    pub fn new(all: bool, inputs: Vec<PlanRef>) -> Self {
        assert!(Schema::all_type_eq(inputs.iter().map(|x| x.schema())));
        let core = generic::Intersect { all, inputs };
        let base = PlanBase::new_logical_with_core(&core);
        LogicalIntersect { base, core }
    }

    pub fn create(all: bool, inputs: Vec<PlanRef>) -> PlanRef {
        LogicalIntersect::new(all, inputs).into()
    }

    pub fn all(&self) -> bool {
        self.core.all
    }
}

impl PlanTreeNode for LogicalIntersect {
    fn inputs(&self) -> smallvec::SmallVec<[crate::optimizer::PlanRef; 2]> {
        self.core.inputs.clone().into_iter().collect()
    }

    fn clone_with_inputs(&self, inputs: &[crate::optimizer::PlanRef]) -> PlanRef {
        Self::new(self.all(), inputs.to_vec()).into()
    }
}

impl_distill_by_unit!(LogicalIntersect, core, "LogicalIntersect");

impl ColPrunable for LogicalIntersect {
    fn prune_col(&self, required_cols: &[usize], ctx: &mut ColumnPruningContext) -> PlanRef {
        let new_inputs = self
            .inputs()
            .iter()
            .map(|input| input.prune_col(required_cols, ctx))
            .collect_vec();
        self.clone_with_inputs(&new_inputs)
    }
}

impl ExprRewritable for LogicalIntersect {}

impl ExprVisitable for LogicalIntersect {}

impl PredicatePushdown for LogicalIntersect {
    fn predicate_pushdown(
        &self,
        predicate: Condition,
        ctx: &mut PredicatePushdownContext,
    ) -> PlanRef {
        let new_inputs = self
            .inputs()
            .iter()
            .map(|input| input.predicate_pushdown(predicate.clone(), ctx))
            .collect_vec();
        self.clone_with_inputs(&new_inputs)
    }
}

impl ToBatch for LogicalIntersect {
    fn to_batch(&self) -> Result<PlanRef> {
        unimplemented!()
    }
}

impl ToStream for LogicalIntersect {
    fn to_stream(&self, _ctx: &mut ToStreamContext) -> Result<PlanRef> {
        unimplemented!()
    }

    fn logical_rewrite_for_stream(
        &self,
        _ctx: &mut RewriteStreamContext,
    ) -> Result<(PlanRef, ColIndexMapping)> {
        unimplemented!()
    }
}

```

## High-Level Overview

This file (`logical_intersect.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 115
- Total characters: 3556
- Identifiers found: 46

### Extracted Identifiers

The following 46 identifiers were extracted from this file:

- `ColIndexMapping`
- `ColPrunable`
- `ColumnPruningContext`
- `ExprRewritable`
- `ExprVisitable`
- `LogicalIntersect`
- `PartialEq`
- `PlanBase`
- `PlanRef`
- `PlanTreeNode`
- `PredicatePushdown`
- `PredicatePushdownContext`
- `RewriteStreamContext`
- `RisingWave`
- `SmallVec`
- `ToBatch`
- `ToStream`
- `ToStreamContext`
- `all`
- `all_type_eq`
- `clone`
- `clone_with_inputs`
- `collect`
- `collect_vec`
- `create`
- `derive`
- `expr_visitable`
- `impl_distill_by_unit`
- `inputs`
- `into`
- `into_iter`
- `iter`
- `logical_rewrite_for_stream`
- `map`
- `new`
- `new_inputs`
- `new_logical_with_core`
- `plan_node`
- `predicate_pushdown`
- `prune_col`
- `required_cols`
- `risingwave_common`
- `schema`
- `to_batch`
- `to_stream`
- `to_vec`

## Code Structure

### Functions/Methods (10 found)

- `new()`
- `create()`
- `all()`
- `inputs()`
- `clone_with_inputs()`
- `prune_col()`
- `predicate_pushdown()`
- `to_batch()`
- `to_stream()`
- `logical_rewrite_for_stream()`

### Types/Classes (1 found)

- `LogicalIntersect`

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

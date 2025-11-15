# Documentation: logical_cte_ref.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/logical_cte_ref.rs`
- **Type:** .rs
- **Size:** 3063 characters, 99 lines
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

use risingwave_common::bail_not_implemented;
use risingwave_common::util::column_index_mapping::ColIndexMapping;

use super::expr_visitable::ExprVisitable;
use super::utils::impl_distill_by_unit;
use super::{
    ColPrunable, ColumnPruningContext, ExprRewritable, Logical, LogicalProject, PlanBase,
    PredicatePushdown, PredicatePushdownContext, RewriteStreamContext, ToBatch, ToStream,
    ToStreamContext, generic,
};
use crate::PlanRef;
use crate::binder::ShareId;
use crate::error::Result;
use crate::utils::Condition;

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct LogicalCteRef {
    pub base: PlanBase<Logical>,
    core: generic::CteRef<PlanRef>,
}

impl LogicalCteRef {
    pub fn new(share_id: ShareId, base_plan: PlanRef) -> Self {
        let core = generic::CteRef::new(share_id, base_plan);
        let base = PlanBase::new_logical_with_core(&core);
        Self { base, core }
    }

    pub fn create(share_id: ShareId, base_plan: PlanRef) -> PlanRef {
        Self::new(share_id, base_plan).into()
    }
}

impl_plan_tree_node_for_leaf! {LogicalCteRef}

impl_distill_by_unit! {LogicalCteRef, core, "LogicalCteRef"}

impl ExprRewritable for LogicalCteRef {}

impl ExprVisitable for LogicalCteRef {}

impl ColPrunable for LogicalCteRef {
    fn prune_col(&self, required_cols: &[usize], _ctx: &mut ColumnPruningContext) -> PlanRef {
        LogicalProject::with_out_col_idx(self.clone().into(), required_cols.iter().copied()).into()
    }
}

impl PredicatePushdown for LogicalCteRef {
    fn predicate_pushdown(
        &self,
        _predicate: Condition,
        _ctx: &mut PredicatePushdownContext,
    ) -> PlanRef {
        self.clone().into()
    }
}

impl ToBatch for LogicalCteRef {
    fn to_batch(&self) -> Result<PlanRef> {
        bail_not_implemented!(
            issue = 15135,
            "recursive CTE not supported for to_batch of LogicalCteRef"
        )
    }
}

impl ToStream for LogicalCteRef {
    fn to_stream(&self, _ctx: &mut ToStreamContext) -> Result<PlanRef> {
        bail_not_implemented!(
            issue = 15135,
            "recursive CTE not supported for to_stream of LogicalCteRef"
        )
    }

    fn logical_rewrite_for_stream(
        &self,
        _ctx: &mut RewriteStreamContext,
    ) -> Result<(PlanRef, ColIndexMapping)> {
        bail_not_implemented!(
            issue = 15135,
            "recursive CTE not supported for logical_rewrite_for_stream of LogicalCteRef"
        )
    }
}

```

## High-Level Overview

This file (`logical_cte_ref.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 99
- Total characters: 3063
- Identifiers found: 42

### Extracted Identifiers

The following 42 identifiers were extracted from this file:

- `ColIndexMapping`
- `ColPrunable`
- `ColumnPruningContext`
- `CteRef`
- `ExprRewritable`
- `ExprVisitable`
- `LogicalCteRef`
- `LogicalProject`
- `PartialEq`
- `PlanBase`
- `PlanRef`
- `PredicatePushdown`
- `PredicatePushdownContext`
- `RewriteStreamContext`
- `RisingWave`
- `ShareId`
- `ToBatch`
- `ToStream`
- `ToStreamContext`
- `bail_not_implemented`
- `base_plan`
- `clone`
- `column_index_mapping`
- `copied`
- `create`
- `derive`
- `expr_visitable`
- `impl_distill_by_unit`
- `impl_plan_tree_node_for_leaf`
- `into`
- `iter`
- `logical_rewrite_for_stream`
- `new`
- `new_logical_with_core`
- `predicate_pushdown`
- `prune_col`
- `required_cols`
- `risingwave_common`
- `share_id`
- `to_batch`
- `to_stream`
- `with_out_col_idx`

## Code Structure

### Functions/Methods (7 found)

- `new()`
- `create()`
- `prune_col()`
- `predicate_pushdown()`
- `to_batch()`
- `to_stream()`
- `logical_rewrite_for_stream()`

### Types/Classes (1 found)

- `LogicalCteRef`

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

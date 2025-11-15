# Documentation: batch_project_set.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/batch_project_set.rs`
- **Type:** .rs
- **Size:** 3356 characters, 111 lines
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
use risingwave_pb::batch_plan::ProjectSetNode;
use risingwave_pb::batch_plan::plan_node::NodeBody;

use super::batch::prelude::*;
use super::utils::impl_distill_by_unit;
use super::{ExprRewritable, generic};
use crate::error::Result;
use crate::expr::{ExprRewriter, ExprVisitor};
use crate::optimizer::PlanRef;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::plan_node::{
    PlanBase, PlanTreeNodeUnary, ToBatchPb, ToDistributedBatch, ToLocalBatch,
};
use crate::utils::ColIndexMappingRewriteExt;

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct BatchProjectSet {
    pub base: PlanBase<Batch>,
    core: generic::ProjectSet<PlanRef>,
}

impl BatchProjectSet {
    pub fn new(core: generic::ProjectSet<PlanRef>) -> Self {
        let distribution = core
            .i2o_col_mapping()
            .rewrite_provided_distribution(core.input.distribution());

        let base =
            PlanBase::new_batch_with_core(&core, distribution, core.get_out_column_index_order());
        BatchProjectSet { base, core }
    }
}

impl_distill_by_unit!(BatchProjectSet, core, "BatchProjectSet");

impl PlanTreeNodeUnary for BatchProjectSet {
    fn input(&self) -> PlanRef {
        self.core.input.clone()
    }

    fn clone_with_input(&self, input: PlanRef) -> Self {
        let mut core = self.core.clone();
        core.input = input;
        Self::new(core)
    }
}

impl_plan_tree_node_for_unary! { BatchProjectSet }

impl ToDistributedBatch for BatchProjectSet {
    fn to_distributed(&self) -> Result<PlanRef> {
        let new_input = self.input().to_distributed()?;
        Ok(self.clone_with_input(new_input).into())
    }

    // TODO: implement to_distributed_with_required like BatchProject
}

impl ToBatchPb for BatchProjectSet {
    fn to_batch_prost_body(&self) -> NodeBody {
        NodeBody::ProjectSet(ProjectSetNode {
            select_list: self
                .core
                .select_list
                .iter()
                .map(|select_item| select_item.to_project_set_select_item_proto())
                .collect_vec(),
        })
    }
}

impl ToLocalBatch for BatchProjectSet {
    fn to_local(&self) -> Result<PlanRef> {
        let new_input = self.input().to_local()?;
        Ok(self.clone_with_input(new_input).into())
    }
}

impl ExprRewritable for BatchProjectSet {
    fn has_rewritable_expr(&self) -> bool {
        true
    }

    fn rewrite_exprs(&self, r: &mut dyn ExprRewriter) -> PlanRef {
        let mut core = self.core.clone();
        core.rewrite_exprs(r);
        Self::new(core).into()
    }
}

impl ExprVisitable for BatchProjectSet {
    fn visit_exprs(&self, v: &mut dyn ExprVisitor) {
        self.core.visit_exprs(v);
    }
}

```

## High-Level Overview

This file (`batch_project_set.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 111
- Total characters: 3356
- Identifiers found: 49

### Extracted Identifiers

The following 49 identifiers were extracted from this file:

- `BatchProject`
- `BatchProjectSet`
- `ColIndexMappingRewriteExt`
- `ExprRewritable`
- `ExprRewriter`
- `ExprVisitable`
- `ExprVisitor`
- `NodeBody`
- `PartialEq`
- `PlanBase`
- `PlanRef`
- `PlanTreeNodeUnary`
- `ProjectSet`
- `ProjectSetNode`
- `RisingWave`
- `ToBatchPb`
- `ToDistributedBatch`
- `ToLocalBatch`
- `batch_plan`
- `clone`
- `clone_with_input`
- `collect_vec`
- `derive`
- `distribution`
- `expr_visitable`
- `get_out_column_index_order`
- `has_rewritable_expr`
- `i2o_col_mapping`
- `impl_distill_by_unit`
- `impl_plan_tree_node_for_unary`
- `input`
- `into`
- `iter`
- `map`
- `new`
- `new_batch_with_core`
- `new_input`
- `plan_node`
- `rewrite_exprs`
- `rewrite_provided_distribution`
- `risingwave_pb`
- `select_item`
- `select_list`
- `to_batch_prost_body`
- `to_distributed`
- `to_distributed_with_required`
- `to_local`
- `to_project_set_select_item_proto`
- `visit_exprs`

## Code Structure

### Functions/Methods (9 found)

- `new()`
- `input()`
- `clone_with_input()`
- `to_distributed()`
- `to_batch_prost_body()`
- `to_local()`
- `has_rewritable_expr()`
- `rewrite_exprs()`
- `visit_exprs()`

### Types/Classes (1 found)

- `BatchProjectSet`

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

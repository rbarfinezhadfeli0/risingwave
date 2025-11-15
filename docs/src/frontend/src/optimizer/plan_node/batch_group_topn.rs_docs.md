# Documentation: batch_group_topn.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/batch_group_topn.rs`
- **Type:** .rs
- **Size:** 3200 characters, 97 lines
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

use risingwave_pb::batch_plan::GroupTopNNode;
use risingwave_pb::batch_plan::plan_node::NodeBody;

use super::batch::prelude::*;
use super::utils::impl_distill_by_unit;
use super::{
    ExprRewritable, PlanBase, PlanRef, PlanTreeNodeUnary, ToBatchPb, ToDistributedBatch, generic,
};
use crate::error::Result;
use crate::optimizer::plan_node::ToLocalBatch;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::property::{Order, RequiredDist};

/// `BatchGroupTopN` implements [`super::LogicalTopN`] to find the top N elements with a heap
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct BatchGroupTopN {
    pub base: PlanBase<Batch>,
    core: generic::TopN<PlanRef>,
}

impl BatchGroupTopN {
    pub fn new(core: generic::TopN<PlanRef>) -> Self {
        assert!(!core.group_key.is_empty());
        let base =
            PlanBase::new_batch_with_core(&core, core.input.distribution().clone(), Order::any());
        BatchGroupTopN { base, core }
    }

    fn group_key(&self) -> &[usize] {
        &self.core.group_key
    }
}

impl_distill_by_unit!(BatchGroupTopN, core, "BatchGroupTopN");

impl PlanTreeNodeUnary for BatchGroupTopN {
    fn input(&self) -> PlanRef {
        self.core.input.clone()
    }

    fn clone_with_input(&self, input: PlanRef) -> Self {
        let mut core = self.core.clone();
        core.input = input;
        Self::new(core)
    }
}

impl_plan_tree_node_for_unary! {BatchGroupTopN}

impl ToDistributedBatch for BatchGroupTopN {
    fn to_distributed(&self) -> Result<PlanRef> {
        let input = self.input().to_distributed()?;
        let input = RequiredDist::hash_shard(self.group_key())
            .enforce_if_not_satisfies(input, &Order::any())?;
        Ok(self.clone_with_input(input).into())
    }
}

impl ToBatchPb for BatchGroupTopN {
    fn to_batch_prost_body(&self) -> NodeBody {
        let column_orders = self.core.order.to_protobuf();
        NodeBody::GroupTopN(GroupTopNNode {
            limit: self.core.limit_attr.limit(),
            offset: self.core.offset,
            column_orders,
            group_key: self.group_key().iter().map(|c| *c as u32).collect(),
            with_ties: self.core.limit_attr.with_ties(),
        })
    }
}

impl ToLocalBatch for BatchGroupTopN {
    fn to_local(&self) -> Result<PlanRef> {
        let input = self.input().to_local()?;
        let input = RequiredDist::single().enforce_if_not_satisfies(input, &Order::any())?;
        Ok(self.clone_with_input(input).into())
    }
}

impl ExprRewritable for BatchGroupTopN {}

impl ExprVisitable for BatchGroupTopN {}

```

## High-Level Overview

This file (`batch_group_topn.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 97
- Total characters: 3200
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `BatchGroupTopN`
- `ExprRewritable`
- `ExprVisitable`
- `GroupTopN`
- `NodeBody`
- `PartialEq`
- `PlanBase`
- `PlanRef`
- `PlanTreeNodeUnary`
- `RequiredDist`
- `RisingWave`
- `ToBatchPb`
- `ToDistributedBatch`
- `ToLocalBatch`
- `any`
- `batch_plan`
- `clone`
- `clone_with_input`
- `collect`
- `column_orders`
- `derive`
- `distribution`
- `enforce_if_not_satisfies`
- `expr_visitable`
- `group_key`
- `hash_shard`
- `impl_distill_by_unit`
- `impl_plan_tree_node_for_unary`
- `input`
- `into`
- `is_empty`
- `iter`
- `limit`
- `limit_attr`
- `map`
- `new`
- `new_batch_with_core`
- `plan_node`
- `risingwave_pb`
- `single`
- `to_batch_prost_body`
- `to_distributed`
- `to_local`
- `to_protobuf`
- `with_ties`

## Code Structure

### Functions/Methods (7 found)

- `new()`
- `group_key()`
- `input()`
- `clone_with_input()`
- `to_distributed()`
- `to_batch_prost_body()`
- `to_local()`

### Types/Classes (1 found)

- `BatchGroupTopN`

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

# Documentation: batch_expand.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/batch_expand.rs`
- **Type:** .rs
- **Size:** 3271 characters, 105 lines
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
use risingwave_pb::batch_plan::ExpandNode;
use risingwave_pb::batch_plan::expand_node::Subset;
use risingwave_pb::batch_plan::plan_node::NodeBody;

use super::batch::prelude::*;
use super::utils::impl_distill_by_unit;
use super::{ExprRewritable, generic};
use crate::error::Result;
use crate::optimizer::PlanRef;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::plan_node::{
    PlanBase, PlanTreeNodeUnary, ToBatchPb, ToDistributedBatch, ToLocalBatch,
};
use crate::optimizer::property::{Distribution, Order};

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct BatchExpand {
    pub base: PlanBase<Batch>,
    core: generic::Expand<PlanRef>,
}

impl BatchExpand {
    pub fn new(core: generic::Expand<PlanRef>) -> Self {
        let dist = match core.input.distribution() {
            Distribution::Single => Distribution::Single,
            Distribution::SomeShard
            | Distribution::HashShard(_)
            | Distribution::UpstreamHashShard(_, _) => Distribution::SomeShard,
            Distribution::Broadcast => unreachable!(),
        };
        let base = PlanBase::new_batch_with_core(&core, dist, Order::any());
        BatchExpand { base, core }
    }

    pub fn column_subsets(&self) -> &[Vec<usize>] {
        &self.core.column_subsets
    }
}

impl_distill_by_unit!(BatchExpand, core, "BatchExpand");

impl PlanTreeNodeUnary for BatchExpand {
    fn input(&self) -> PlanRef {
        self.core.input.clone()
    }

    fn clone_with_input(&self, input: PlanRef) -> Self {
        let mut core = self.core.clone();
        core.input = input;
        Self::new(core)
    }
}

impl_plan_tree_node_for_unary! { BatchExpand }

impl ToDistributedBatch for BatchExpand {
    fn to_distributed(&self) -> Result<PlanRef> {
        let new_input = self.input().to_distributed()?;
        Ok(self.clone_with_input(new_input).into())
    }
}

impl ToBatchPb for BatchExpand {
    fn to_batch_prost_body(&self) -> NodeBody {
        NodeBody::Expand(ExpandNode {
            column_subsets: self
                .column_subsets()
                .iter()
                .map(|subset| subset_to_protobuf(subset))
                .collect_vec(),
        })
    }
}

fn subset_to_protobuf(subset: &[usize]) -> Subset {
    let column_indices = subset.iter().map(|key| *key as u32).collect_vec();
    Subset { column_indices }
}

impl ToLocalBatch for BatchExpand {
    fn to_local(&self) -> Result<PlanRef> {
        let new_input = self.input().to_local()?;
        Ok(self.clone_with_input(new_input).into())
    }
}

impl ExprRewritable for BatchExpand {}

impl ExprVisitable for BatchExpand {}

```

## High-Level Overview

This file (`batch_expand.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 105
- Total characters: 3271
- Identifiers found: 43

### Extracted Identifiers

The following 43 identifiers were extracted from this file:

- `BatchExpand`
- `Expand`
- `ExpandNode`
- `ExprRewritable`
- `ExprVisitable`
- `HashShard`
- `NodeBody`
- `PartialEq`
- `PlanBase`
- `PlanRef`
- `PlanTreeNodeUnary`
- `RisingWave`
- `SomeShard`
- `ToBatchPb`
- `ToDistributedBatch`
- `ToLocalBatch`
- `UpstreamHashShard`
- `any`
- `batch_plan`
- `clone`
- `clone_with_input`
- `collect_vec`
- `column_indices`
- `column_subsets`
- `derive`
- `distribution`
- `expand_node`
- `expr_visitable`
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
- `risingwave_pb`
- `subset_to_protobuf`
- `to_batch_prost_body`
- `to_distributed`
- `to_local`

## Code Structure

### Functions/Methods (8 found)

- `new()`
- `column_subsets()`
- `input()`
- `clone_with_input()`
- `to_distributed()`
- `to_batch_prost_body()`
- `subset_to_protobuf()`
- `to_local()`

### Types/Classes (1 found)

- `BatchExpand`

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

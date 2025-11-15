# Documentation: batch_union.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/batch_union.rs`
- **Type:** .rs
- **Size:** 3301 characters, 102 lines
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

use risingwave_pb::batch_plan::UnionNode;
use risingwave_pb::batch_plan::plan_node::NodeBody;

use super::batch::prelude::*;
use super::utils::impl_distill_by_unit;
use super::{ExprRewritable, PlanRef, ToBatchPb, ToDistributedBatch, generic};
use crate::error::Result;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::plan_node::{PlanBase, PlanTreeNode, ToLocalBatch};
use crate::optimizer::property::{Distribution, Order, RequiredDist};

/// `BatchUnion` implements [`super::LogicalUnion`]
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct BatchUnion {
    pub base: PlanBase<Batch>,
    core: generic::Union<PlanRef>,
}

impl BatchUnion {
    pub fn new(core: generic::Union<PlanRef>) -> Self {
        let dist = if core
            .inputs
            .iter()
            .all(|input| *input.distribution() == Distribution::Single)
        {
            Distribution::Single
        } else {
            Distribution::SomeShard
        };

        let base = PlanBase::new_batch_with_core(&core, dist, Order::any());
        BatchUnion { base, core }
    }
}

impl_distill_by_unit!(BatchUnion, core, "BatchUnion");

impl PlanTreeNode for BatchUnion {
    fn inputs(&self) -> smallvec::SmallVec<[crate::optimizer::PlanRef; 2]> {
        smallvec::SmallVec::from_vec(self.core.inputs.clone())
    }

    fn clone_with_inputs(&self, inputs: &[crate::optimizer::PlanRef]) -> PlanRef {
        // For batch query, we don't need to clone `source_col`, so just use new.
        let mut new = self.core.clone();
        new.inputs = inputs.to_vec();
        Self::new(new).into()
    }
}

impl ToDistributedBatch for BatchUnion {
    fn to_distributed(&self) -> Result<PlanRef> {
        // TODO: use round robin distribution to improve it
        let new_inputs: Result<Vec<_>> = self
            .inputs()
            .iter()
            .map(|input| {
                RequiredDist::single()
                    .enforce_if_not_satisfies(input.to_distributed()?, &Order::any())
            })
            .collect();
        Ok(self.clone_with_inputs(&new_inputs?))
    }
}

impl ToBatchPb for BatchUnion {
    fn to_batch_prost_body(&self) -> NodeBody {
        NodeBody::Union(UnionNode {})
    }
}

impl ToLocalBatch for BatchUnion {
    fn to_local(&self) -> Result<PlanRef> {
        let new_inputs: Result<Vec<_>> = self
            .inputs()
            .iter()
            .map(|input| {
                RequiredDist::single().enforce_if_not_satisfies(input.to_local()?, &Order::any())
            })
            .collect();
        Ok(self.clone_with_inputs(&new_inputs?))
    }
}

impl ExprRewritable for BatchUnion {}

impl ExprVisitable for BatchUnion {}

```

## High-Level Overview

This file (`batch_union.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 102
- Total characters: 3301
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `BatchUnion`
- `ExprRewritable`
- `ExprVisitable`
- `LogicalUnion`
- `NodeBody`
- `PartialEq`
- `PlanBase`
- `PlanRef`
- `PlanTreeNode`
- `RequiredDist`
- `RisingWave`
- `SmallVec`
- `SomeShard`
- `ToBatchPb`
- `ToDistributedBatch`
- `ToLocalBatch`
- `Union`
- `UnionNode`
- `all`
- `any`
- `batch_plan`
- `clone`
- `clone_with_inputs`
- `collect`
- `derive`
- `distribution`
- `enforce_if_not_satisfies`
- `expr_visitable`
- `from_vec`
- `impl_distill_by_unit`
- `inputs`
- `into`
- `iter`
- `map`
- `new`
- `new_batch_with_core`
- `new_inputs`
- `plan_node`
- `risingwave_pb`
- `single`
- `source_col`
- `to_batch_prost_body`
- `to_distributed`
- `to_local`
- `to_vec`

## Code Structure

### Functions/Methods (6 found)

- `new()`
- `inputs()`
- `clone_with_inputs()`
- `to_distributed()`
- `to_batch_prost_body()`
- `to_local()`

### Types/Classes (1 found)

- `BatchUnion`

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

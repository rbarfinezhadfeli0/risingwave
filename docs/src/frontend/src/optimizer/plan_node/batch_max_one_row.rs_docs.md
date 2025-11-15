# Documentation: batch_max_one_row.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/batch_max_one_row.rs`
- **Type:** .rs
- **Size:** 2924 characters, 93 lines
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
use risingwave_pb::batch_plan::MaxOneRowNode;
use risingwave_pb::batch_plan::plan_node::NodeBody;

use super::batch::prelude::*;
use super::generic::DistillUnit;
use super::utils::Distill;
use super::{
    ExprRewritable, PlanBase, PlanRef, PlanTreeNodeUnary, ToBatchPb, ToDistributedBatch, generic,
};
use crate::error::Result;
use crate::optimizer::plan_node::ToLocalBatch;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::property::{Order, RequiredDist};

/// [`BatchMaxOneRow`] fetches up to one row from the input, returning an error
/// if the input contains more than one row at runtime.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct BatchMaxOneRow {
    pub base: PlanBase<Batch>,
    core: generic::MaxOneRow<PlanRef>,
}

impl BatchMaxOneRow {
    pub fn new(core: generic::MaxOneRow<PlanRef>) -> Self {
        let base = PlanBase::new_batch_with_core(
            &core,
            core.input.distribution().clone(),
            core.input.order().clone(),
        );
        BatchMaxOneRow { base, core }
    }
}

impl PlanTreeNodeUnary for BatchMaxOneRow {
    fn input(&self) -> PlanRef {
        self.core.input.clone()
    }

    fn clone_with_input(&self, input: PlanRef) -> Self {
        let core = generic::MaxOneRow { input };

        Self::new(core)
    }
}
impl_plan_tree_node_for_unary! {BatchMaxOneRow}

impl Distill for BatchMaxOneRow {
    fn distill<'a>(&self) -> XmlNode<'a> {
        self.core.distill_with_name("BatchMaxOneRow")
    }
}

impl ToDistributedBatch for BatchMaxOneRow {
    fn to_distributed(&self) -> Result<PlanRef> {
        let new_input = RequiredDist::single()
            .enforce_if_not_satisfies(self.input().to_distributed()?, &Order::any())?;
        Ok(self.clone_with_input(new_input).into())
    }
}

impl ToBatchPb for BatchMaxOneRow {
    fn to_batch_prost_body(&self) -> NodeBody {
        NodeBody::MaxOneRow(MaxOneRowNode {})
    }
}

impl ToLocalBatch for BatchMaxOneRow {
    fn to_local(&self) -> Result<PlanRef> {
        let new_input = RequiredDist::single()
            .enforce_if_not_satisfies(self.input().to_local()?, &Order::any())?;
        Ok(self.clone_with_input(new_input).into())
    }
}

impl ExprRewritable for BatchMaxOneRow {}

impl ExprVisitable for BatchMaxOneRow {}

```

## High-Level Overview

This file (`batch_max_one_row.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 93
- Total characters: 2924
- Identifiers found: 41

### Extracted Identifiers

The following 41 identifiers were extracted from this file:

- `BatchMaxOneRow`
- `DistillUnit`
- `ExprRewritable`
- `ExprVisitable`
- `MaxOneRow`
- `MaxOneRowNode`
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
- `XmlNode`
- `any`
- `batch_plan`
- `clone`
- `clone_with_input`
- `derive`
- `distill`
- `distill_with_name`
- `distribution`
- `enforce_if_not_satisfies`
- `expr_visitable`
- `impl_plan_tree_node_for_unary`
- `input`
- `into`
- `new`
- `new_batch_with_core`
- `new_input`
- `order`
- `plan_node`
- `pretty_xmlish`
- `risingwave_pb`
- `single`
- `to_batch_prost_body`
- `to_distributed`
- `to_local`

## Code Structure

### Functions/Methods (7 found)

- `new()`
- `input()`
- `clone_with_input()`
- `distill()`
- `to_distributed()`
- `to_batch_prost_body()`
- `to_local()`

### Types/Classes (1 found)

- `BatchMaxOneRow`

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

# Documentation: batch_over_window.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/batch_over_window.rs`
- **Type:** .rs
- **Size:** 3969 characters, 130 lines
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

use risingwave_common::util::sort_util::{ColumnOrder, OrderType};
use risingwave_pb::batch_plan::SortOverWindowNode;
use risingwave_pb::batch_plan::plan_node::NodeBody;

use super::batch::prelude::*;
use super::generic::PlanWindowFunction;
use super::utils::impl_distill_by_unit;
use super::{
    ExprRewritable, PlanBase, PlanRef, PlanTreeNodeUnary, ToBatchPb, ToDistributedBatch,
    ToLocalBatch, generic,
};
use crate::error::Result;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::property::{Order, RequiredDist};

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct BatchOverWindow {
    pub base: PlanBase<Batch>,
    core: generic::OverWindow<PlanRef>,
}

impl BatchOverWindow {
    pub fn new(core: generic::OverWindow<PlanRef>) -> Self {
        assert!(core.funcs_have_same_partition_and_order());

        let input = &core.input;
        let input_dist = input.distribution().clone();

        let order = Order::new(
            core.partition_key_indices()
                .into_iter()
                .map(|idx| ColumnOrder::new(idx, OrderType::default()))
                .chain(core.order_key().iter().cloned())
                .collect(),
        );

        let base = PlanBase::new_batch_with_core(&core, input_dist, order);
        BatchOverWindow { base, core }
    }

    fn expected_input_order(&self) -> Order {
        self.order().clone()
    }
}

impl_distill_by_unit!(BatchOverWindow, core, "BatchOverWindow");

impl PlanTreeNodeUnary for BatchOverWindow {
    fn input(&self) -> PlanRef {
        self.core.input.clone()
    }

    fn clone_with_input(&self, input: PlanRef) -> Self {
        let mut core = self.core.clone();
        core.input = input;
        Self::new(core)
    }
}

impl_plan_tree_node_for_unary! { BatchOverWindow }

impl ToDistributedBatch for BatchOverWindow {
    fn to_distributed(&self) -> Result<PlanRef> {
        let new_input = self.input().to_distributed_with_required(
            &self.expected_input_order(),
            &RequiredDist::shard_by_key(
                self.input().schema().len(),
                &self.core.partition_key_indices(),
            ),
        )?;
        Ok(self.clone_with_input(new_input).into())
    }
}

impl ToLocalBatch for BatchOverWindow {
    fn to_local(&self) -> Result<PlanRef> {
        let new_input = self.input().to_local()?;
        let new_input = RequiredDist::single()
            .enforce_if_not_satisfies(new_input, &self.expected_input_order())?;
        Ok(self.clone_with_input(new_input).into())
    }
}

impl ToBatchPb for BatchOverWindow {
    fn to_batch_prost_body(&self) -> NodeBody {
        let calls = self
            .core
            .window_functions()
            .iter()
            .map(PlanWindowFunction::to_protobuf)
            .collect();
        let partition_by = self
            .core
            .partition_key_indices()
            .into_iter()
            .map(|idx| idx as _)
            .collect();
        let order_by = self
            .core
            .order_key()
            .iter()
            .map(ColumnOrder::to_protobuf)
            .collect();

        NodeBody::SortOverWindow(SortOverWindowNode {
            calls,
            partition_by,
            order_by,
        })
    }
}

impl ExprRewritable for BatchOverWindow {}

impl ExprVisitable for BatchOverWindow {}

```

## High-Level Overview

This file (`batch_over_window.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 130
- Total characters: 3969
- Identifiers found: 62

### Extracted Identifiers

The following 62 identifiers were extracted from this file:

- `BatchOverWindow`
- `ColumnOrder`
- `ExprRewritable`
- `ExprVisitable`
- `NodeBody`
- `OrderType`
- `OverWindow`
- `PartialEq`
- `PlanBase`
- `PlanRef`
- `PlanTreeNodeUnary`
- `PlanWindowFunction`
- `RequiredDist`
- `RisingWave`
- `SortOverWindow`
- `SortOverWindowNode`
- `ToBatchPb`
- `ToDistributedBatch`
- `ToLocalBatch`
- `batch_plan`
- `chain`
- `clone`
- `clone_with_input`
- `cloned`
- `collect`
- `default`
- `derive`
- `distribution`
- `enforce_if_not_satisfies`
- `expected_input_order`
- `expr_visitable`
- `funcs_have_same_partition_and_order`
- `impl_distill_by_unit`
- `impl_plan_tree_node_for_unary`
- `input`
- `input_dist`
- `into`
- `into_iter`
- `iter`
- `len`
- `map`
- `new`
- `new_batch_with_core`
- `new_input`
- `order`
- `order_by`
- `order_key`
- `partition_by`
- `partition_key_indices`
- `plan_node`

_(... and 12 more)_

## Code Structure

### Functions/Methods (7 found)

- `new()`
- `expected_input_order()`
- `input()`
- `clone_with_input()`
- `to_distributed()`
- `to_local()`
- `to_batch_prost_body()`

### Types/Classes (1 found)

- `BatchOverWindow`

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

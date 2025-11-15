# Documentation: batch_sort_agg.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/batch_sort_agg.rs`
- **Type:** .rs
- **Size:** 4666 characters, 150 lines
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

use risingwave_pb::batch_plan::SortAggNode;
use risingwave_pb::batch_plan::plan_node::NodeBody;
use risingwave_pb::expr::ExprNode;

use super::batch::prelude::*;
use super::generic::{self, PlanAggCall};
use super::utils::impl_distill_by_unit;
use super::{ExprRewritable, PlanBase, PlanRef, PlanTreeNodeUnary, ToBatchPb, ToDistributedBatch};
use crate::error::Result;
use crate::expr::{Expr, ExprImpl, ExprRewriter, ExprVisitor, InputRef};
use crate::optimizer::plan_node::ToLocalBatch;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::property::{Order, RequiredDist};
use crate::utils::{ColIndexMappingRewriteExt, IndexSet};

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct BatchSortAgg {
    pub base: PlanBase<Batch>,
    core: generic::Agg<PlanRef>,
    input_order: Order,
}

impl BatchSortAgg {
    pub fn new(core: generic::Agg<PlanRef>) -> Self {
        assert!(!core.group_key.is_empty());
        assert!(core.input_provides_order_on_group_keys());

        let input = core.input.clone();
        let input_dist = input.distribution();
        let dist = core
            .i2o_col_mapping()
            .rewrite_provided_distribution(input_dist);
        let input_order = Order {
            column_orders: input
                .order()
                .column_orders
                .iter()
                .filter(|o| core.group_key.indices().any(|g_k| g_k == o.column_index))
                .cloned()
                .collect(),
        };

        let order = core.i2o_col_mapping().rewrite_provided_order(&input_order);

        let base = PlanBase::new_batch_with_core(&core, dist, order);

        BatchSortAgg {
            base,
            core,
            input_order,
        }
    }

    pub fn agg_calls(&self) -> &[PlanAggCall] {
        &self.core.agg_calls
    }

    pub fn group_key(&self) -> &IndexSet {
        &self.core.group_key
    }
}

impl PlanTreeNodeUnary for BatchSortAgg {
    fn input(&self) -> PlanRef {
        self.core.input.clone()
    }

    fn clone_with_input(&self, input: PlanRef) -> Self {
        let mut core = self.core.clone();
        core.input = input;
        Self::new(core)
    }
}
impl_plan_tree_node_for_unary! { BatchSortAgg }
impl_distill_by_unit!(BatchSortAgg, core, "BatchSortAgg");

impl ToDistributedBatch for BatchSortAgg {
    fn to_distributed(&self) -> Result<PlanRef> {
        let new_input = self.input().to_distributed_with_required(
            &self.input_order,
            &RequiredDist::shard_by_key(self.input().schema().len(), &self.group_key().to_vec()),
        )?;
        Ok(self.clone_with_input(new_input).into())
    }
}

impl ToBatchPb for BatchSortAgg {
    fn to_batch_prost_body(&self) -> NodeBody {
        let input = self.input();
        NodeBody::SortAgg(SortAggNode {
            agg_calls: self
                .agg_calls()
                .iter()
                .map(PlanAggCall::to_protobuf)
                .collect(),
            group_key: self
                .group_key()
                .indices()
                .map(|idx| {
                    ExprImpl::InputRef(InputRef::new(idx, input.schema()[idx].data_type()).into())
                })
                .map(|expr| expr.to_expr_proto())
                .collect::<Vec<ExprNode>>(),
        })
    }
}

impl ToLocalBatch for BatchSortAgg {
    fn to_local(&self) -> Result<PlanRef> {
        let new_input = self.input().to_local()?;

        let new_input =
            RequiredDist::single().enforce_if_not_satisfies(new_input, self.input().order())?;

        Ok(self.clone_with_input(new_input).into())
    }
}

impl ExprRewritable for BatchSortAgg {
    fn has_rewritable_expr(&self) -> bool {
        true
    }

    fn rewrite_exprs(&self, r: &mut dyn ExprRewriter) -> PlanRef {
        let mut new_logical = self.core.clone();
        new_logical.rewrite_exprs(r);
        Self::new(new_logical).into()
    }
}

impl ExprVisitable for BatchSortAgg {
    fn visit_exprs(&self, v: &mut dyn ExprVisitor) {
        self.core.visit_exprs(v);
    }
}

```

## High-Level Overview

This file (`batch_sort_agg.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 150
- Total characters: 4666
- Identifiers found: 75

### Extracted Identifiers

The following 75 identifiers were extracted from this file:

- `BatchSortAgg`
- `ColIndexMappingRewriteExt`
- `ExprImpl`
- `ExprNode`
- `ExprRewritable`
- `ExprRewriter`
- `ExprVisitable`
- `ExprVisitor`
- `IndexSet`
- `InputRef`
- `NodeBody`
- `PartialEq`
- `PlanAggCall`
- `PlanBase`
- `PlanRef`
- `PlanTreeNodeUnary`
- `RequiredDist`
- `RisingWave`
- `SortAgg`
- `SortAggNode`
- `ToBatchPb`
- `ToDistributedBatch`
- `ToLocalBatch`
- `agg_calls`
- `any`
- `batch_plan`
- `clone`
- `clone_with_input`
- `cloned`
- `collect`
- `column_index`
- `column_orders`
- `data_type`
- `derive`
- `distribution`
- `enforce_if_not_satisfies`
- `expr_visitable`
- `filter`
- `g_k`
- `group_key`
- `has_rewritable_expr`
- `i2o_col_mapping`
- `impl_distill_by_unit`
- `impl_plan_tree_node_for_unary`
- `indices`
- `input`
- `input_dist`
- `input_order`
- `input_provides_order_on_group_keys`
- `into`

_(... and 25 more)_

## Code Structure

### Functions/Methods (11 found)

- `new()`
- `agg_calls()`
- `group_key()`
- `input()`
- `clone_with_input()`
- `to_distributed()`
- `to_batch_prost_body()`
- `to_local()`
- `has_rewritable_expr()`
- `rewrite_exprs()`
- `visit_exprs()`

### Types/Classes (1 found)

- `BatchSortAgg`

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

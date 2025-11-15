# Documentation: batch_table_function.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/batch_table_function.rs`
- **Type:** .rs
- **Size:** 3445 characters, 108 lines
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

use pretty_xmlish::{Pretty, XmlNode};
use risingwave_pb::batch_plan::TableFunctionNode;
use risingwave_pb::batch_plan::plan_node::NodeBody;

use super::batch::prelude::*;
use super::utils::{Distill, childless_record};
use super::{ExprRewritable, PlanBase, PlanRef, PlanTreeNodeLeaf, ToBatchPb, ToDistributedBatch};
use crate::error::Result;
use crate::expr::{ExprRewriter, ExprVisitor};
use crate::optimizer::plan_node::ToLocalBatch;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::plan_node::logical_table_function::LogicalTableFunction;
use crate::optimizer::property::{Distribution, Order};

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct BatchTableFunction {
    pub base: PlanBase<Batch>,
    logical: LogicalTableFunction,
}

impl PlanTreeNodeLeaf for BatchTableFunction {}
impl_plan_tree_node_for_leaf!(BatchTableFunction);

impl BatchTableFunction {
    pub fn new(logical: LogicalTableFunction) -> Self {
        Self::with_dist(logical, Distribution::Single)
    }

    pub fn with_dist(logical: LogicalTableFunction, dist: Distribution) -> Self {
        let ctx = logical.base.ctx().clone();
        let base = PlanBase::new_batch(ctx, logical.schema().clone(), dist, Order::any());
        BatchTableFunction { base, logical }
    }

    #[must_use]
    pub fn logical(&self) -> &LogicalTableFunction {
        &self.logical
    }
}

impl Distill for BatchTableFunction {
    fn distill<'a>(&self) -> XmlNode<'a> {
        let data = Pretty::debug(&self.logical.table_function);
        childless_record("BatchTableFunction", vec![("table_function", data)])
    }
}

impl ToDistributedBatch for BatchTableFunction {
    fn to_distributed(&self) -> Result<PlanRef> {
        Ok(Self::with_dist(self.logical().clone(), Distribution::Single).into())
    }
}

impl ToBatchPb for BatchTableFunction {
    fn to_batch_prost_body(&self) -> NodeBody {
        NodeBody::TableFunction(TableFunctionNode {
            table_function: Some(self.logical.table_function.to_protobuf()),
        })
    }
}

impl ToLocalBatch for BatchTableFunction {
    fn to_local(&self) -> Result<PlanRef> {
        Ok(Self::with_dist(self.logical().clone(), Distribution::Single).into())
    }
}

impl ExprRewritable for BatchTableFunction {
    fn has_rewritable_expr(&self) -> bool {
        true
    }

    fn rewrite_exprs(&self, r: &mut dyn ExprRewriter) -> PlanRef {
        Self::new(
            self.logical
                .rewrite_exprs(r)
                .as_logical_table_function()
                .unwrap()
                .clone(),
        )
        .into()
    }
}

impl ExprVisitable for BatchTableFunction {
    fn visit_exprs(&self, v: &mut dyn ExprVisitor) {
        self.logical
            .table_function
            .args
            .iter()
            .for_each(|e| v.visit_expr(e));
    }
}

```

## High-Level Overview

This file (`batch_table_function.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 108
- Total characters: 3445
- Identifiers found: 53

### Extracted Identifiers

The following 53 identifiers were extracted from this file:

- `BatchTableFunction`
- `ExprRewritable`
- `ExprRewriter`
- `ExprVisitable`
- `ExprVisitor`
- `LogicalTableFunction`
- `NodeBody`
- `PartialEq`
- `PlanBase`
- `PlanRef`
- `PlanTreeNodeLeaf`
- `RisingWave`
- `Some`
- `TableFunction`
- `TableFunctionNode`
- `ToBatchPb`
- `ToDistributedBatch`
- `ToLocalBatch`
- `XmlNode`
- `any`
- `as_logical_table_function`
- `batch_plan`
- `childless_record`
- `clone`
- `ctx`
- `debug`
- `derive`
- `distill`
- `expr_visitable`
- `for_each`
- `has_rewritable_expr`
- `impl_plan_tree_node_for_leaf`
- `into`
- `iter`
- `logical`
- `logical_table_function`
- `must_use`
- `new`
- `new_batch`
- `plan_node`
- `pretty_xmlish`
- `rewrite_exprs`
- `risingwave_pb`
- `schema`
- `table_function`
- `to_batch_prost_body`
- `to_distributed`
- `to_local`
- `to_protobuf`
- `unwrap`

_(... and 3 more)_

## Code Structure

### Functions/Methods (10 found)

- `new()`
- `with_dist()`
- `logical()`
- `distill()`
- `to_distributed()`
- `to_batch_prost_body()`
- `to_local()`
- `has_rewritable_expr()`
- `rewrite_exprs()`
- `visit_exprs()`

### Types/Classes (1 found)

- `BatchTableFunction`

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

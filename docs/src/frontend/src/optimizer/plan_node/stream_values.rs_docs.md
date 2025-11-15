# Documentation: stream_values.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/stream_values.rs`
- **Type:** .rs
- **Size:** 3624 characters, 118 lines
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
use risingwave_pb::stream_plan::ValuesNode;
use risingwave_pb::stream_plan::stream_node::NodeBody as ProstStreamNode;
use risingwave_pb::stream_plan::values_node::ExprTuple;

use super::stream::prelude::*;
use super::utils::{Distill, childless_record};
use super::{ExprRewritable, LogicalValues, PlanBase, StreamNode};
use crate::expr::{Expr, ExprImpl, ExprVisitor};
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::property::{Distribution, MonotonicityMap, WatermarkColumns};
use crate::stream_fragmenter::BuildFragmentGraphState;

/// `StreamValues` implements `LogicalValues.to_stream()`
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct StreamValues {
    pub base: PlanBase<Stream>,
    logical: LogicalValues,
}

impl_plan_tree_node_for_leaf! { StreamValues }

impl StreamValues {
    /// `StreamValues` should enforce `Distribution::Single`
    pub fn new(logical: LogicalValues) -> Self {
        let ctx = logical.ctx();
        let base = PlanBase::new_stream(
            ctx,
            logical.schema().clone(),
            logical.stream_key().map(|v| v.to_vec()),
            logical.functional_dependency().clone(),
            Distribution::Single,
            true,
            false,
            WatermarkColumns::new(),
            MonotonicityMap::new(),
        );
        Self { base, logical }
    }

    pub fn logical(&self) -> &LogicalValues {
        &self.logical
    }

    fn row_to_protobuf(&self, row: &[ExprImpl]) -> ExprTuple {
        let cells = row.iter().map(|x| x.to_expr_proto()).collect();
        ExprTuple { cells }
    }
}

impl Distill for StreamValues {
    fn distill<'a>(&self) -> XmlNode<'a> {
        let data = self.logical.rows_pretty();
        childless_record("StreamValues", vec![("rows", data)])
    }
}

impl StreamNode for StreamValues {
    fn to_stream_prost_body(&self, _state: &mut BuildFragmentGraphState) -> ProstStreamNode {
        ProstStreamNode::Values(Box::new(ValuesNode {
            tuples: self
                .logical
                .rows()
                .iter()
                .map(|row| self.row_to_protobuf(row))
                .collect(),
            fields: self
                .logical
                .schema()
                .fields()
                .iter()
                .map(|f| f.to_prost())
                .collect(),
        }))
    }
}

impl ExprRewritable for StreamValues {
    fn has_rewritable_expr(&self) -> bool {
        true
    }

    fn rewrite_exprs(&self, r: &mut dyn crate::expr::ExprRewriter) -> crate::PlanRef {
        Self::new(
            self.logical
                .rewrite_exprs(r)
                .as_logical_values()
                .unwrap()
                .clone(),
        )
        .into()
    }
}

impl ExprVisitable for StreamValues {
    fn visit_exprs(&self, v: &mut dyn ExprVisitor) {
        self.logical
            .rows()
            .iter()
            .flatten()
            .for_each(|e| v.visit_expr(e));
    }
}

```

## High-Level Overview

This file (`stream_values.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 118
- Total characters: 3624
- Identifiers found: 62

### Extracted Identifiers

The following 62 identifiers were extracted from this file:

- `BuildFragmentGraphState`
- `ExprImpl`
- `ExprRewritable`
- `ExprRewriter`
- `ExprTuple`
- `ExprVisitable`
- `ExprVisitor`
- `LogicalValues`
- `MonotonicityMap`
- `NodeBody`
- `PartialEq`
- `PlanBase`
- `PlanRef`
- `ProstStreamNode`
- `RisingWave`
- `StreamNode`
- `StreamValues`
- `Values`
- `ValuesNode`
- `WatermarkColumns`
- `XmlNode`
- `as_logical_values`
- `childless_record`
- `clone`
- `collect`
- `ctx`
- `derive`
- `distill`
- `expr_visitable`
- `fields`
- `flatten`
- `for_each`
- `functional_dependency`
- `has_rewritable_expr`
- `impl_plan_tree_node_for_leaf`
- `into`
- `iter`
- `logical`
- `map`
- `new`
- `new_stream`
- `plan_node`
- `pretty_xmlish`
- `rewrite_exprs`
- `risingwave_pb`
- `row_to_protobuf`
- `rows`
- `rows_pretty`
- `schema`
- `stream_fragmenter`

_(... and 12 more)_

## Code Structure

### Functions/Methods (8 found)

- `new()`
- `logical()`
- `row_to_protobuf()`
- `distill()`
- `to_stream_prost_body()`
- `has_rewritable_expr()`
- `rewrite_exprs()`
- `visit_exprs()`

### Types/Classes (1 found)

- `StreamValues`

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

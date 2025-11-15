# Documentation: stream_dml.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/stream_dml.rs`
- **Type:** .rs
- **Size:** 3389 characters, 102 lines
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
use risingwave_common::catalog::{ColumnDesc, INITIAL_TABLE_VERSION_ID};
use risingwave_pb::stream_plan::stream_node::PbNodeBody;

use super::stream::prelude::*;
use super::utils::{Distill, childless_record};
use super::{ExprRewritable, PlanBase, PlanRef, PlanTreeNodeUnary, StreamNode};
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::property::{MonotonicityMap, WatermarkColumns};
use crate::stream_fragmenter::BuildFragmentGraphState;

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct StreamDml {
    pub base: PlanBase<Stream>,
    input: PlanRef,
    column_descs: Vec<ColumnDesc>,
}

impl StreamDml {
    pub fn new(input: PlanRef, append_only: bool, column_descs: Vec<ColumnDesc>) -> Self {
        let base = PlanBase::new_stream(
            input.ctx(),
            input.schema().clone(),
            input.stream_key().map(|v| v.to_vec()),
            input.functional_dependency().clone(),
            input.distribution().clone(),
            append_only,
            false,                   // TODO(rc): decide EOWC property
            WatermarkColumns::new(), // no watermark if dml is allowed
            MonotonicityMap::new(),  // TODO: derive monotonicity
        );

        Self {
            base,
            input,
            column_descs,
        }
    }

    fn column_names(&self) -> Vec<&str> {
        self.column_descs
            .iter()
            .map(|column_desc| column_desc.name.as_str())
            .collect()
    }
}

impl Distill for StreamDml {
    fn distill<'a>(&self) -> XmlNode<'a> {
        let col = self
            .column_names()
            .iter()
            .map(|n| Pretty::from(n.to_string()))
            .collect();
        let col = Pretty::Array(col);
        childless_record("StreamDml", vec![("columns", col)])
    }
}

impl PlanTreeNodeUnary for StreamDml {
    fn input(&self) -> PlanRef {
        self.input.clone()
    }

    fn clone_with_input(&self, input: PlanRef) -> Self {
        Self::new(input, self.append_only(), self.column_descs.clone())
    }
}

impl_plan_tree_node_for_unary! {StreamDml}

impl StreamNode for StreamDml {
    fn to_stream_prost_body(&self, _state: &mut BuildFragmentGraphState) -> PbNodeBody {
        use risingwave_pb::stream_plan::*;

        PbNodeBody::Dml(Box::new(DmlNode {
            table_id: 0,                                // Meta will fill this table id.
            table_version_id: INITIAL_TABLE_VERSION_ID, // Meta will fill this version id.
            column_descs: self.column_descs.iter().map(Into::into).collect(),
            rate_limit: self.base.ctx().overwrite_options().dml_rate_limit,
        }))
    }
}

impl ExprRewritable for StreamDml {}

impl ExprVisitable for StreamDml {}

```

## High-Level Overview

This file (`stream_dml.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 102
- Total characters: 3389
- Identifiers found: 58

### Extracted Identifiers

The following 58 identifiers were extracted from this file:

- `Array`
- `BuildFragmentGraphState`
- `ColumnDesc`
- `Dml`
- `DmlNode`
- `ExprRewritable`
- `ExprVisitable`
- `MonotonicityMap`
- `PartialEq`
- `PbNodeBody`
- `PlanBase`
- `PlanRef`
- `PlanTreeNodeUnary`
- `RisingWave`
- `StreamDml`
- `StreamNode`
- `TODO`
- `WatermarkColumns`
- `XmlNode`
- `append_only`
- `as_str`
- `childless_record`
- `clone`
- `clone_with_input`
- `collect`
- `column_desc`
- `column_descs`
- `column_names`
- `ctx`
- `derive`
- `distill`
- `distribution`
- `dml_rate_limit`
- `expr_visitable`
- `from`
- `functional_dependency`
- `impl_plan_tree_node_for_unary`
- `input`
- `iter`
- `map`
- `new`
- `new_stream`
- `overwrite_options`
- `plan_node`
- `pretty_xmlish`
- `rate_limit`
- `risingwave_common`
- `risingwave_pb`
- `schema`
- `stream_fragmenter`

_(... and 8 more)_

## Code Structure

### Functions/Methods (6 found)

- `new()`
- `column_names()`
- `distill()`
- `input()`
- `clone_with_input()`
- `to_stream_prost_body()`

### Types/Classes (1 found)

- `StreamDml`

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

# Documentation: stream_row_id_gen.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/stream_row_id_gen.rs`
- **Type:** .rs
- **Size:** 2998 characters, 95 lines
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
use risingwave_pb::stream_plan::stream_node::PbNodeBody;

use super::stream::prelude::*;
use super::utils::{Distill, childless_record};
use super::{ExprRewritable, PlanBase, PlanRef, PlanTreeNodeUnary, StreamNode};
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::property::Distribution;
use crate::stream_fragmenter::BuildFragmentGraphState;

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct StreamRowIdGen {
    pub base: PlanBase<Stream>,
    input: PlanRef,
    row_id_index: usize,
}

impl StreamRowIdGen {
    pub fn new(input: PlanRef, row_id_index: usize) -> Self {
        let distribution = input.distribution().clone();
        Self::new_with_dist(input, row_id_index, distribution)
    }

    /// Create a new `StreamRowIdGen` with a custom distribution.
    pub fn new_with_dist(
        input: PlanRef,
        row_id_index: usize,
        distribution: Distribution,
    ) -> StreamRowIdGen {
        let base = PlanBase::new_stream(
            input.ctx(),
            input.schema().clone(),
            input.stream_key().map(|v| v.to_vec()),
            input.functional_dependency().clone(),
            distribution,
            input.append_only(),
            input.emit_on_window_close(),
            input.watermark_columns().clone(),
            input.columns_monotonicity().clone(),
        );
        Self {
            base,
            input,
            row_id_index,
        }
    }
}

impl Distill for StreamRowIdGen {
    fn distill<'a>(&self) -> XmlNode<'a> {
        let fields = vec![("row_id_index", Pretty::debug(&self.row_id_index))];
        childless_record("StreamRowIdGen", fields)
    }
}

impl PlanTreeNodeUnary for StreamRowIdGen {
    fn input(&self) -> PlanRef {
        self.input.clone()
    }

    fn clone_with_input(&self, input: PlanRef) -> Self {
        Self::new_with_dist(input, self.row_id_index, self.distribution().clone())
    }
}

impl_plan_tree_node_for_unary! {StreamRowIdGen}

impl StreamNode for StreamRowIdGen {
    fn to_stream_prost_body(&self, _state: &mut BuildFragmentGraphState) -> PbNodeBody {
        use risingwave_pb::stream_plan::*;

        PbNodeBody::RowIdGen(Box::new(RowIdGenNode {
            row_id_index: self.row_id_index as _,
        }))
    }
}

impl ExprRewritable for StreamRowIdGen {}

impl ExprVisitable for StreamRowIdGen {}

```

## High-Level Overview

This file (`stream_row_id_gen.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 95
- Total characters: 2998
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `BuildFragmentGraphState`
- `ExprRewritable`
- `ExprVisitable`
- `PartialEq`
- `PbNodeBody`
- `PlanBase`
- `PlanRef`
- `PlanTreeNodeUnary`
- `RisingWave`
- `RowIdGen`
- `RowIdGenNode`
- `StreamNode`
- `StreamRowIdGen`
- `XmlNode`
- `append_only`
- `childless_record`
- `clone`
- `clone_with_input`
- `columns_monotonicity`
- `ctx`
- `debug`
- `derive`
- `distill`
- `distribution`
- `emit_on_window_close`
- `expr_visitable`
- `functional_dependency`
- `impl_plan_tree_node_for_unary`
- `input`
- `map`
- `new`
- `new_stream`
- `new_with_dist`
- `plan_node`
- `pretty_xmlish`
- `risingwave_pb`
- `row_id_index`
- `schema`
- `stream_fragmenter`
- `stream_key`
- `stream_node`
- `stream_plan`
- `to_stream_prost_body`
- `to_vec`
- `watermark_columns`

## Code Structure

### Functions/Methods (6 found)

- `new()`
- `new_with_dist()`
- `distill()`
- `input()`
- `clone_with_input()`
- `to_stream_prost_body()`

### Types/Classes (1 found)

- `StreamRowIdGen`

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

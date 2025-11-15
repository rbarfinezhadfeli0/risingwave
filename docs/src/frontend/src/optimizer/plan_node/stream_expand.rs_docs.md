# Documentation: stream_expand.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/stream_expand.rs`
- **Type:** .rs
- **Size:** 3135 characters, 96 lines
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

use risingwave_pb::stream_plan::ExpandNode;
use risingwave_pb::stream_plan::expand_node::Subset;
use risingwave_pb::stream_plan::stream_node::PbNodeBody;

use super::stream::prelude::*;
use super::utils::impl_distill_by_unit;
use super::{ExprRewritable, PlanBase, PlanRef, PlanTreeNodeUnary, StreamNode, generic};
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::property::{Distribution, MonotonicityMap};
use crate::stream_fragmenter::BuildFragmentGraphState;

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct StreamExpand {
    pub base: PlanBase<Stream>,
    core: generic::Expand<PlanRef>,
}

impl StreamExpand {
    pub fn new(core: generic::Expand<PlanRef>) -> Self {
        let input = core.input.clone();
        let input_len = input.schema().len();

        let dist = match input.distribution() {
            Distribution::Single => Distribution::Single,
            Distribution::SomeShard
            | Distribution::HashShard(_)
            | Distribution::UpstreamHashShard(_, _) => Distribution::SomeShard,
            Distribution::Broadcast => unreachable!(),
        };

        let base = PlanBase::new_stream_with_core(
            &core,
            dist,
            input.append_only(),
            input.emit_on_window_close(),
            input.watermark_columns().right_shift_clone(input_len),
            MonotonicityMap::new(),
        );
        StreamExpand { base, core }
    }

    pub fn column_subsets(&self) -> &[Vec<usize>] {
        &self.core.column_subsets
    }
}

impl PlanTreeNodeUnary for StreamExpand {
    fn input(&self) -> PlanRef {
        self.core.input.clone()
    }

    fn clone_with_input(&self, input: PlanRef) -> Self {
        let mut core = self.core.clone();
        core.input = input;
        Self::new(core)
    }
}

impl_plan_tree_node_for_unary! { StreamExpand }
impl_distill_by_unit!(StreamExpand, core, "StreamExpand");

impl StreamNode for StreamExpand {
    fn to_stream_prost_body(&self, _state: &mut BuildFragmentGraphState) -> PbNodeBody {
        PbNodeBody::Expand(Box::new(ExpandNode {
            column_subsets: self
                .column_subsets()
                .iter()
                .map(|subset| subset_to_protobuf(subset))
                .collect(),
        }))
    }
}

fn subset_to_protobuf(subset: &[usize]) -> Subset {
    let column_indices = subset.iter().map(|key| *key as u32).collect();
    Subset { column_indices }
}

impl ExprRewritable for StreamExpand {}

impl ExprVisitable for StreamExpand {}

```

## High-Level Overview

This file (`stream_expand.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 96
- Total characters: 3135
- Identifiers found: 47

### Extracted Identifiers

The following 47 identifiers were extracted from this file:

- `BuildFragmentGraphState`
- `Expand`
- `ExpandNode`
- `ExprRewritable`
- `ExprVisitable`
- `HashShard`
- `MonotonicityMap`
- `PartialEq`
- `PbNodeBody`
- `PlanBase`
- `PlanRef`
- `PlanTreeNodeUnary`
- `RisingWave`
- `SomeShard`
- `StreamExpand`
- `StreamNode`
- `UpstreamHashShard`
- `append_only`
- `clone`
- `clone_with_input`
- `collect`
- `column_indices`
- `column_subsets`
- `derive`
- `distribution`
- `emit_on_window_close`
- `expand_node`
- `expr_visitable`
- `impl_distill_by_unit`
- `impl_plan_tree_node_for_unary`
- `input`
- `input_len`
- `iter`
- `len`
- `map`
- `new`
- `new_stream_with_core`
- `plan_node`
- `right_shift_clone`
- `risingwave_pb`
- `schema`
- `stream_fragmenter`
- `stream_node`
- `stream_plan`
- `subset_to_protobuf`
- `to_stream_prost_body`
- `watermark_columns`

## Code Structure

### Functions/Methods (6 found)

- `new()`
- `column_subsets()`
- `input()`
- `clone_with_input()`
- `to_stream_prost_body()`
- `subset_to_protobuf()`

### Types/Classes (1 found)

- `StreamExpand`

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

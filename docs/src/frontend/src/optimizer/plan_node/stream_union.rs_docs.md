# Documentation: stream_union.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/stream_union.rs`
- **Type:** .rs
- **Size:** 3915 characters, 112 lines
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

use std::ops::BitAnd;

use fixedbitset::FixedBitSet;
use pretty_xmlish::XmlNode;
use risingwave_pb::stream_plan::UnionNode;
use risingwave_pb::stream_plan::stream_node::PbNodeBody;

use super::stream::prelude::*;
use super::utils::{Distill, childless_record, watermark_pretty};
use super::{ExprRewritable, PlanRef, generic};
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::plan_node::generic::GenericPlanNode;
use crate::optimizer::plan_node::{PlanBase, PlanTreeNode, StreamNode};
use crate::optimizer::property::{Distribution, MonotonicityMap, WatermarkColumns};
use crate::stream_fragmenter::BuildFragmentGraphState;

/// `StreamUnion` implements [`super::LogicalUnion`]
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct StreamUnion {
    pub base: PlanBase<Stream>,
    core: generic::Union<PlanRef>,
}

impl StreamUnion {
    pub fn new(core: generic::Union<PlanRef>) -> Self {
        let inputs = &core.inputs;
        let dist = inputs[0].distribution().clone();
        assert!(inputs.iter().all(|input| *input.distribution() == dist));
        Self::new_with_dist(core, dist)
    }

    pub fn new_with_dist(core: generic::Union<PlanRef>, dist: Distribution) -> Self {
        let inputs = &core.inputs;
        let ctx = core.ctx();

        let watermark_indices = inputs
            .iter()
            .map(|x| x.watermark_columns().index_set().to_bitset())
            .fold(
                {
                    let mut bitset = FixedBitSet::with_capacity(core.schema().len());
                    bitset.toggle_range(..);
                    bitset
                },
                |acc, x| acc.bitand(&x),
            );
        let mut watermark_columns = WatermarkColumns::new();
        for idx in watermark_indices.ones() {
            // XXX(rc): for the sake of simplicity, we assign each watermark column a new group
            watermark_columns.insert(idx, ctx.next_watermark_group_id());
        }

        let base = PlanBase::new_stream_with_core(
            &core,
            dist,
            inputs.iter().all(|x| x.append_only()),
            inputs.iter().all(|x| x.emit_on_window_close()),
            watermark_columns,
            MonotonicityMap::new(),
        );

        StreamUnion { base, core }
    }
}

impl Distill for StreamUnion {
    fn distill<'a>(&self) -> XmlNode<'a> {
        let mut vec = self.core.fields_pretty();
        if let Some(ow) = watermark_pretty(self.base.watermark_columns(), self.schema()) {
            vec.push(("output_watermarks", ow));
        }
        childless_record("StreamUnion", vec)
    }
}

impl PlanTreeNode for StreamUnion {
    fn inputs(&self) -> smallvec::SmallVec<[crate::optimizer::PlanRef; 2]> {
        smallvec::SmallVec::from_vec(self.core.inputs.clone())
    }

    fn clone_with_inputs(&self, inputs: &[crate::optimizer::PlanRef]) -> PlanRef {
        let mut new = self.core.clone();
        new.inputs = inputs.to_vec();
        let dist = self.distribution().clone();
        Self::new_with_dist(new, dist).into()
    }
}

impl StreamNode for StreamUnion {
    fn to_stream_prost_body(&self, _state: &mut BuildFragmentGraphState) -> PbNodeBody {
        PbNodeBody::Union(UnionNode {})
    }
}

impl ExprRewritable for StreamUnion {}

impl ExprVisitable for StreamUnion {}

```

## High-Level Overview

This file (`stream_union.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 112
- Total characters: 3915
- Identifiers found: 67

### Extracted Identifiers

The following 67 identifiers were extracted from this file:

- `BitAnd`
- `BuildFragmentGraphState`
- `ExprRewritable`
- `ExprVisitable`
- `FixedBitSet`
- `GenericPlanNode`
- `LogicalUnion`
- `MonotonicityMap`
- `PartialEq`
- `PbNodeBody`
- `PlanBase`
- `PlanRef`
- `PlanTreeNode`
- `RisingWave`
- `SmallVec`
- `Some`
- `StreamNode`
- `StreamUnion`
- `Union`
- `UnionNode`
- `WatermarkColumns`
- `XXX`
- `XmlNode`
- `all`
- `append_only`
- `bitand`
- `childless_record`
- `clone`
- `clone_with_inputs`
- `ctx`
- `derive`
- `distill`
- `distribution`
- `emit_on_window_close`
- `expr_visitable`
- `fields_pretty`
- `fold`
- `from_vec`
- `index_set`
- `inputs`
- `insert`
- `into`
- `iter`
- `len`
- `map`
- `new`
- `new_stream_with_core`
- `new_with_dist`
- `next_watermark_group_id`
- `ones`

_(... and 17 more)_

## Code Structure

### Functions/Methods (6 found)

- `new()`
- `new_with_dist()`
- `distill()`
- `inputs()`
- `clone_with_inputs()`
- `to_stream_prost_body()`

### Types/Classes (1 found)

- `StreamUnion`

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

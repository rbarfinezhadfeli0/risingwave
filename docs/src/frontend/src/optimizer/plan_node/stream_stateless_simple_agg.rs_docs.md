# Documentation: stream_stateless_simple_agg.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/stream_stateless_simple_agg.rs`
- **Type:** .rs
- **Size:** 4394 characters, 126 lines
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

use itertools::Itertools;
use risingwave_pb::stream_plan::stream_node::PbNodeBody;

use super::generic::{self, PlanAggCall};
use super::stream::prelude::*;
use super::utils::impl_distill_by_unit;
use super::{ExprRewritable, PlanBase, PlanRef, PlanTreeNodeUnary, StreamNode};
use crate::expr::{ExprRewriter, ExprVisitor};
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::property::{MonotonicityMap, RequiredDist, WatermarkColumns};
use crate::stream_fragmenter::BuildFragmentGraphState;

/// Streaming stateless simple agg.
///
/// Should only be used for stateless agg, including `sum`, `count` and *append-only* `min`/`max`.
///
/// The output of `StreamStatelessSimpleAgg` doesn't have pk columns, so the result can only be used
/// by `StreamSimpleAgg`.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct StreamStatelessSimpleAgg {
    pub base: PlanBase<Stream>,
    core: generic::Agg<PlanRef>,
}

impl StreamStatelessSimpleAgg {
    pub fn new(core: generic::Agg<PlanRef>) -> Self {
        let input = core.input.clone();
        let input_dist = input.distribution();
        debug_assert!(input_dist.satisfies(&RequiredDist::AnyShard));

        let mut watermark_columns = WatermarkColumns::new();
        // Watermark column(s) must be in group key.
        for (idx, input_idx) in core.group_key.indices().enumerate() {
            if let Some(wtmk_group) = input.watermark_columns().get_group(input_idx) {
                watermark_columns.insert(idx, wtmk_group);
            }
        }

        let base = PlanBase::new_stream_with_core(
            &core,
            input_dist.clone(),
            input.append_only(),
            input.emit_on_window_close(),
            watermark_columns,
            MonotonicityMap::new(),
        );
        StreamStatelessSimpleAgg { base, core }
    }

    pub fn agg_calls(&self) -> &[PlanAggCall] {
        &self.core.agg_calls
    }
}
impl_distill_by_unit!(StreamStatelessSimpleAgg, core, "StreamStatelessSimpleAgg");

impl PlanTreeNodeUnary for StreamStatelessSimpleAgg {
    fn input(&self) -> PlanRef {
        self.core.input.clone()
    }

    fn clone_with_input(&self, input: PlanRef) -> Self {
        let mut core = self.core.clone();
        core.input = input;
        Self::new(core)
    }
}
impl_plan_tree_node_for_unary! { StreamStatelessSimpleAgg }

impl StreamNode for StreamStatelessSimpleAgg {
    fn to_stream_prost_body(&self, _state: &mut BuildFragmentGraphState) -> PbNodeBody {
        use risingwave_pb::stream_plan::*;
        PbNodeBody::StatelessSimpleAgg(Box::new(SimpleAggNode {
            agg_calls: self
                .agg_calls()
                .iter()
                .map(PlanAggCall::to_protobuf)
                .collect(),
            row_count_index: u32::MAX, // this is not used
            distribution_key: self
                .distribution()
                .dist_column_indices()
                .iter()
                .map(|idx| *idx as u32)
                .collect_vec(),
            agg_call_states: vec![],
            intermediate_state_table: None,
            is_append_only: self.input().append_only(),
            distinct_dedup_tables: Default::default(),
            version: AggNodeVersion::Issue13465 as _,
            must_output_per_barrier: false, // this is not used
        }))
    }
}

impl ExprRewritable for StreamStatelessSimpleAgg {
    fn has_rewritable_expr(&self) -> bool {
        true
    }

    fn rewrite_exprs(&self, r: &mut dyn ExprRewriter) -> PlanRef {
        let mut core = self.core.clone();
        core.rewrite_exprs(r);
        Self::new(core).into()
    }
}

impl ExprVisitable for StreamStatelessSimpleAgg {
    fn visit_exprs(&self, v: &mut dyn ExprVisitor) {
        self.core.visit_exprs(v);
    }
}

```

## High-Level Overview

This file (`stream_stateless_simple_agg.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 126
- Total characters: 4394
- Identifiers found: 73

### Extracted Identifiers

The following 73 identifiers were extracted from this file:

- `AggNodeVersion`
- `AnyShard`
- `BuildFragmentGraphState`
- `ExprRewritable`
- `ExprRewriter`
- `ExprVisitable`
- `ExprVisitor`
- `MonotonicityMap`
- `PartialEq`
- `PbNodeBody`
- `PlanAggCall`
- `PlanBase`
- `PlanRef`
- `PlanTreeNodeUnary`
- `RequiredDist`
- `RisingWave`
- `SimpleAggNode`
- `Some`
- `StatelessSimpleAgg`
- `StreamNode`
- `StreamSimpleAgg`
- `StreamStatelessSimpleAgg`
- `WatermarkColumns`
- `agg_call_states`
- `agg_calls`
- `append_only`
- `clone`
- `clone_with_input`
- `collect`
- `collect_vec`
- `column`
- `debug_assert`
- `default`
- `derive`
- `dist_column_indices`
- `distinct_dedup_tables`
- `distribution`
- `distribution_key`
- `emit_on_window_close`
- `enumerate`
- `expr_visitable`
- `for`
- `get_group`
- `group_key`
- `has_rewritable_expr`
- `impl_distill_by_unit`
- `impl_plan_tree_node_for_unary`
- `indices`
- `input`
- `input_dist`

_(... and 23 more)_

## Code Structure

### Functions/Methods (8 found)

- `new()`
- `agg_calls()`
- `input()`
- `clone_with_input()`
- `to_stream_prost_body()`
- `has_rewritable_expr()`
- `rewrite_exprs()`
- `visit_exprs()`

### Types/Classes (1 found)

- `StreamStatelessSimpleAgg`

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

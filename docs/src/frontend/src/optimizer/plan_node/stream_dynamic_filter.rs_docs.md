# Documentation: stream_dynamic_filter.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/stream_dynamic_filter.rs`
- **Type:** .rs
- **Size:** 7533 characters, 188 lines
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
pub use risingwave_pb::expr::expr_node::Type as ExprType;
use risingwave_pb::stream_plan::DynamicFilterNode;
use risingwave_pb::stream_plan::stream_node::NodeBody;

use super::generic::{DynamicFilter, GenericPlanNode};
use super::stream::prelude::*;
use super::utils::{
    Distill, childless_record, column_names_pretty, plan_node_name, watermark_pretty,
};
use super::{ExprRewritable, generic};
use crate::expr::Expr;
use crate::optimizer::PlanRef;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::plan_node::{PlanBase, PlanTreeNodeBinary, StreamNode};
use crate::optimizer::property::{MonotonicityMap, WatermarkColumns};
use crate::stream_fragmenter::BuildFragmentGraphState;

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct StreamDynamicFilter {
    pub base: PlanBase<Stream>,
    core: generic::DynamicFilter<PlanRef>,
    cleaned_by_watermark: bool,
}

impl StreamDynamicFilter {
    pub fn new(core: DynamicFilter<PlanRef>) -> Self {
        let right_non_decreasing = core.right().columns_monotonicity()[0].is_non_decreasing();
        let condition_always_relax = right_non_decreasing
            && matches!(
                core.comparator(),
                ExprType::LessThan | ExprType::LessThanOrEqual
            );

        let out_append_only = if condition_always_relax {
            core.left().append_only()
        } else {
            false
        };

        let base = PlanBase::new_stream_with_core(
            &core,
            core.left().distribution().clone(),
            out_append_only,
            false, // TODO(rc): decide EOWC property
            Self::derive_watermark_columns(&core),
            MonotonicityMap::new(), // TODO: derive monotonicity
        );
        let cleaned_by_watermark = Self::cleaned_by_watermark(&core);
        Self {
            base,
            core,
            cleaned_by_watermark,
        }
    }

    fn derive_watermark_columns(core: &DynamicFilter<PlanRef>) -> WatermarkColumns {
        let mut res = WatermarkColumns::new();
        let rhs_watermark_columns = core.right().watermark_columns();
        if rhs_watermark_columns.contains(0) {
            match core.comparator() {
                // We can derive output watermark only if the output is supposed to be always >= rhs.
                // While we have to keep in mind that, the propagation of watermark messages from
                // the right input must be delayed until `Update`/`Delete`s are sent to downstream,
                // otherwise, we will have watermark messages sent before the `Delete` of old rows.
                ExprType::GreaterThan | ExprType::GreaterThanOrEqual => {
                    // The watermark is generated for the left column according to the right side, but
                    // not directly derived from the right side. So, let's assign a new group for it.
                    res.insert(core.left_index(), core.ctx().next_watermark_group_id());
                }
                _ => {}
            }
        }
        res
    }

    fn cleaned_by_watermark(core: &DynamicFilter<PlanRef>) -> bool {
        let rhs_watermark_columns = core.right().watermark_columns();
        if rhs_watermark_columns.contains(0) {
            match core.comparator() {
                ExprType::GreaterThan | ExprType::GreaterThanOrEqual => {
                    // For >= and >, watermark on rhs means there's no change that rows older than the watermark will
                    // ever be `Insert`ed again. So, we can clean up the state table. In this case, future lhs inputs
                    // that are less than the watermark can be safely ignored, and hence watermark can be propagated to
                    // downstream. See `derive_watermark_columns`.
                    true
                }
                ExprType::LessThan | ExprType::LessThanOrEqual => {
                    // For <= and <, watermark on rhs means all rows older than the watermark should already be emitted,
                    // and future lhs inputs should be directly passed to downstream without any state table operation.
                    // So, the state table can be cleaned up.
                    true
                }
                _ => unreachable!(),
            }
        } else {
            false
        }
    }
}

impl Distill for StreamDynamicFilter {
    fn distill<'a>(&self) -> XmlNode<'a> {
        let verbose = self.base.ctx().is_explain_verbose();
        let pred = self.core.pretty_field();
        let mut vec = Vec::with_capacity(if verbose { 3 } else { 2 });
        vec.push(("predicate", pred));
        if let Some(ow) = watermark_pretty(self.base.watermark_columns(), self.schema()) {
            vec.push(("output_watermarks", ow));
        }
        vec.push(("output", column_names_pretty(self.schema())));
        if self.cleaned_by_watermark {
            vec.push((
                "cleaned_by_watermark",
                Pretty::display(&self.cleaned_by_watermark),
            ));
        }
        childless_record(
            plan_node_name!(
                "StreamDynamicFilter",
                { "append_only", self.append_only() },
            ),
            vec,
        )
    }
}

impl PlanTreeNodeBinary for StreamDynamicFilter {
    fn left(&self) -> PlanRef {
        self.core.left().clone()
    }

    fn right(&self) -> PlanRef {
        self.core.right().clone()
    }

    fn clone_with_left_right(&self, left: PlanRef, right: PlanRef) -> Self {
        Self::new(self.core.clone_with_left_right(left, right))
    }
}

impl_plan_tree_node_for_binary! { StreamDynamicFilter }

impl StreamNode for StreamDynamicFilter {
    fn to_stream_prost_body(&self, state: &mut BuildFragmentGraphState) -> NodeBody {
        use generic::dynamic_filter::*;
        let cleaned_by_watermark = self.cleaned_by_watermark;
        let condition = self
            .core
            .predicate()
            .as_expr_unless_true()
            .map(|x| x.to_expr_proto());
        let left_index = self.core.left_index();
        let left_table = infer_left_internal_table_catalog(&self.base, left_index)
            .with_id(state.gen_table_id_wrapped())
            .with_cleaned_by_watermark(cleaned_by_watermark);
        let right = self.right();
        let right_table = infer_right_internal_table_catalog(right.plan_base())
            .with_id(state.gen_table_id_wrapped());
        #[allow(deprecated)]
        NodeBody::DynamicFilter(Box::new(DynamicFilterNode {
            left_key: left_index as u32,
            condition,
            left_table: Some(left_table.to_internal_table_prost()),
            right_table: Some(right_table.to_internal_table_prost()),
            condition_always_relax: false, // deprecated
        }))
    }
}

impl ExprRewritable for StreamDynamicFilter {}

impl ExprVisitable for StreamDynamicFilter {}

```

## High-Level Overview

This file (`stream_dynamic_filter.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 188
- Total characters: 7533
- Identifiers found: 86

### Extracted Identifiers

The following 86 identifiers were extracted from this file:

- `BuildFragmentGraphState`
- `DynamicFilter`
- `DynamicFilterNode`
- `ExprRewritable`
- `ExprType`
- `ExprVisitable`
- `GenericPlanNode`
- `GreaterThan`
- `GreaterThanOrEqual`
- `LessThan`
- `LessThanOrEqual`
- `MonotonicityMap`
- `NodeBody`
- `PartialEq`
- `PlanBase`
- `PlanRef`
- `PlanTreeNodeBinary`
- `RisingWave`
- `Some`
- `StreamDynamicFilter`
- `StreamNode`
- `TODO`
- `WatermarkColumns`
- `XmlNode`
- `allow`
- `append_only`
- `as_expr_unless_true`
- `childless_record`
- `cleaned_by_watermark`
- `clone`
- `clone_with_left_right`
- `column_names_pretty`
- `columns_monotonicity`
- `comparator`
- `condition_always_relax`
- `contains`
- `ctx`
- `derive`
- `derive_watermark_columns`
- `display`
- `distill`
- `distribution`
- `dynamic_filter`
- `expr_node`
- `expr_visitable`
- `gen_table_id_wrapped`
- `impl_plan_tree_node_for_binary`
- `infer_left_internal_table_catalog`
- `infer_right_internal_table_catalog`
- `insert`

_(... and 36 more)_

## Code Structure

### Functions/Methods (8 found)

- `new()`
- `derive_watermark_columns()`
- `cleaned_by_watermark()`
- `distill()`
- `left()`
- `right()`
- `clone_with_left_right()`
- `to_stream_prost_body()`

### Types/Classes (1 found)

- `StreamDynamicFilter`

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

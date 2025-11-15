# Documentation: stream_dedup.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/stream_dedup.rs`
- **Type:** .rs
- **Size:** 3533 characters, 110 lines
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
use risingwave_common::util::sort_util::OrderType;
use risingwave_pb::stream_plan::DedupNode;
use risingwave_pb::stream_plan::stream_node::PbNodeBody;

use super::generic::GenericPlanNode;
use super::stream::prelude::*;
use super::utils::{TableCatalogBuilder, impl_distill_by_unit};
use super::{ExprRewritable, PlanBase, PlanTreeNodeUnary, StreamNode, generic};
use crate::TableCatalog;
use crate::optimizer::plan_node::PlanRef;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::stream_fragmenter::BuildFragmentGraphState;

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct StreamDedup {
    pub base: PlanBase<Stream>,
    core: generic::Dedup<PlanRef>,
}

impl StreamDedup {
    pub fn new(core: generic::Dedup<PlanRef>) -> Self {
        let input = core.input.clone();
        // A dedup operator must be append-only.
        assert!(input.append_only());

        let base = PlanBase::new_stream_with_core(
            &core,
            input.distribution().clone(),
            true,
            input.emit_on_window_close(),
            input.watermark_columns().clone(),
            input.columns_monotonicity().clone(),
        );
        StreamDedup { base, core }
    }

    pub fn infer_internal_table_catalog(&self) -> TableCatalog {
        let schema = self.core.schema();
        let mut builder = TableCatalogBuilder::default();

        schema.fields().iter().for_each(|field| {
            builder.add_column(field);
        });

        self.core.dedup_cols.iter().for_each(|idx| {
            builder.add_order_column(*idx, OrderType::ascending());
        });

        let read_prefix_len_hint = builder.get_current_pk_len();

        builder.build(
            self.base.distribution().dist_column_indices().to_vec(),
            read_prefix_len_hint,
        )
    }
}

// assert!(self.base.append_only());
impl_distill_by_unit!(StreamDedup, core, "StreamAppendOnlyDedup");

impl PlanTreeNodeUnary for StreamDedup {
    fn input(&self) -> PlanRef {
        self.core.input.clone()
    }

    fn clone_with_input(&self, input: PlanRef) -> Self {
        let mut core = self.core.clone();
        core.input = input;
        Self::new(core)
    }
}

impl_plan_tree_node_for_unary! { StreamDedup }

impl StreamNode for StreamDedup {
    fn to_stream_prost_body(&self, state: &mut BuildFragmentGraphState) -> PbNodeBody {
        let table_catalog = self
            .infer_internal_table_catalog()
            .with_id(state.gen_table_id_wrapped());
        PbNodeBody::AppendOnlyDedup(Box::new(DedupNode {
            state_table: Some(table_catalog.to_internal_table_prost()),
            dedup_column_indices: self
                .core
                .dedup_cols
                .iter()
                .map(|idx| *idx as _)
                .collect_vec(),
        }))
    }
}

impl ExprRewritable for StreamDedup {}

impl ExprVisitable for StreamDedup {}

```

## High-Level Overview

This file (`stream_dedup.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 110
- Total characters: 3533
- Identifiers found: 64

### Extracted Identifiers

The following 64 identifiers were extracted from this file:

- `AppendOnlyDedup`
- `BuildFragmentGraphState`
- `DedupNode`
- `ExprRewritable`
- `ExprVisitable`
- `GenericPlanNode`
- `OrderType`
- `PartialEq`
- `PbNodeBody`
- `PlanBase`
- `PlanRef`
- `PlanTreeNodeUnary`
- `RisingWave`
- `Some`
- `StreamAppendOnlyDedup`
- `StreamDedup`
- `StreamNode`
- `TableCatalog`
- `TableCatalogBuilder`
- `add_column`
- `add_order_column`
- `append_only`
- `ascending`
- `build`
- `clone`
- `clone_with_input`
- `collect_vec`
- `columns_monotonicity`
- `dedup_cols`
- `dedup_column_indices`
- `default`
- `derive`
- `dist_column_indices`
- `distribution`
- `emit_on_window_close`
- `expr_visitable`
- `fields`
- `for_each`
- `gen_table_id_wrapped`
- `get_current_pk_len`
- `impl_distill_by_unit`
- `impl_plan_tree_node_for_unary`
- `infer_internal_table_catalog`
- `input`
- `iter`
- `map`
- `new`
- `new_stream_with_core`
- `plan_node`
- `read_prefix_len_hint`

_(... and 14 more)_

## Code Structure

### Functions/Methods (5 found)

- `new()`
- `infer_internal_table_catalog()`
- `input()`
- `clone_with_input()`
- `to_stream_prost_body()`

### Types/Classes (1 found)

- `StreamDedup`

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

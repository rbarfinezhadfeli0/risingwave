# Documentation: batch_log_seq_scan.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/batch_log_seq_scan.rs`
- **Type:** .rs
- **Size:** 6378 characters, 182 lines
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
use risingwave_common::util::scan_range::ScanRange;
use risingwave_pb::batch_plan::LogRowSeqScanNode;
use risingwave_pb::batch_plan::plan_node::NodeBody;
use risingwave_pb::common::{BatchQueryCommittedEpoch, BatchQueryEpoch};

use super::batch::prelude::*;
use super::utils::{Distill, childless_record, scan_ranges_as_strs};
use super::{ExprRewritable, PlanBase, PlanRef, ToDistributedBatch, TryToBatchPb, generic};
use crate::catalog::ColumnId;
use crate::error::Result;
use crate::optimizer::plan_node::ToLocalBatch;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::property::{Distribution, DistributionDisplay};
use crate::scheduler::SchedulerResult;

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct BatchLogSeqScan {
    pub base: PlanBase<Batch>,
    core: generic::LogScan,
    scan_range: Option<ScanRange>,
}

impl BatchLogSeqScan {
    fn new_inner(
        core: generic::LogScan,
        dist: Distribution,
        scan_range: Option<ScanRange>,
    ) -> Self {
        let order = core.get_out_column_index_order();
        let base = PlanBase::new_batch(core.ctx(), core.schema(), dist, order);

        Self {
            base,
            core,
            scan_range,
        }
    }

    pub fn new(core: generic::LogScan, scan_range: Option<ScanRange>) -> Self {
        // Use `Single` by default, will be updated later with `clone_with_dist`.
        Self::new_inner(core, Distribution::Single, scan_range)
    }

    fn clone_with_dist(&self) -> Self {
        Self::new_inner(
            self.core.clone(),
            match self.core.distribution_key() {
                None => Distribution::SomeShard,
                Some(distribution_key) => {
                    if distribution_key.is_empty() {
                        Distribution::Single
                    } else {
                        Distribution::UpstreamHashShard(
                            distribution_key,
                            self.core.table_desc.table_id,
                        )
                    }
                }
            },
            self.scan_range.clone(),
        )
    }

    /// Get a reference to the batch seq scan's logical.
    #[must_use]
    pub fn core(&self) -> &generic::LogScan {
        &self.core
    }
}

impl_plan_tree_node_for_leaf! { BatchLogSeqScan }

impl Distill for BatchLogSeqScan {
    fn distill<'a>(&self) -> XmlNode<'a> {
        let verbose = self.base.ctx().is_explain_verbose();
        let mut vec = Vec::with_capacity(3);
        vec.push(("table", Pretty::from(self.core.table_name.clone())));
        vec.push(("columns", self.core.columns_pretty(verbose)));

        if verbose {
            let dist = Pretty::display(&DistributionDisplay {
                distribution: self.distribution(),
                input_schema: self.base.schema(),
            });
            vec.push(("distribution", dist));
        }
        vec.push((
            "epoch_range",
            Pretty::from(format!("{:?}", self.core.epoch_range)),
        ));
        vec.push(("version_id", Pretty::from(self.core.version_id.to_string())));
        if let Some(scan_range) = &self.scan_range {
            let order_names = match verbose {
                true => self.core.order_names_with_table_prefix(),
                false => self.core.order_names(),
            };
            let range_strs = scan_ranges_as_strs(order_names, &vec![scan_range.clone()]);
            vec.push((
                "scan_range",
                Pretty::Array(range_strs.into_iter().map(Pretty::from).collect()),
            ));
        }

        childless_record("BatchLogSeqScan", vec)
    }
}

impl ToDistributedBatch for BatchLogSeqScan {
    fn to_distributed(&self) -> Result<PlanRef> {
        Ok(self.clone_with_dist().into())
    }
}

impl TryToBatchPb for BatchLogSeqScan {
    fn try_to_batch_prost_body(&self) -> SchedulerResult<NodeBody> {
        Ok(NodeBody::LogRowSeqScan(LogRowSeqScanNode {
            table_desc: Some(self.core.table_desc.try_to_protobuf()?),
            column_ids: self
                .core
                .output_column_ids()
                .iter()
                .map(ColumnId::get_id)
                .collect(),
            vnode_bitmap: None,
            old_epoch: Some(BatchQueryEpoch {
                epoch: Some(risingwave_pb::common::batch_query_epoch::Epoch::Committed(
                    BatchQueryCommittedEpoch {
                        epoch: self.core.epoch_range.0,
                        hummock_version_id: 0,
                    },
                )),
            }),
            new_epoch: Some(BatchQueryEpoch {
                epoch: Some(risingwave_pb::common::batch_query_epoch::Epoch::Committed(
                    BatchQueryCommittedEpoch {
                        epoch: self.core.epoch_range.1,
                        hummock_version_id: 0,
                    },
                )),
            }),
            // It's currently true.
            ordered: !self.order().is_any(),
            scan_range: self
                .scan_range
                .as_ref()
                .map(|scan_range| scan_range.to_protobuf()),
        }))
    }
}

impl ToLocalBatch for BatchLogSeqScan {
    fn to_local(&self) -> Result<PlanRef> {
        let dist = if let Some(distribution_key) = self.core.distribution_key()
            && !distribution_key.is_empty()
        {
            Distribution::UpstreamHashShard(distribution_key, self.core.table_desc.table_id)
        } else {
            Distribution::SomeShard
        };
        Ok(Self::new_inner(self.core.clone(), dist, self.scan_range.clone()).into())
    }
}

impl ExprRewritable for BatchLogSeqScan {}

impl ExprVisitable for BatchLogSeqScan {}

```

## High-Level Overview

This file (`batch_log_seq_scan.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 182
- Total characters: 6378
- Identifiers found: 88

### Extracted Identifiers

The following 88 identifiers were extracted from this file:

- `Array`
- `BatchLogSeqScan`
- `BatchQueryCommittedEpoch`
- `BatchQueryEpoch`
- `ColumnId`
- `Committed`
- `DistributionDisplay`
- `ExprRewritable`
- `ExprVisitable`
- `LogRowSeqScan`
- `LogRowSeqScanNode`
- `LogScan`
- `NodeBody`
- `PartialEq`
- `PlanBase`
- `PlanRef`
- `RisingWave`
- `ScanRange`
- `SchedulerResult`
- `Some`
- `SomeShard`
- `ToDistributedBatch`
- `ToLocalBatch`
- `TryToBatchPb`
- `UpstreamHashShard`
- `XmlNode`
- `as_ref`
- `batch_plan`
- `batch_query_epoch`
- `childless_record`
- `clone`
- `clone_with_dist`
- `collect`
- `column_ids`
- `columns_pretty`
- `core`
- `ctx`
- `derive`
- `display`
- `distill`
- `distribution`
- `distribution_key`
- `epoch_range`
- `expr_visitable`
- `from`
- `get_id`
- `get_out_column_index_order`
- `hummock_version_id`
- `impl_plan_tree_node_for_leaf`
- `input_schema`

_(... and 38 more)_

## Code Structure

### Functions/Methods (8 found)

- `new_inner()`
- `new()`
- `clone_with_dist()`
- `core()`
- `distill()`
- `to_distributed()`
- `try_to_batch_prost_body()`
- `to_local()`

### Types/Classes (1 found)

- `BatchLogSeqScan`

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

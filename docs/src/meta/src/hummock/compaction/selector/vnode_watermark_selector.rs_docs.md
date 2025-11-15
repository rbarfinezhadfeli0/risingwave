# Documentation: vnode_watermark_selector.rs

## File Metadata
- **Path:** `src/meta/src/hummock/compaction/selector/vnode_watermark_selector.rs`
- **Type:** .rs
- **Size:** 3536 characters, 100 lines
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

use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::sync::Arc;

use risingwave_common::catalog::TableId;
use risingwave_hummock_sdk::HummockCompactionTaskId;
use risingwave_hummock_sdk::compaction_group::hummock_version_ext::{
    safe_epoch_read_table_watermarks_impl, safe_epoch_table_watermarks_impl,
};
use risingwave_hummock_sdk::table_watermark::{
    ReadTableWatermark, TableWatermarks, WatermarkSerdeType,
};
use risingwave_pb::hummock::compact_task::TaskType;

use crate::hummock::compaction::picker::VnodeWatermarkCompactionPicker;
use crate::hummock::compaction::selector::{CompactionSelectorContext, DynamicLevelSelectorCore};
use crate::hummock::compaction::{CompactionSelector, CompactionTask, create_compaction_task};
#[derive(Default)]
pub struct VnodeWatermarkCompactionSelector {}

impl CompactionSelector for VnodeWatermarkCompactionSelector {
    fn pick_compaction(
        &mut self,
        task_id: HummockCompactionTaskId,
        context: CompactionSelectorContext<'_>,
    ) -> Option<CompactionTask> {
        let CompactionSelectorContext {
            group,
            levels,
            level_handlers,
            developer_config,
            table_watermarks,
            state_table_info: _,
            member_table_ids,
            ..
        } = context;
        let dynamic_level_core =
            DynamicLevelSelectorCore::new(group.compaction_config.clone(), developer_config);
        let ctx = dynamic_level_core.calculate_level_base_size(levels);
        let mut picker = VnodeWatermarkCompactionPicker::new();
        let pk_table_watermarks =
            safe_epoch_read_table_watermarks(table_watermarks, member_table_ids);
        let compaction_input =
            picker.pick_compaction(levels, level_handlers, &pk_table_watermarks)?;
        compaction_input.add_pending_task(task_id, level_handlers);
        Some(create_compaction_task(
            dynamic_level_core.get_config(),
            compaction_input,
            ctx.base_level,
            self.task_type(),
        ))
    }

    fn name(&self) -> &'static str {
        "VnodeWatermarkCompaction"
    }

    fn task_type(&self) -> TaskType {
        TaskType::VnodeWatermark
    }
}

fn safe_epoch_read_table_watermarks(
    table_watermarks: &HashMap<TableId, Arc<TableWatermarks>>,
    member_table_ids: &BTreeSet<TableId>,
) -> BTreeMap<TableId, ReadTableWatermark> {
    safe_epoch_read_table_watermarks_impl(
        safe_epoch_table_watermarks_impl(
            table_watermarks,
            &member_table_ids
                .iter()
                .map(TableId::table_id)
                .collect::<Vec<_>>(),
        )
        .into_iter()
        .filter(|(_table_id, table_watermarks)| {
            {
                matches!(
                    table_watermarks.watermark_type,
                    WatermarkSerdeType::PkPrefix
                )
            }
        })
        .collect(),
    )
}

```

## High-Level Overview

This file (`vnode_watermark_selector.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 100
- Total characters: 3536
- Identifiers found: 56

### Extracted Identifiers

The following 56 identifiers were extracted from this file:

- `CompactionSelector`
- `CompactionSelectorContext`
- `CompactionTask`
- `DynamicLevelSelectorCore`
- `HashMap`
- `HummockCompactionTaskId`
- `PkPrefix`
- `ReadTableWatermark`
- `RisingWave`
- `Some`
- `TableId`
- `TableWatermarks`
- `TaskType`
- `VnodeWatermark`
- `VnodeWatermarkCompaction`
- `VnodeWatermarkCompactionPicker`
- `VnodeWatermarkCompactionSelector`
- `WatermarkSerdeType`
- `add_pending_task`
- `base_level`
- `calculate_level_base_size`
- `clone`
- `collect`
- `compact_task`
- `compaction_config`
- `compaction_group`
- `compaction_input`
- `create_compaction_task`
- `derive`
- `developer_config`
- `dynamic_level_core`
- `filter`
- `get_config`
- `hummock_version_ext`
- `into_iter`
- `iter`
- `level_handlers`
- `map`
- `member_table_ids`
- `name`
- `new`
- `pick_compaction`
- `pk_table_watermarks`
- `risingwave_common`
- `risingwave_hummock_sdk`
- `risingwave_pb`
- `safe_epoch_read_table_watermarks`
- `safe_epoch_read_table_watermarks_impl`
- `safe_epoch_table_watermarks_impl`
- `state_table_info`

_(... and 6 more)_

## Code Structure

### Functions/Methods (4 found)

- `pick_compaction()`
- `name()`
- `task_type()`
- `safe_epoch_read_table_watermarks()`

### Types/Classes (1 found)

- `VnodeWatermarkCompactionSelector`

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

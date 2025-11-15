# Documentation: observer_manager.rs

## File Metadata
- **Path:** `src/storage/compactor/src/compactor_observer/observer_manager.rs`
- **Type:** .rs
- **Size:** 4165 characters, 114 lines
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

use risingwave_common::license::LicenseManager;
use risingwave_common::system_param::local_manager::LocalSystemParamsManagerRef;
use risingwave_common_service::ObserverState;
use risingwave_pb::catalog::Table;
use risingwave_pb::meta::SubscribeResponse;
use risingwave_pb::meta::object::PbObjectInfo;
use risingwave_pb::meta::subscribe_response::{Info, Operation};
use risingwave_storage::compaction_catalog_manager::CompactionCatalogManagerRef;

pub struct CompactorObserverNode {
    compaction_catalog_manager: CompactionCatalogManagerRef,
    system_params_manager: LocalSystemParamsManagerRef,
    version: u64,
}

impl ObserverState for CompactorObserverNode {
    fn subscribe_type() -> risingwave_pb::meta::SubscribeType {
        risingwave_pb::meta::SubscribeType::Compactor
    }

    fn handle_notification(&mut self, resp: SubscribeResponse) {
        let Some(info) = resp.info.as_ref() else {
            return;
        };

        match info.to_owned() {
            Info::ObjectGroup(object_group) => {
                for object in object_group.objects {
                    match object.object_info.unwrap() {
                        PbObjectInfo::Table(table_catalog) => {
                            self.handle_catalog_notification(resp.operation(), table_catalog);
                        }
                        _ => panic!("error type notification"),
                    };
                }
                assert!(
                    resp.version > self.version,
                    "resp version={:?}, current version={:?}",
                    resp.version,
                    self.version
                );
                self.version = resp.version;
            }
            Info::HummockVersionDeltas(_) => {}
            Info::SystemParams(p) => {
                self.system_params_manager.try_set_params(p);
            }
            Info::ComputeNodeTotalCpuCount(count) => {
                LicenseManager::get().update_cpu_core_count(count as _);
            }
            _ => {
                panic!("error type notification");
            }
        }
    }

    fn handle_initialization_notification(&mut self, resp: SubscribeResponse) {
        let Some(Info::Snapshot(snapshot)) = resp.info else {
            unreachable!();
        };
        self.handle_catalog_snapshot(snapshot.tables);
        let snapshot_version = snapshot.version.unwrap();
        self.version = snapshot_version.catalog_version;
        LicenseManager::get().update_cpu_core_count(snapshot.compute_node_total_cpu_count as _);
    }
}

impl CompactorObserverNode {
    pub fn new(
        compaction_catalog_manager: CompactionCatalogManagerRef,
        system_params_manager: LocalSystemParamsManagerRef,
    ) -> Self {
        Self {
            compaction_catalog_manager,
            system_params_manager,
            version: 0,
        }
    }

    fn handle_catalog_snapshot(&mut self, tables: Vec<Table>) {
        self.compaction_catalog_manager
            .sync(tables.into_iter().map(|t| (t.id, t)).collect());
    }

    fn handle_catalog_notification(&mut self, operation: Operation, table_catalog: Table) {
        match operation {
            Operation::Add | Operation::Update => {
                self.compaction_catalog_manager
                    .update(table_catalog.id, table_catalog);
            }

            Operation::Delete => {
                self.compaction_catalog_manager.remove(table_catalog.id);
            }

            _ => panic!("receive an unsupported notify {:?}", operation),
        }
    }
}

```

## High-Level Overview

This file (`observer_manager.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 114
- Total characters: 4165
- Identifiers found: 51

### Extracted Identifiers

The following 51 identifiers were extracted from this file:

- `CompactionCatalogManagerRef`
- `CompactorObserverNode`
- `ComputeNodeTotalCpuCount`
- `HummockVersionDeltas`
- `LicenseManager`
- `LocalSystemParamsManagerRef`
- `ObjectGroup`
- `ObserverState`
- `PbObjectInfo`
- `RisingWave`
- `Snapshot`
- `Some`
- `SubscribeResponse`
- `SubscribeType`
- `SystemParams`
- `Table`
- `as_ref`
- `catalog_version`
- `collect`
- `compaction_catalog_manager`
- `compute_node_total_cpu_count`
- `get`
- `handle_catalog_notification`
- `handle_catalog_snapshot`
- `handle_initialization_notification`
- `handle_notification`
- `into_iter`
- `local_manager`
- `map`
- `new`
- `notification`
- `object_group`
- `object_info`
- `operation`
- `remove`
- `risingwave_common`
- `risingwave_common_service`
- `risingwave_pb`
- `risingwave_storage`
- `snapshot_version`
- `subscribe_response`
- `subscribe_type`
- `sync`
- `system_param`
- `system_params_manager`
- `table_catalog`
- `to_owned`
- `try_set_params`
- `unwrap`
- `update`

_(... and 1 more)_

## Code Structure

### Functions/Methods (6 found)

- `subscribe_type()`
- `handle_notification()`
- `handle_initialization_notification()`
- `new()`
- `handle_catalog_snapshot()`
- `handle_catalog_notification()`

### Types/Classes (1 found)

- `CompactorObserverNode`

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

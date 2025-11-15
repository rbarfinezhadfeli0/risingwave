# Documentation: observer_manager.rs

## File Metadata
- **Path:** `src/compute/src/observer/observer_manager.rs`
- **Type:** .rs
- **Size:** 3507 characters, 88 lines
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
use risingwave_common::secret::LocalSecretManager;
use risingwave_common::system_param::local_manager::LocalSystemParamsManagerRef;
use risingwave_common_service::ObserverState;
use risingwave_pb::meta::SubscribeResponse;
use risingwave_pb::meta::subscribe_response::{Info, Operation};
use risingwave_rpc_client::ComputeClientPoolRef;

pub struct ComputeObserverNode {
    system_params_manager: LocalSystemParamsManagerRef,
    batch_client_pool: ComputeClientPoolRef,
}

impl ObserverState for ComputeObserverNode {
    fn subscribe_type() -> risingwave_pb::meta::SubscribeType {
        risingwave_pb::meta::SubscribeType::Compute
    }

    fn handle_notification(&mut self, resp: SubscribeResponse) {
        if let Some(info) = resp.info.as_ref() {
            match info.to_owned() {
                Info::SystemParams(p) => self.system_params_manager.try_set_params(p),
                Info::Secret(s) => match resp.operation() {
                    Operation::Add => {
                        LocalSecretManager::global().add_secret(s.id, s.value);
                    }
                    Operation::Delete => {
                        LocalSecretManager::global().remove_secret(s.id);
                    }
                    Operation::Update => {
                        LocalSecretManager::global().update_secret(s.id, s.value);
                    }
                    _ => {
                        panic!("error type notification");
                    }
                },
                Info::ComputeNodeTotalCpuCount(count) => {
                    LicenseManager::get().update_cpu_core_count(count as _);
                }
                Info::Recovery(_) => {
                    // Reset batch client pool on recovery is always unnecessary
                    // when serving and streaming have been separated.
                    // It can still be used as a method to manually trigger a reset of the batch client pool.
                    // TODO: invalidate a single batch client on any connection issue.
                    self.batch_client_pool.invalidate_all();
                }
                _ => {
                    panic!("error type notification");
                }
            }
        };
    }

    fn handle_initialization_notification(&mut self, resp: SubscribeResponse) {
        let Some(Info::Snapshot(snapshot)) = resp.info else {
            unreachable!();
        };
        LocalSecretManager::global().init_secrets(snapshot.secrets);
        LicenseManager::get().update_cpu_core_count(snapshot.compute_node_total_cpu_count as _);
    }
}

impl ComputeObserverNode {
    pub fn new(
        system_params_manager: LocalSystemParamsManagerRef,
        batch_client_pool: ComputeClientPoolRef,
    ) -> Self {
        Self {
            system_params_manager,
            batch_client_pool,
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
- Total lines: 88
- Total characters: 3507
- Identifiers found: 42

### Extracted Identifiers

The following 42 identifiers were extracted from this file:

- `ComputeClientPoolRef`
- `ComputeNodeTotalCpuCount`
- `ComputeObserverNode`
- `LicenseManager`
- `LocalSecretManager`
- `LocalSystemParamsManagerRef`
- `ObserverState`
- `Recovery`
- `RisingWave`
- `Secret`
- `Snapshot`
- `Some`
- `SubscribeResponse`
- `SubscribeType`
- `SystemParams`
- `add_secret`
- `as_ref`
- `batch_client_pool`
- `compute_node_total_cpu_count`
- `get`
- `global`
- `handle_initialization_notification`
- `handle_notification`
- `init_secrets`
- `invalidate_all`
- `local_manager`
- `new`
- `notification`
- `operation`
- `remove_secret`
- `risingwave_common`
- `risingwave_common_service`
- `risingwave_pb`
- `risingwave_rpc_client`
- `subscribe_response`
- `subscribe_type`
- `system_param`
- `system_params_manager`
- `to_owned`
- `try_set_params`
- `update_cpu_core_count`
- `update_secret`

## Code Structure

### Functions/Methods (4 found)

- `subscribe_type()`
- `handle_notification()`
- `handle_initialization_notification()`
- `new()`

### Types/Classes (1 found)

- `ComputeObserverNode`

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

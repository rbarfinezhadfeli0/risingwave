# Documentation: fast_insert.rs

## File Metadata
- **Path:** `src/frontend/src/scheduler/fast_insert.rs`
- **Type:** .rs
- **Size:** 2842 characters, 82 lines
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

use anyhow::anyhow;
use itertools::Itertools;
use risingwave_batch::error::BatchError;
use risingwave_batch::worker_manager::worker_node_manager::WorkerNodeSelector;
use risingwave_common::hash::WorkerSlotMapping;
use risingwave_pb::common::WorkerNode;
use risingwave_rpc_client::ComputeClient;

use crate::catalog::TableId;
use crate::scheduler::{SchedulerError, SchedulerResult};
use crate::session::FrontendEnv;

pub async fn choose_fast_insert_client(
    table_id: &TableId,
    frontend_env: &FrontendEnv,
    request_id: u32,
) -> SchedulerResult<ComputeClient> {
    let worker = choose_worker(table_id, frontend_env, request_id)?;
    let client = frontend_env.client_pool().get(&worker).await?;
    Ok(client)
}

fn get_table_dml_vnode_mapping(
    table_id: &TableId,
    frontend_env: &FrontendEnv,
    worker_node_manager: &WorkerNodeSelector,
) -> SchedulerResult<WorkerSlotMapping> {
    let guard = frontend_env.catalog_reader().read_guard();

    let table = guard
        .get_any_table_by_id(table_id)
        .map_err(|e| SchedulerError::Internal(anyhow!(e)))?;

    let fragment_id = match table.dml_fragment_id.as_ref() {
        Some(dml_fragment_id) => dml_fragment_id,
        // Backward compatibility for those table without `dml_fragment_id`.
        None => &table.fragment_id,
    };

    worker_node_manager
        .manager
        .get_streaming_fragment_mapping(fragment_id)
        .map_err(|e| e.into())
}

fn choose_worker(
    table_id: &TableId,
    frontend_env: &FrontendEnv,
    request_id: u32,
) -> SchedulerResult<WorkerNode> {
    let worker_node_manager =
        WorkerNodeSelector::new(frontend_env.worker_node_manager_ref(), false);

    // dml should use streaming vnode mapping
    let vnode_mapping = get_table_dml_vnode_mapping(table_id, frontend_env, &worker_node_manager)?;
    let worker_node = {
        let worker_ids = vnode_mapping.iter_unique().collect_vec();
        let candidates = worker_node_manager
            .manager
            .get_workers_by_worker_slot_ids(&worker_ids)?;
        if candidates.is_empty() {
            return Err(BatchError::EmptyWorkerNodes.into());
        }
        candidates[request_id as usize % candidates.len()].clone()
    };
    Ok(worker_node)
}

```

## High-Level Overview

This file (`fast_insert.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 82
- Total characters: 2842
- Identifiers found: 48

### Extracted Identifiers

The following 48 identifiers were extracted from this file:

- `BatchError`
- `ComputeClient`
- `EmptyWorkerNodes`
- `Err`
- `FrontendEnv`
- `Internal`
- `RisingWave`
- `SchedulerError`
- `SchedulerResult`
- `Some`
- `TableId`
- `WorkerNode`
- `WorkerNodeSelector`
- `WorkerSlotMapping`
- `as_ref`
- `catalog_reader`
- `choose_fast_insert_client`
- `choose_worker`
- `client_pool`
- `clone`
- `collect_vec`
- `dml_fragment_id`
- `fragment_id`
- `frontend_env`
- `get`
- `get_any_table_by_id`
- `get_streaming_fragment_mapping`
- `get_table_dml_vnode_mapping`
- `get_workers_by_worker_slot_ids`
- `into`
- `is_empty`
- `iter_unique`
- `len`
- `map_err`
- `new`
- `read_guard`
- `request_id`
- `risingwave_batch`
- `risingwave_common`
- `risingwave_pb`
- `risingwave_rpc_client`
- `table_id`
- `vnode_mapping`
- `worker_ids`
- `worker_manager`
- `worker_node`
- `worker_node_manager`
- `worker_node_manager_ref`

## Code Structure

### Functions/Methods (3 found)

- `choose_fast_insert_client()`
- `get_table_dml_vnode_mapping()`
- `choose_worker()`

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

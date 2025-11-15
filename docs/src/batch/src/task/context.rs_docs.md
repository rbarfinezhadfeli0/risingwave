# Documentation: context.rs

## File Metadata
- **Path:** `src/batch/src/task/context.rs`
- **Type:** .rs
- **Size:** 5057 characters, 157 lines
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
use std::sync::Arc;

use prometheus::core::Atomic;
use risingwave_common::catalog::SysCatalogReaderRef;
use risingwave_common::config::BatchConfig;
use risingwave_common::memory::MemoryContext;
use risingwave_common::metrics::TrAdderAtomic;
use risingwave_common::util::addr::{HostAddr, is_local_address};
use risingwave_connector::source::monitor::SourceMetrics;
use risingwave_dml::dml_manager::DmlManagerRef;
use risingwave_rpc_client::ComputeClientPoolRef;
use risingwave_storage::StateStoreImpl;

use crate::error::Result;
use crate::monitor::{BatchMetrics, BatchMetricsInner, BatchSpillMetrics};
use crate::task::{BatchEnvironment, TaskOutput, TaskOutputId};
use crate::worker_manager::worker_node_manager::WorkerNodeManagerRef;

/// Context for batch task execution.
///
/// This context is specific to one task execution, and should *not* be shared by different tasks.
pub trait BatchTaskContext: Send + Sync + 'static {
    /// Get task output identified by `task_output_id`.
    ///
    /// Returns error if the task of `task_output_id` doesn't run in same worker as current task.
    fn get_task_output(&self, task_output_id: TaskOutputId) -> Result<TaskOutput>;

    /// Get system catalog reader, used to read system table.
    fn catalog_reader(&self) -> SysCatalogReaderRef;

    /// Whether `peer_addr` is in same as current task.
    fn is_local_addr(&self, peer_addr: &HostAddr) -> bool;

    fn dml_manager(&self) -> DmlManagerRef;

    fn state_store(&self) -> StateStoreImpl;

    /// Get batch metrics.
    /// None indicates that not collect task metrics.
    fn batch_metrics(&self) -> Option<BatchMetrics>;

    fn spill_metrics(&self) -> Arc<BatchSpillMetrics>;

    /// Get compute client pool. This is used in grpc exchange to avoid creating new compute client
    /// for each grpc call.
    fn client_pool(&self) -> ComputeClientPoolRef;

    /// Get config for batch environment
    fn get_config(&self) -> &BatchConfig;

    fn source_metrics(&self) -> Arc<SourceMetrics>;

    fn create_executor_mem_context(&self, executor_id: &str) -> MemoryContext;

    fn worker_node_manager(&self) -> Option<WorkerNodeManagerRef>;
}

/// Batch task context on compute node.
#[derive(Clone)]
pub struct ComputeNodeContext {
    env: BatchEnvironment,

    batch_metrics: BatchMetrics,

    mem_context: MemoryContext,
}

impl BatchTaskContext for ComputeNodeContext {
    fn get_task_output(&self, task_output_id: TaskOutputId) -> Result<TaskOutput> {
        self.env
            .task_manager()
            .take_output(&task_output_id.to_prost())
    }

    fn catalog_reader(&self) -> SysCatalogReaderRef {
        unimplemented!("not supported in distributed mode")
    }

    fn is_local_addr(&self, peer_addr: &HostAddr) -> bool {
        is_local_address(self.env.server_address(), peer_addr)
    }

    fn dml_manager(&self) -> DmlManagerRef {
        self.env.dml_manager_ref()
    }

    fn state_store(&self) -> StateStoreImpl {
        self.env.state_store()
    }

    fn batch_metrics(&self) -> Option<BatchMetrics> {
        Some(self.batch_metrics.clone())
    }

    fn spill_metrics(&self) -> Arc<BatchSpillMetrics> {
        self.env.spill_metrics()
    }

    fn client_pool(&self) -> ComputeClientPoolRef {
        self.env.client_pool()
    }

    fn get_config(&self) -> &BatchConfig {
        self.env.config()
    }

    fn source_metrics(&self) -> Arc<SourceMetrics> {
        self.env.source_metrics()
    }

    fn create_executor_mem_context(&self, _executor_id: &str) -> MemoryContext {
        let counter = TrAdderAtomic::new(0);
        MemoryContext::new(Some(self.mem_context.clone()), counter)
    }

    fn worker_node_manager(&self) -> Option<WorkerNodeManagerRef> {
        None
    }
}

impl ComputeNodeContext {
    pub fn for_test() -> Arc<dyn BatchTaskContext> {
        Arc::new(Self {
            env: BatchEnvironment::for_test(),
            batch_metrics: BatchMetricsInner::for_test(),
            mem_context: MemoryContext::none(),
        })
    }

    pub fn create(env: BatchEnvironment) -> Arc<dyn BatchTaskContext> {
        let mem_context = env.task_manager().memory_context_ref();
        let batch_metrics = Arc::new(BatchMetricsInner::new(
            env.task_manager().metrics(),
            env.executor_metrics(),
            env.iceberg_scan_metrics(),
        ));
        Arc::new(Self {
            env,
            batch_metrics,
            mem_context,
        })
    }
}

```

## High-Level Overview

This file (`context.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 157
- Total characters: 5057
- Identifiers found: 59

### Extracted Identifiers

The following 59 identifiers were extracted from this file:

- `BatchConfig`
- `BatchEnvironment`
- `BatchMetrics`
- `BatchMetricsInner`
- `BatchSpillMetrics`
- `BatchTaskContext`
- `ComputeClientPoolRef`
- `ComputeNodeContext`
- `DmlManagerRef`
- `HostAddr`
- `MemoryContext`
- `RisingWave`
- `Some`
- `SourceMetrics`
- `StateStoreImpl`
- `SysCatalogReaderRef`
- `TaskOutput`
- `TaskOutputId`
- `TrAdderAtomic`
- `WorkerNodeManagerRef`
- `batch_metrics`
- `catalog_reader`
- `client_pool`
- `clone`
- `config`
- `create`
- `create_executor_mem_context`
- `derive`
- `dml_manager`
- `dml_manager_ref`
- `executor_id`
- `executor_metrics`
- `for_test`
- `get_config`
- `get_task_output`
- `iceberg_scan_metrics`
- `is_local_addr`
- `is_local_address`
- `mem_context`
- `memory_context_ref`
- `metrics`
- `new`
- `none`
- `peer_addr`
- `risingwave_common`
- `risingwave_connector`
- `risingwave_dml`
- `risingwave_rpc_client`
- `risingwave_storage`
- `server_address`

_(... and 9 more)_

## Code Structure

### Functions/Methods (26 found)

- `get_task_output()`
- `catalog_reader()`
- `is_local_addr()`
- `dml_manager()`
- `state_store()`
- `batch_metrics()`
- `spill_metrics()`
- `client_pool()`
- `get_config()`
- `source_metrics()`
- `create_executor_mem_context()`
- `worker_node_manager()`
- `get_task_output()`
- `catalog_reader()`
- `is_local_addr()`
- `dml_manager()`
- `state_store()`
- `batch_metrics()`
- `spill_metrics()`
- `client_pool()`
- `get_config()`
- `source_metrics()`
- `create_executor_mem_context()`
- `worker_node_manager()`
- `for_test()`
- `create()`

### Types/Classes (2 found)

- `BatchTaskContext`
- `ComputeNodeContext`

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

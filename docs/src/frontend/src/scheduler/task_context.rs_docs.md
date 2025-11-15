# Documentation: task_context.rs

## File Metadata
- **Path:** `src/frontend/src/scheduler/task_context.rs`
- **Type:** .rs
- **Size:** 3673 characters, 108 lines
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
use risingwave_batch::error::Result;
use risingwave_batch::monitor::BatchMetrics;
use risingwave_batch::task::{BatchTaskContext, TaskOutput, TaskOutputId};
use risingwave_batch::worker_manager::worker_node_manager::WorkerNodeManagerRef;
use risingwave_common::catalog::SysCatalogReaderRef;
use risingwave_common::config::BatchConfig;
use risingwave_common::memory::MemoryContext;
use risingwave_common::metrics::TrAdderAtomic;
use risingwave_common::util::addr::{HostAddr, is_local_address};
use risingwave_connector::source::monitor::SourceMetrics;
use risingwave_rpc_client::ComputeClientPoolRef;

use crate::catalog::system_catalog::SysCatalogReaderImpl;
use crate::session::SessionImpl;

/// Batch task execution context in frontend.
#[derive(Clone)]
pub struct FrontendBatchTaskContext {
    session: Arc<SessionImpl>,

    mem_context: MemoryContext,
}

impl FrontendBatchTaskContext {
    pub fn create(session: Arc<SessionImpl>) -> Arc<dyn BatchTaskContext> {
        let mem_context =
            MemoryContext::new(Some(session.env().mem_context()), TrAdderAtomic::new(0));
        Arc::new(Self {
            session,
            mem_context,
        })
    }
}

impl BatchTaskContext for FrontendBatchTaskContext {
    fn get_task_output(&self, _task_output_id: TaskOutputId) -> Result<TaskOutput> {
        unimplemented!("not supported in local mode")
    }

    fn catalog_reader(&self) -> SysCatalogReaderRef {
        Arc::new(SysCatalogReaderImpl::new(
            self.session.env().catalog_reader().clone(),
            self.session.env().user_info_reader().clone(),
            self.session.env().meta_client_ref(),
            self.session.auth_context(),
            self.session.shared_config(),
            self.session.env().system_params_manager().get_params(),
        ))
    }

    fn is_local_addr(&self, peer_addr: &HostAddr) -> bool {
        is_local_address(self.session.env().server_address(), peer_addr)
    }

    fn state_store(&self) -> risingwave_storage::store_impl::StateStoreImpl {
        unimplemented!("not supported in local mode")
    }

    fn batch_metrics(&self) -> Option<BatchMetrics> {
        None
    }

    fn client_pool(&self) -> ComputeClientPoolRef {
        self.session.env().client_pool()
    }

    fn get_config(&self) -> &BatchConfig {
        self.session.env().batch_config()
    }

    fn dml_manager(&self) -> risingwave_dml::dml_manager::DmlManagerRef {
        unimplemented!("not supported in local mode")
    }

    fn source_metrics(&self) -> Arc<SourceMetrics> {
        self.session.env().source_metrics()
    }

    fn spill_metrics(&self) -> Arc<risingwave_batch::monitor::BatchSpillMetrics> {
        self.session.env().spill_metrics()
    }

    fn create_executor_mem_context(&self, _executor_id: &str) -> MemoryContext {
        MemoryContext::new(Some(self.mem_context.clone()), TrAdderAtomic::new(0))
    }

    fn worker_node_manager(&self) -> Option<WorkerNodeManagerRef> {
        Some(self.session.env().worker_node_manager_ref())
    }
}

```

## High-Level Overview

This file (`task_context.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 108
- Total characters: 3673
- Identifiers found: 58

### Extracted Identifiers

The following 58 identifiers were extracted from this file:

- `BatchConfig`
- `BatchMetrics`
- `BatchSpillMetrics`
- `BatchTaskContext`
- `ComputeClientPoolRef`
- `DmlManagerRef`
- `FrontendBatchTaskContext`
- `HostAddr`
- `MemoryContext`
- `RisingWave`
- `SessionImpl`
- `Some`
- `SourceMetrics`
- `StateStoreImpl`
- `SysCatalogReaderImpl`
- `SysCatalogReaderRef`
- `TaskOutput`
- `TaskOutputId`
- `TrAdderAtomic`
- `WorkerNodeManagerRef`
- `auth_context`
- `batch_config`
- `batch_metrics`
- `catalog_reader`
- `client_pool`
- `clone`
- `create`
- `create_executor_mem_context`
- `derive`
- `dml_manager`
- `env`
- `get_config`
- `get_params`
- `get_task_output`
- `is_local_addr`
- `is_local_address`
- `mem_context`
- `meta_client_ref`
- `new`
- `peer_addr`
- `risingwave_batch`
- `risingwave_common`
- `risingwave_connector`
- `risingwave_dml`
- `risingwave_rpc_client`
- `risingwave_storage`
- `server_address`
- `shared_config`
- `source_metrics`
- `spill_metrics`

_(... and 8 more)_

## Code Structure

### Functions/Methods (13 found)

- `create()`
- `get_task_output()`
- `catalog_reader()`
- `is_local_addr()`
- `state_store()`
- `batch_metrics()`
- `client_pool()`
- `get_config()`
- `dml_manager()`
- `source_metrics()`
- `spill_metrics()`
- `create_executor_mem_context()`
- `worker_node_manager()`

### Types/Classes (1 found)

- `FrontendBatchTaskContext`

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

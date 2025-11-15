# Documentation: await_tree.rs

## File Metadata
- **Path:** `src/ctl/src/cmd_impl/await_tree.rs`
- **Type:** .rs
- **Size:** 3804 characters, 104 lines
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

use risingwave_common::util::StackTraceResponseExt;
use risingwave_common::util::addr::HostAddr;
use risingwave_pb::common::WorkerType;
use risingwave_pb::monitor_service::stack_trace_request::ActorTracesFormat;
use risingwave_pb::monitor_service::{StackTraceRequest, StackTraceResponse};
use risingwave_rpc_client::{CompactorClient, ComputeClientPool};
use rw_diagnose_tools::await_tree::AnalyzeSummary;

use crate::CtlContext;

pub async fn dump(context: &CtlContext, actor_traces_format: Option<String>) -> anyhow::Result<()> {
    let mut all = StackTraceResponse::default();

    let meta_client = context.meta_client().await?;

    let compute_nodes = meta_client
        .list_worker_nodes(Some(WorkerType::ComputeNode))
        .await?;
    let clients = ComputeClientPool::adhoc();

    let req = StackTraceRequest {
        actor_traces_format: match actor_traces_format.as_deref() {
            Some("text") => ActorTracesFormat::Text as i32,
            Some("json") | None => ActorTracesFormat::Json as i32,
            _ => return Err(anyhow::anyhow!("Invalid actor traces format")),
        },
    };

    // FIXME: the compute node may not be accessible directly from risectl, we may let the meta
    // service collect the reports from all compute nodes in the future.
    for cn in compute_nodes {
        let client = clients.get(&cn).await?;
        let response = client.stack_trace(req).await?;
        all.merge_other(response);
    }

    let compactor_nodes = meta_client
        .list_worker_nodes(Some(WorkerType::Compactor))
        .await?;

    for compactor in compactor_nodes {
        let addr: HostAddr = compactor.get_host().unwrap().into();
        let client = CompactorClient::new(addr).await?;
        let response = client.stack_trace(req).await?;
        all.merge_other(response);
    }

    if all.actor_traces.is_empty()
        && all.rpc_traces.is_empty()
        && all.compaction_task_traces.is_empty()
        && all.inflight_barrier_traces.is_empty()
    {
        eprintln!("No traces found. No actors are running, or `--async-stack-trace` not set?");
    }
    println!("{}", all.output());

    Ok(())
}

pub async fn bottleneck_detect(context: &CtlContext, path: Option<String>) -> anyhow::Result<()> {
    let summary = if let Some(path) = path {
        rw_diagnose_tools::await_tree::bottleneck_detect_from_file(&path)?
    } else {
        bottleneck_detect_real_time(context).await?
    };
    println!("{}", summary);
    Ok(())
}

async fn bottleneck_detect_real_time(context: &CtlContext) -> anyhow::Result<AnalyzeSummary> {
    let meta_client = context.meta_client().await?;

    let compute_nodes = meta_client
        .list_worker_nodes(Some(WorkerType::ComputeNode))
        .await?;
    let clients = ComputeClientPool::adhoc();

    // request for json actor traces
    let req = StackTraceRequest::default();

    let mut summary = AnalyzeSummary::new();
    for cn in compute_nodes {
        let client = clients.get(&cn).await?;
        let response = client.stack_trace(req).await?;
        let partial_summary = AnalyzeSummary::from_traces(&response.actor_traces)?;
        summary.merge_other(&partial_summary);
    }
    Ok(summary)
}

```

## High-Level Overview

This file (`await_tree.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 104
- Total characters: 3804
- Identifiers found: 48

### Extracted Identifiers

The following 48 identifiers were extracted from this file:

- `ActorTracesFormat`
- `AnalyzeSummary`
- `CompactorClient`
- `ComputeClientPool`
- `ComputeNode`
- `CtlContext`
- `Err`
- `HostAddr`
- `RisingWave`
- `Some`
- `StackTraceRequest`
- `StackTraceResponse`
- `StackTraceResponseExt`
- `WorkerType`
- `actor_traces`
- `actor_traces_format`
- `adhoc`
- `as_deref`
- `await_tree`
- `bottleneck_detect`
- `bottleneck_detect_from_file`
- `bottleneck_detect_real_time`
- `compaction_task_traces`
- `compactor_nodes`
- `compute_nodes`
- `default`
- `dump`
- `from_traces`
- `get`
- `get_host`
- `inflight_barrier_traces`
- `into`
- `is_empty`
- `list_worker_nodes`
- `merge_other`
- `meta_client`
- `monitor_service`
- `new`
- `output`
- `partial_summary`
- `risingwave_common`
- `risingwave_pb`
- `risingwave_rpc_client`
- `rpc_traces`
- `rw_diagnose_tools`
- `stack_trace`
- `stack_trace_request`
- `unwrap`

## Code Structure

### Functions/Methods (3 found)

- `dump()`
- `bottleneck_detect()`
- `bottleneck_detect_real_time()`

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

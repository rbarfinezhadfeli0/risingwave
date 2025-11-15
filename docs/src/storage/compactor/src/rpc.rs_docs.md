# Documentation: rpc.rs

## File Metadata
- **Path:** `src/storage/compactor/src/rpc.rs`
- **Type:** .rs
- **Size:** 5558 characters, 164 lines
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

use risingwave_pb::compactor::compactor_service_server::CompactorService;
use risingwave_pb::compactor::{
    DispatchCompactionTaskRequest, DispatchCompactionTaskResponse, EchoRequest, EchoResponse,
};
use risingwave_pb::monitor_service::monitor_service_server::MonitorService;
use risingwave_pb::monitor_service::{
    AnalyzeHeapRequest, AnalyzeHeapResponse, GetProfileStatsRequest, GetProfileStatsResponse,
    GetStreamingStatsRequest, GetStreamingStatsResponse, HeapProfilingRequest,
    HeapProfilingResponse, ListHeapProfilingRequest, ListHeapProfilingResponse, ProfilingRequest,
    ProfilingResponse, StackTraceRequest, StackTraceResponse, TieredCacheTracingRequest,
    TieredCacheTracingResponse,
};
use risingwave_storage::hummock::compactor::CompactionAwaitTreeRegRef;
use risingwave_storage::hummock::compactor::await_tree_key::Compaction;
use tokio::sync::mpsc;
use tonic::{Request, Response, Status};

#[derive(Default)]
pub struct CompactorServiceImpl {
    sender: Option<mpsc::UnboundedSender<Request<DispatchCompactionTaskRequest>>>,
}
impl CompactorServiceImpl {
    pub fn new(sender: mpsc::UnboundedSender<Request<DispatchCompactionTaskRequest>>) -> Self {
        Self {
            sender: Some(sender),
        }
    }
}
#[async_trait::async_trait]
impl CompactorService for CompactorServiceImpl {
    async fn echo(&self, _request: Request<EchoRequest>) -> Result<Response<EchoResponse>, Status> {
        Ok(Response::new(EchoResponse {}))
    }

    async fn dispatch_compaction_task(
        &self,
        request: Request<DispatchCompactionTaskRequest>,
    ) -> Result<Response<DispatchCompactionTaskResponse>, Status> {
        match &self.sender.as_ref() {
            Some(sender) => {
                sender
                    .send(request)
                    .expect("DispatchCompactionTaskRequest should be able to send");
            }
            None => {
                tracing::error!(
                    "fail to send DispatchCompactionTaskRequest, sender has not been initialized."
                );
            }
        }
        Ok(Response::new(DispatchCompactionTaskResponse {
            status: None,
        }))
    }
}

pub struct MonitorServiceImpl {
    await_tree_reg: Option<CompactionAwaitTreeRegRef>,
}

impl MonitorServiceImpl {
    pub fn new(await_tree_reg: Option<CompactionAwaitTreeRegRef>) -> Self {
        Self { await_tree_reg }
    }
}

#[async_trait::async_trait]
impl MonitorService for MonitorServiceImpl {
    async fn stack_trace(
        &self,
        _request: Request<StackTraceRequest>,
    ) -> Result<Response<StackTraceResponse>, Status> {
        let compaction_task_traces = match &self.await_tree_reg {
            None => Default::default(),
            Some(await_tree_reg) => await_tree_reg
                .collect::<Compaction>()
                .into_iter()
                .map(|(k, v)| (format!("{k:?}"), v.to_string()))
                .collect(),
        };
        Ok(Response::new(StackTraceResponse {
            compaction_task_traces,
            ..Default::default()
        }))
    }

    async fn profiling(
        &self,
        _request: Request<ProfilingRequest>,
    ) -> Result<Response<ProfilingResponse>, Status> {
        Err(Status::unimplemented(
            "CPU profiling unimplemented in compactor",
        ))
    }

    async fn heap_profiling(
        &self,
        _request: Request<HeapProfilingRequest>,
    ) -> Result<Response<HeapProfilingResponse>, Status> {
        Err(Status::unimplemented(
            "Heap profiling unimplemented in compactor",
        ))
    }

    async fn list_heap_profiling(
        &self,
        _request: Request<ListHeapProfilingRequest>,
    ) -> Result<Response<ListHeapProfilingResponse>, Status> {
        Err(Status::unimplemented(
            "Heap profiling unimplemented in compactor",
        ))
    }

    async fn analyze_heap(
        &self,
        _request: Request<AnalyzeHeapRequest>,
    ) -> Result<Response<AnalyzeHeapResponse>, Status> {
        Err(Status::unimplemented(
            "Heap profiling unimplemented in compactor",
        ))
    }

    async fn get_streaming_stats(
        &self,
        _request: Request<GetStreamingStatsRequest>,
    ) -> Result<Response<GetStreamingStatsResponse>, Status> {
        Err(Status::unimplemented(
            "Get Back Pressure unimplemented in compactor",
        ))
    }

    async fn tiered_cache_tracing(
        &self,
        _: Request<TieredCacheTracingRequest>,
    ) -> Result<Response<TieredCacheTracingResponse>, Status> {
        Err(Status::unimplemented(
            "Tiered Cache Tracing unimplemented in compactor",
        ))
    }

    async fn get_profile_stats(
        &self,
        _request: Request<GetProfileStatsRequest>,
    ) -> Result<Response<GetProfileStatsResponse>, Status> {
        Err(Status::unimplemented(
            "Get Profile Stats unimplemented in compactor",
        ))
    }
}

```

## High-Level Overview

This file (`rpc.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 164
- Total characters: 5558
- Identifiers found: 59

### Extracted Identifiers

The following 59 identifiers were extracted from this file:

- `AnalyzeHeapRequest`
- `AnalyzeHeapResponse`
- `CompactionAwaitTreeRegRef`
- `CompactorService`
- `CompactorServiceImpl`
- `DispatchCompactionTaskRequest`
- `DispatchCompactionTaskResponse`
- `EchoRequest`
- `EchoResponse`
- `Err`
- `GetProfileStatsRequest`
- `GetProfileStatsResponse`
- `GetStreamingStatsRequest`
- `GetStreamingStatsResponse`
- `HeapProfilingRequest`
- `HeapProfilingResponse`
- `ListHeapProfilingRequest`
- `ListHeapProfilingResponse`
- `MonitorService`
- `MonitorServiceImpl`
- `ProfilingRequest`
- `ProfilingResponse`
- `RisingWave`
- `Some`
- `StackTraceRequest`
- `StackTraceResponse`
- `TieredCacheTracingRequest`
- `TieredCacheTracingResponse`
- `UnboundedSender`
- `analyze_heap`
- `as_ref`
- `async_trait`
- `await_tree_key`
- `await_tree_reg`
- `collect`
- `compaction_task_traces`
- `compactor_service_server`
- `default`
- `derive`
- `dispatch_compaction_task`
- `echo`
- `expect`
- `get_profile_stats`
- `get_streaming_stats`
- `heap_profiling`
- `into_iter`
- `list_heap_profiling`
- `map`
- `monitor_service`
- `monitor_service_server`

_(... and 9 more)_

## Code Structure

### Functions/Methods (12 found)

- `new()`
- `echo()`
- `dispatch_compaction_task()`
- `new()`
- `stack_trace()`
- `profiling()`
- `heap_profiling()`
- `list_heap_profiling()`
- `analyze_heap()`
- `get_streaming_stats()`
- `tiered_cache_tracing()`
- `get_profile_stats()`

### Types/Classes (2 found)

- `CompactorServiceImpl`
- `MonitorServiceImpl`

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

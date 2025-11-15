# Documentation: grpc_exchange.rs

## File Metadata
- **Path:** `src/batch/src/execution/grpc_exchange.rs`
- **Type:** .rs
- **Size:** 3376 characters, 99 lines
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

use std::fmt::{Debug, Formatter};

use futures::StreamExt;
use risingwave_common::array::DataChunk;
use risingwave_expr::expr_context::capture_expr_context;
use risingwave_pb::batch_plan::TaskOutputId;
use risingwave_pb::batch_plan::exchange_source::LocalExecutePlan::{self, Plan};
use risingwave_pb::task_service::{ExecuteRequest, GetDataResponse};
use risingwave_rpc_client::ComputeClient;
use risingwave_rpc_client::error::RpcError;
use tonic::Streaming;

use crate::error::Result;
use crate::exchange_source::ExchangeSource;
use crate::task::TaskId;

/// Use grpc client as the source.
pub struct GrpcExchangeSource {
    stream: Streaming<GetDataResponse>,

    task_output_id: TaskOutputId,
}

impl GrpcExchangeSource {
    pub async fn create(
        client: ComputeClient,
        task_output_id: TaskOutputId,
        local_execute_plan: Option<LocalExecutePlan>,
    ) -> Result<Self> {
        let task_id = task_output_id.get_task_id()?.clone();
        let stream = match local_execute_plan {
            // When in the local execution mode, `GrpcExchangeSource` would send out
            // `ExecuteRequest` and get the data chunks back in a single RPC.
            Some(local_execute_plan) => {
                let plan = try_match_expand!(local_execute_plan, Plan)?;
                let execute_request = ExecuteRequest {
                    task_id: Some(task_id),
                    plan: plan.plan,
                    epoch: plan.epoch,
                    tracing_context: plan.tracing_context,
                    expr_context: Some(capture_expr_context()?),
                };
                client.execute(execute_request).await?
            }
            None => client.get_data(task_output_id.clone()).await?,
        };
        let source = Self {
            stream,
            task_output_id,
        };
        Ok(source)
    }
}

impl Debug for GrpcExchangeSource {
    fn fmt(&self, f: &mut Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("GrpcExchangeSource")
            .field("task_output_id", &self.task_output_id)
            .finish()
    }
}

impl ExchangeSource for GrpcExchangeSource {
    async fn take_data(&mut self) -> Result<Option<DataChunk>> {
        let res = match self.stream.next().await {
            None => {
                return Ok(None);
            }
            Some(r) => r,
        };
        let task_data = res.map_err(RpcError::from_batch_status)?;
        let data = DataChunk::from_protobuf(task_data.get_record_batch()?)?.compact();
        trace!(
            "Receiver taskOutput = {:?}, data = {:?}",
            self.task_output_id, data
        );

        Ok(Some(data))
    }

    fn get_task_id(&self) -> TaskId {
        TaskId::from(self.task_output_id.get_task_id().unwrap())
    }
}

```

## High-Level Overview

This file (`grpc_exchange.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 99
- Total characters: 3376
- Identifiers found: 47

### Extracted Identifiers

The following 47 identifiers were extracted from this file:

- `ComputeClient`
- `DataChunk`
- `ExchangeSource`
- `ExecuteRequest`
- `GetDataResponse`
- `GrpcExchangeSource`
- `LocalExecutePlan`
- `RisingWave`
- `RpcError`
- `Some`
- `StreamExt`
- `TaskId`
- `TaskOutputId`
- `batch_plan`
- `capture_expr_context`
- `clone`
- `compact`
- `create`
- `debug_struct`
- `exchange_source`
- `execute`
- `execute_request`
- `expr_context`
- `field`
- `finish`
- `fmt`
- `from`
- `from_batch_status`
- `from_protobuf`
- `get_data`
- `get_record_batch`
- `get_task_id`
- `local_execute_plan`
- `map_err`
- `next`
- `risingwave_common`
- `risingwave_expr`
- `risingwave_pb`
- `risingwave_rpc_client`
- `take_data`
- `task_data`
- `task_id`
- `task_output_id`
- `task_service`
- `tracing_context`
- `try_match_expand`
- `unwrap`

## Code Structure

### Functions/Methods (4 found)

- `create()`
- `fmt()`
- `take_data()`
- `get_task_id()`

### Types/Classes (1 found)

- `GrpcExchangeSource`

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

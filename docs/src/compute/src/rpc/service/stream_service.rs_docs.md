# Documentation: stream_service.rs

## File Metadata
- **Path:** `src/compute/src/rpc/service/stream_service.rs`
- **Type:** .rs
- **Size:** 2956 characters, 79 lines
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

use futures::{Stream, StreamExt, TryStreamExt};
use risingwave_pb::stream_service::stream_service_server::StreamService;
use risingwave_pb::stream_service::*;
use risingwave_stream::task::{LocalStreamManager, StreamEnvironment};
use tokio::sync::mpsc::unbounded_channel;
use tokio_stream::wrappers::UnboundedReceiverStream;
use tonic::{Request, Response, Status, Streaming};

#[derive(Clone)]
pub struct StreamServiceImpl {
    pub mgr: LocalStreamManager,
    pub env: StreamEnvironment,
}

impl StreamServiceImpl {
    pub fn new(mgr: LocalStreamManager, env: StreamEnvironment) -> Self {
        StreamServiceImpl { mgr, env }
    }
}

#[async_trait::async_trait]
impl StreamService for StreamServiceImpl {
    type StreamingControlStreamStream =
        impl Stream<Item = std::result::Result<StreamingControlStreamResponse, tonic::Status>>;

    async fn streaming_control_stream(
        &self,
        request: Request<Streaming<StreamingControlStreamRequest>>,
    ) -> Result<Response<Self::StreamingControlStreamStream>, Status> {
        let mut stream = request.into_inner().boxed();
        let first_request = stream.try_next().await?;
        let Some(StreamingControlStreamRequest {
            request: Some(streaming_control_stream_request::Request::Init(init_request)),
        }) = first_request
        else {
            return Err(Status::invalid_argument(format!(
                "unexpected first request: {:?}",
                first_request
            )));
        };
        let (tx, rx) = unbounded_channel();
        self.mgr.handle_new_control_stream(tx, stream, init_request);
        Ok(Response::new(UnboundedReceiverStream::new(rx)))
    }

    async fn get_min_uncommitted_object_id(
        &self,
        _request: Request<GetMinUncommittedObjectIdRequest>,
    ) -> Result<Response<GetMinUncommittedObjectIdResponse>, Status> {
        let min_uncommitted_object_id =
            if let Some(hummock) = self.mgr.env.state_store().as_hummock() {
                hummock
                    .min_uncommitted_object_id()
                    .await
                    .map(|object_id| object_id.inner())
                    .unwrap_or(u64::MAX)
            } else {
                u64::MAX
            };
        Ok(Response::new(GetMinUncommittedObjectIdResponse {
            min_uncommitted_object_id,
        }))
    }
}

```

## High-Level Overview

This file (`stream_service.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 79
- Total characters: 2956
- Identifiers found: 43

### Extracted Identifiers

The following 43 identifiers were extracted from this file:

- `Err`
- `GetMinUncommittedObjectIdRequest`
- `GetMinUncommittedObjectIdResponse`
- `Init`
- `LocalStreamManager`
- `RisingWave`
- `Some`
- `StreamEnvironment`
- `StreamExt`
- `StreamService`
- `StreamServiceImpl`
- `StreamingControlStreamRequest`
- `StreamingControlStreamResponse`
- `StreamingControlStreamStream`
- `TryStreamExt`
- `UnboundedReceiverStream`
- `as_hummock`
- `async_trait`
- `boxed`
- `derive`
- `first_request`
- `get_min_uncommitted_object_id`
- `handle_new_control_stream`
- `init_request`
- `inner`
- `into_inner`
- `invalid_argument`
- `let`
- `map`
- `min_uncommitted_object_id`
- `new`
- `object_id`
- `risingwave_pb`
- `risingwave_stream`
- `state_store`
- `stream_service`
- `stream_service_server`
- `streaming_control_stream`
- `streaming_control_stream_request`
- `tokio_stream`
- `try_next`
- `unbounded_channel`
- `unwrap_or`

## Code Structure

### Functions/Methods (3 found)

- `new()`
- `streaming_control_stream()`
- `get_min_uncommitted_object_id()`

### Types/Classes (1 found)

- `StreamServiceImpl`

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

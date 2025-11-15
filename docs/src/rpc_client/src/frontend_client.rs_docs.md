# Documentation: frontend_client.rs

## File Metadata
- **Path:** `src/rpc_client/src/frontend_client.rs`
- **Type:** .rs
- **Size:** 4310 characters, 129 lines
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
use std::time::Duration;

use async_trait::async_trait;
use risingwave_common::config::{MAX_CONNECTION_WINDOW_SIZE, RpcClientConfig};
use risingwave_common::monitor::{EndpointExt, TcpConfig};
use risingwave_common::util::addr::HostAddr;
use risingwave_pb::frontend_service::frontend_service_client::FrontendServiceClient;
use risingwave_pb::frontend_service::{
    GetRunningSqlsRequest, GetRunningSqlsResponse, GetTableReplacePlanRequest,
    GetTableReplacePlanResponse,
};
use tokio_retry::strategy::{ExponentialBackoff, jitter};
use tonic::Response;
use tonic::transport::Endpoint;

use crate::channel::{Channel, WrappedChannelExt};
use crate::error::Result;
use crate::{RpcClient, RpcClientPool};

const DEFAULT_RETRY_INTERVAL: u64 = 50;
const DEFAULT_RETRY_MAX_DELAY: Duration = Duration::from_secs(5);
const DEFAULT_RETRY_MAX_ATTEMPTS: usize = 10;

#[derive(Clone)]
struct FrontendClient(FrontendServiceClient<Channel>);

impl FrontendClient {
    async fn new(host_addr: HostAddr, opts: &RpcClientConfig) -> Result<Self> {
        let channel = Endpoint::from_shared(format!("http://{}", &host_addr))?
            .initial_connection_window_size(MAX_CONNECTION_WINDOW_SIZE)
            .connect_timeout(Duration::from_secs(opts.connect_timeout_secs))
            .monitored_connect(
                "grpc-frontend-client",
                TcpConfig {
                    tcp_nodelay: true,
                    ..Default::default()
                },
            )
            .await?
            .wrapped();

        Ok(Self(
            FrontendServiceClient::new(channel).max_decoding_message_size(usize::MAX),
        ))
    }
}

// similar to the stream_client used in the Meta node
pub type FrontendClientPool = RpcClientPool<FrontendRetryClient>;
pub type FrontendClientPoolRef = Arc<FrontendClientPool>;

#[async_trait]
impl RpcClient for FrontendRetryClient {
    async fn new_client(host_addr: HostAddr, opts: &RpcClientConfig) -> Result<Self> {
        Self::new(host_addr, opts).await
    }
}

#[derive(Clone)]
pub struct FrontendRetryClient {
    client: FrontendClient,
}

impl FrontendRetryClient {
    async fn new(host_addr: HostAddr, opts: &RpcClientConfig) -> Result<Self> {
        let client = FrontendClient::new(host_addr, opts).await?;
        Ok(Self { client })
    }

    #[inline(always)]
    fn get_retry_strategy() -> impl Iterator<Item = Duration> {
        ExponentialBackoff::from_millis(DEFAULT_RETRY_INTERVAL)
            .max_delay(DEFAULT_RETRY_MAX_DELAY)
            .take(DEFAULT_RETRY_MAX_ATTEMPTS)
            .map(jitter)
    }

    fn should_retry(status: &tonic::Status) -> bool {
        if status.code() == tonic::Code::Unavailable
            || status.code() == tonic::Code::Unknown
            || status.code() == tonic::Code::Unauthenticated
            || status.code() == tonic::Code::Aborted
        {
            return true;
        }
        false
    }

    pub async fn get_table_replace_plan(
        &self,
        request: GetTableReplacePlanRequest,
    ) -> std::result::Result<Response<GetTableReplacePlanResponse>, tonic::Status> {
        tokio_retry::RetryIf::spawn(
            Self::get_retry_strategy(),
            || async {
                self.client
                    .to_owned()
                    .0
                    .get_table_replace_plan(request.clone())
                    .await
            },
            Self::should_retry,
        )
        .await
    }

    pub async fn get_running_sqls(
        &self,
        request: GetRunningSqlsRequest,
    ) -> std::result::Result<Response<GetRunningSqlsResponse>, tonic::Status> {
        self.client.0.to_owned().get_running_sqls(request).await
    }
}

```

## High-Level Overview

This file (`frontend_client.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 129
- Total characters: 4310
- Identifiers found: 54

### Extracted Identifiers

The following 54 identifiers were extracted from this file:

- `EndpointExt`
- `ExponentialBackoff`
- `FrontendClient`
- `FrontendClientPool`
- `FrontendClientPoolRef`
- `FrontendRetryClient`
- `FrontendServiceClient`
- `GetRunningSqlsRequest`
- `GetRunningSqlsResponse`
- `GetTableReplacePlanRequest`
- `GetTableReplacePlanResponse`
- `HostAddr`
- `RetryIf`
- `RisingWave`
- `RpcClient`
- `RpcClientConfig`
- `RpcClientPool`
- `Self`
- `TcpConfig`
- `WrappedChannelExt`
- `async_trait`
- `clone`
- `code`
- `connect_timeout`
- `connect_timeout_secs`
- `default`
- `derive`
- `from_millis`
- `from_secs`
- `from_shared`
- `frontend_service`
- `frontend_service_client`
- `get_retry_strategy`
- `get_running_sqls`
- `get_table_replace_plan`
- `host_addr`
- `initial_connection_window_size`
- `inline`
- `map`
- `max_decoding_message_size`
- `max_delay`
- `monitored_connect`
- `new`
- `new_client`
- `risingwave_common`
- `risingwave_pb`
- `should_retry`
- `spawn`
- `stream_client`
- `take`

_(... and 4 more)_

## Code Structure

### Functions/Methods (7 found)

- `new()`
- `new_client()`
- `new()`
- `get_retry_strategy()`
- `should_retry()`
- `get_table_replace_plan()`
- `get_running_sqls()`

### Types/Classes (2 found)

- `FrontendClient`
- `FrontendRetryClient`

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

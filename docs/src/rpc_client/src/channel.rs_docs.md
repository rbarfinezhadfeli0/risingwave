# Documentation: channel.rs

## File Metadata
- **Path:** `src/rpc_client/src/channel.rs`
- **Type:** .rs
- **Size:** 3275 characters, 91 lines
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

use std::task::{Context, Poll};

use futures::Future;
use http::HeaderValue;
use risingwave_common::util::tracing::TracingContext;
use tonic::body::BoxBody;
use tower::Service;

/// A service wrapper that hacks the gRPC request and response for observability.
///
/// - Inject the [`TracingContext`] obtained from the current tracing span into the HTTP headers of the request.
///   The server can then extract the [`TracingContext`] from the HTTP headers with the `TracingExtract` middleware.
///   See also `TracingExtract` in the `common_service` crate.
///
/// - Add the path of the request (indicating the gRPC call) to the response headers. The error reporting can then
///   include the gRPC call name in the message.
#[derive(Clone, Debug)]
pub struct WrappedChannel {
    inner: tonic::transport::Channel,
}

#[cfg(not(madsim))]
impl Service<http::Request<BoxBody>> for WrappedChannel {
    type Error = tonic::transport::Error;
    type Response = http::Response<BoxBody>;

    type Future = impl Future<Output = Result<Self::Response, Self::Error>>;

    fn poll_ready(&mut self, cx: &mut Context<'_>) -> Poll<Result<(), Self::Error>> {
        self.inner.poll_ready(cx)
    }

    fn call(&mut self, mut req: http::Request<BoxBody>) -> Self::Future {
        // This is necessary because tonic internally uses `tower::buffer::Buffer`.
        // See https://github.com/tower-rs/tower/issues/547#issuecomment-767629149
        // for details on why this is necessary
        let clone = self.inner.clone();
        let mut inner = std::mem::replace(&mut self.inner, clone);

        async move {
            let path = req.uri().path().to_owned();

            let headers = TracingContext::from_current_span().to_http_headers();
            req.headers_mut().extend(headers);

            let mut response = inner.call(req).await;

            if let Ok(response) = &mut response {
                if let Ok(path) = HeaderValue::from_str(&path) {
                    response
                        .headers_mut()
                        .insert(risingwave_error::tonic::CALL_KEY, path);
                }
            }

            response
        }
    }
}

#[cfg(not(madsim))]
pub type Channel = WrappedChannel;
#[cfg(madsim)]
pub type Channel = tonic::transport::Channel;

/// An extension trait for tonic's `Channel` that wraps it into a [`WrappedChannel`].
#[easy_ext::ext(WrappedChannelExt)]
impl tonic::transport::Channel {
    /// Wraps the channel into a [`WrappedChannel`] for observability.
    pub fn wrapped(self) -> Channel {
        #[cfg(not(madsim))]
        return WrappedChannel { inner: self };
        #[cfg(madsim)]
        return self;
    }
}

```

## High-Level Overview

This file (`channel.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 91
- Total characters: 3275
- Identifiers found: 35

### Extracted Identifiers

The following 35 identifiers were extracted from this file:

- `BoxBody`
- `Channel`
- `Error`
- `Future`
- `HeaderValue`
- `Response`
- `RisingWave`
- `TracingContext`
- `TracingExtract`
- `WrappedChannel`
- `WrappedChannelExt`
- `call`
- `cfg`
- `clone`
- `common_service`
- `derive`
- `easy_ext`
- `ext`
- `extend`
- `for`
- `from_current_span`
- `from_str`
- `headers_mut`
- `insert`
- `not`
- `path`
- `poll_ready`
- `replace`
- `request`
- `risingwave_common`
- `risingwave_error`
- `to_http_headers`
- `to_owned`
- `uri`
- `wrapped`

## Code Structure

### Functions/Methods (3 found)

- `poll_ready()`
- `call()`
- `wrapped()`

### Types/Classes (2 found)

- `WrappedChannel`
- `for`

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

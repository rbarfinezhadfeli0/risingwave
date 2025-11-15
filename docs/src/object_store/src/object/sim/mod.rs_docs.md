# Documentation: mod.rs

## File Metadata
- **Path:** `src/object_store/src/object/sim/mod.rs`
- **Type:** .rs
- **Size:** 7641 characters, 269 lines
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

#![cfg(madsim)]

mod client;
mod error;
use bytes::{BufMut, BytesMut};
pub use error::SimError;
use futures::Stream;
mod rpc_server;
pub use rpc_server::SimServer;
mod service;

use std::net::SocketAddr;
use std::ops::{Range, RangeBounds};
use std::pin::Pin;
use std::task::{Context, Poll};

use madsim::rand::{RngCore, thread_rng};
use madsim::time::{Duration, sleep};
use risingwave_common::range::RangeBoundsExt;

use self::client::Client;
use self::service::Response;
use super::{
    Bytes, ObjectDataStream, ObjectError, ObjectMetadata, ObjectMetadataIter, ObjectRangeBounds,
    ObjectResult, ObjectStore, StreamingUploader,
};

pub struct SimStreamingUploader {
    client: Client,
    key: String,
    buf: BytesMut,
}

impl SimStreamingUploader {
    fn new(client: Client, key: String) -> Self {
        Self {
            client,
            key,
            buf: Default::default(),
        }
    }
}

impl StreamingUploader for SimStreamingUploader {
    async fn write_bytes(&mut self, data: Bytes) -> ObjectResult<()> {
        self.buf.put(data);
        Ok(())
    }

    async fn finish(mut self) -> ObjectResult<()> {
        if self.buf.is_empty() {
            Err(ObjectError::internal("upload empty object"))
        } else {
            let resp = self
                .client
                .send_request(service::Request::Upload {
                    path: self.key,
                    obj: self.buf.freeze(),
                })
                .await?;
            let Response::Upload = resp else {
                panic!("expect Response::Upload");
            };
            Ok(())
        }
    }

    fn get_memory_usage(&self) -> u64 {
        self.buf.len() as u64
    }
}

pub struct SimDataIterator {
    data: Bytes,
    offset: usize,
}

impl SimDataIterator {
    pub fn new(data: Bytes) -> Self {
        Self { data, offset: 0 }
    }
}

impl Stream for SimDataIterator {
    type Item = ObjectResult<Bytes>;

    fn poll_next(mut self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<Option<Self::Item>> {
        const MAX_PACKET_SIZE: usize = 128 * 1024;
        if self.offset >= self.data.len() {
            return Poll::Ready(None);
        }
        let read_len = std::cmp::min(self.data.len() - self.offset, MAX_PACKET_SIZE);
        let data = self.data.slice(self.offset..(self.offset + read_len));
        self.offset += read_len;
        Poll::Ready(Some(Ok(data)))
    }
}

pub struct SimObjectStore {
    client: Client,
}

#[async_trait::async_trait]
impl ObjectStore for SimObjectStore {
    type StreamingUploader = SimStreamingUploader;

    fn get_object_prefix(&self, _obj_id: u64, _use_new_object_prefix_strategy: bool) -> String {
        String::default()
    }

    async fn upload(&self, path: &str, obj: Bytes) -> ObjectResult<()> {
        if obj.is_empty() {
            Err(ObjectError::internal("upload empty object"))
        } else {
            let path = path.to_string();
            let resp = self
                .client
                .send_request(service::Request::Upload { path, obj })
                .await?;
            if let Response::Upload = resp {
                Ok(())
            } else {
                panic!("expect Response::Upload");
            }
        }
    }

    async fn streaming_upload(&self, path: &str) -> ObjectResult<Self::StreamingUploader> {
        Ok(SimStreamingUploader::new(
            self.client.clone(),
            path.to_string(),
        ))
    }

    async fn read(&self, path: &str, range: impl ObjectRangeBounds) -> ObjectResult<Bytes> {
        let path = path.to_string();
        let resp = self
            .client
            .send_request(service::Request::Read { path })
            .await?;
        if let Response::Read(obj) = resp {
            if let Some(end) = range.end()
                && end > obj.len()
            {
                return Err(SimError::other("bad block offset and size").into());
            }
            Ok(obj.slice(range))
        } else {
            panic!("expect Response::Read");
        }
    }

    async fn metadata(&self, path: &str) -> ObjectResult<ObjectMetadata> {
        let path = path.to_string();
        if let Response::Metadata(m) = self
            .client
            .send_request(service::Request::Metadata { path })
            .await?
        {
            Ok(m)
        } else {
            panic!("expect Response::Metadata");
        }
    }

    async fn streaming_read(
        &self,
        path: &str,
        range: Range<usize>,
    ) -> ObjectResult<ObjectDataStream> {
        let path = path.to_string();
        let resp = self
            .client
            .send_request(service::Request::Read { path })
            .await?;
        let Response::Read(body) = resp else {
            panic!("expect Response::Read");
        };

        Ok(Box::pin(SimDataIterator::new(body.slice(range))))
    }

    async fn delete(&self, path: &str) -> ObjectResult<()> {
        let path = path.to_string();
        let resp = self
            .client
            .send_request(service::Request::Delete { path })
            .await?;
        if let Response::Delete = resp {
            Ok(())
        } else {
            panic!("expect Response::Delete");
        }
    }

    async fn delete_objects(&self, paths: &[String]) -> ObjectResult<()> {
        let resp = self
            .client
            .send_request(service::Request::DeleteObjects {
                paths: paths.to_vec(),
            })
            .await?;
        if let Response::DeleteObjects = resp {
            Ok(())
        } else {
            panic!("expect Response::DeleteObjects");
        }
    }

    async fn list(
        &self,
        path: &str,
        start_after: Option<String>,
        limit: Option<usize>,
    ) -> ObjectResult<ObjectMetadataIter> {
        if let Some(start_after) = start_after {
            tracing::warn!(start_after, "start_after is ignored by SimObjectStore");
        }
        if let Some(limit) = limit {
            tracing::warn!(limit, "limit is ignored by SimObjectStore");
        }
        let path = path.to_string();
        let resp = self
            .client
            .send_request(service::Request::List { path })
            .await?;
        if let Response::List(o) = resp {
            Ok(Box::pin(o))
        } else {
            panic!("expect Response::List");
        }
    }

    fn store_media_type(&self) -> &'static str {
        "sim"
    }
}

impl SimObjectStore {
    pub fn new(addr: &str) -> Self {
        let addr = addr.strip_prefix("sim://").unwrap();
        let (_access_key_id, rest) = addr.split_once(':').unwrap();
        let (_secret_access_key, rest) = rest.split_once('@').unwrap();
        let (address, _bucket) = rest.split_once('/').unwrap();

        Self {
            client: Client::new(
                address
                    .parse::<SocketAddr>()
                    .expect(&format!("parse SockAddr failed: {}", address)),
            ),
        }
    }
}

```

## High-Level Overview

This file (`mod.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 269
- Total characters: 7641
- Identifiers found: 72

### Extracted Identifiers

The following 72 identifiers were extracted from this file:

- `BufMut`
- `BytesMut`
- `DeleteObjects`
- `Err`
- `Item`
- `List`
- `Metadata`
- `ObjectDataStream`
- `ObjectError`
- `ObjectMetadata`
- `ObjectMetadataIter`
- `ObjectRangeBounds`
- `ObjectResult`
- `ObjectStore`
- `RangeBounds`
- `RangeBoundsExt`
- `Read`
- `Ready`
- `RisingWave`
- `RngCore`
- `SimDataIterator`
- `SimError`
- `SimObjectStore`
- `SimServer`
- `SimStreamingUploader`
- `SockAddr`
- `SocketAddr`
- `Some`
- `StreamingUploader`
- `async_trait`
- `cfg`
- `clone`
- `default`
- `delete`
- `delete_objects`
- `end`
- `expect`
- `finish`
- `freeze`
- `get_memory_usage`
- `get_object_prefix`
- `internal`
- `into`
- `is_empty`
- `len`
- `let`
- `list`
- `metadata`
- `min`
- `new`

_(... and 22 more)_

## Code Structure

### Functions/Methods (17 found)

- `new()`
- `write_bytes()`
- `finish()`
- `get_memory_usage()`
- `new()`
- `poll_next()`
- `get_object_prefix()`
- `upload()`
- `streaming_upload()`
- `read()`
- `metadata()`
- `streaming_read()`
- `delete()`
- `delete_objects()`
- `list()`
- `store_media_type()`
- `new()`

### Types/Classes (3 found)

- `SimStreamingUploader`
- `SimDataIterator`
- `SimObjectStore`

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

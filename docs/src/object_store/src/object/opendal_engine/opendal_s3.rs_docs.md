# Documentation: opendal_s3.rs

## File Metadata
- **Path:** `src/object_store/src/object/opendal_engine/opendal_s3.rs`
- **Type:** .rs
- **Size:** 3994 characters, 115 lines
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

use opendal::Operator;
use opendal::layers::LoggingLayer;
use opendal::raw::HttpClient;
use opendal::services::S3;
use risingwave_common::config::ObjectStoreConfig;

use super::{MediaType, OpendalObjectStore};
use crate::object::ObjectResult;
use crate::object::object_metrics::ObjectStoreMetrics;

impl OpendalObjectStore {
    /// create opendal s3 engine.
    pub fn new_s3_engine(
        bucket: String,
        config: Arc<ObjectStoreConfig>,
        metrics: Arc<ObjectStoreMetrics>,
    ) -> ObjectResult<Self> {
        // Create s3 builder.
        let mut builder = S3::default().bucket(&bucket);
        // For AWS S3, there is no need to set an endpoint; for other S3 compatible object stores, it is necessary to set this field.
        if let Ok(endpoint_url) = std::env::var("RW_S3_ENDPOINT") {
            builder = builder.endpoint(&endpoint_url);
        }

        if std::env::var("RW_IS_FORCE_PATH_STYLE").is_err() {
            builder = builder.enable_virtual_host_style();
        }

        let http_client = Self::new_http_client(&config)?;
        builder = builder.http_client(http_client);

        let op: Operator = Operator::new(builder)?
            .layer(LoggingLayer::default())
            .finish();

        Ok(Self {
            op,
            media_type: MediaType::S3,
            config,
            metrics,
        })
    }

    /// Creates a minio client. The server should be like `minio://key:secret@address:port/bucket`.
    pub fn new_minio_engine(
        server: &str,
        config: Arc<ObjectStoreConfig>,
        metrics: Arc<ObjectStoreMetrics>,
    ) -> ObjectResult<Self> {
        let server = server.strip_prefix("minio://").unwrap();
        let (access_key_id, rest) = server.split_once(':').unwrap();
        let (secret_access_key, mut rest) = rest.split_once('@').unwrap();

        let endpoint_prefix = if let Some(rest_stripped) = rest.strip_prefix("https://") {
            rest = rest_stripped;
            "https://"
        } else if let Some(rest_stripped) = rest.strip_prefix("http://") {
            rest = rest_stripped;
            "http://"
        } else {
            "http://"
        };
        let (address, bucket) = rest.split_once('/').unwrap();
        let builder = S3::default()
            .bucket(bucket)
            .region("custom")
            .access_key_id(access_key_id)
            .secret_access_key(secret_access_key)
            .endpoint(&format!("{}{}", endpoint_prefix, address))
            .disable_config_load()
            .http_client(Self::new_http_client(&config)?);
        let op: Operator = Operator::new(builder)?
            .layer(LoggingLayer::default())
            .finish();

        Ok(Self {
            op,
            media_type: MediaType::Minio,
            config,
            metrics,
        })
    }

    pub fn new_http_client(config: &ObjectStoreConfig) -> ObjectResult<HttpClient> {
        let mut client_builder = reqwest::ClientBuilder::new();

        if let Some(keepalive_ms) = config.s3.keepalive_ms.as_ref() {
            client_builder = client_builder.tcp_keepalive(Duration::from_millis(*keepalive_ms));
        }

        if let Some(nodelay) = config.s3.nodelay.as_ref() {
            client_builder = client_builder.tcp_nodelay(*nodelay);
        }

        Ok(HttpClient::build(client_builder)?)
    }
}

```

## High-Level Overview

This file (`opendal_s3.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 115
- Total characters: 3994
- Identifiers found: 44

### Extracted Identifiers

The following 44 identifiers were extracted from this file:

- `ClientBuilder`
- `HttpClient`
- `LoggingLayer`
- `MediaType`
- `ObjectResult`
- `ObjectStoreConfig`
- `ObjectStoreMetrics`
- `OpendalObjectStore`
- `RisingWave`
- `Some`
- `access_key_id`
- `as_ref`
- `bucket`
- `build`
- `client_builder`
- `default`
- `disable_config_load`
- `enable_virtual_host_style`
- `endpoint`
- `endpoint_prefix`
- `endpoint_url`
- `finish`
- `from_millis`
- `http_client`
- `is_err`
- `keepalive_ms`
- `layer`
- `let`
- `media_type`
- `new`
- `new_http_client`
- `new_minio_engine`
- `new_s3_engine`
- `object_metrics`
- `region`
- `rest_stripped`
- `risingwave_common`
- `secret_access_key`
- `split_once`
- `strip_prefix`
- `tcp_keepalive`
- `tcp_nodelay`
- `unwrap`
- `var`

## Code Structure

### Functions/Methods (3 found)

- `new_s3_engine()`
- `new_minio_engine()`
- `new_http_client()`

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

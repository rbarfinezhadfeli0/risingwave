# Documentation: webhdfs.rs

## File Metadata
- **Path:** `src/connector/src/sink/file_sink/webhdfs.rs`
- **Type:** .rs
- **Size:** 3818 characters, 118 lines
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
use std::collections::{BTreeMap, HashMap};

use anyhow::anyhow;
use opendal::Operator;
use opendal::layers::LoggingLayer;
use opendal::services::Webhdfs;
use serde::Deserialize;
use serde_with::serde_as;
use with_options::WithOptions;

use super::opendal_sink::{BatchingStrategy, FileSink};
use crate::sink::file_sink::opendal_sink::OpendalSinkBackend;
use crate::sink::{Result, SINK_TYPE_APPEND_ONLY, SINK_TYPE_OPTION, SINK_TYPE_UPSERT, SinkError};
use crate::source::UnknownFields;
#[derive(Deserialize, Debug, Clone, WithOptions)]
pub struct WebhdfsCommon {
    #[serde(rename = "webhdfs.endpoint")]
    pub endpoint: String,
    /// The directory where the sink file is located.
    #[serde(rename = "webhdfs.path")]
    pub path: String,
}

#[serde_as]
#[derive(Clone, Debug, Deserialize, WithOptions)]
pub struct WebhdfsConfig {
    #[serde(flatten)]
    pub common: WebhdfsCommon,

    #[serde(flatten)]
    pub batching_strategy: BatchingStrategy,

    pub r#type: String, // accept "append-only"

    #[serde(flatten)]
    pub unknown_fields: HashMap<String, String>,
}

pub const WEBHDFS_SINK: &str = "webhdfs";

impl<S: OpendalSinkBackend> FileSink<S> {
    pub fn new_webhdfs_sink(config: WebhdfsConfig) -> Result<Operator> {
        // Create webhdfs backend builder.
        let builder = Webhdfs::default()
            .endpoint(&config.common.endpoint)
            .root(&config.common.path);

        let operator: Operator = Operator::new(builder)?
            .layer(LoggingLayer::default())
            .finish();

        Ok(operator)
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct WebhdfsSink;

impl UnknownFields for WebhdfsConfig {
    fn unknown_fields(&self) -> HashMap<String, String> {
        self.unknown_fields.clone()
    }
}

impl OpendalSinkBackend for WebhdfsSink {
    type Properties = WebhdfsConfig;

    const SINK_NAME: &'static str = WEBHDFS_SINK;

    fn from_btreemap(btree_map: BTreeMap<String, String>) -> Result<Self::Properties> {
        let config =
            serde_json::from_value::<WebhdfsConfig>(serde_json::to_value(btree_map).unwrap())
                .map_err(|e| SinkError::Config(anyhow!(e)))?;
        if config.r#type != SINK_TYPE_APPEND_ONLY && config.r#type != SINK_TYPE_UPSERT {
            return Err(SinkError::Config(anyhow!(
                "`{}` must be {}, or {}",
                SINK_TYPE_OPTION,
                SINK_TYPE_APPEND_ONLY,
                SINK_TYPE_UPSERT
            )));
        }
        Ok(config)
    }

    fn new_operator(properties: WebhdfsConfig) -> Result<Operator> {
        FileSink::<WebhdfsSink>::new_webhdfs_sink(properties)
    }

    fn get_path(properties: Self::Properties) -> String {
        properties.common.path
    }

    fn get_engine_type() -> super::opendal_sink::EngineType {
        super::opendal_sink::EngineType::Webhdfs
    }

    fn get_batching_strategy(properties: Self::Properties) -> BatchingStrategy {
        BatchingStrategy {
            max_row_count: properties.batching_strategy.max_row_count,
            rollover_seconds: properties.batching_strategy.rollover_seconds,
            path_partition_prefix: properties.batching_strategy.path_partition_prefix,
        }
    }
}

```

## High-Level Overview

This file (`webhdfs.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 118
- Total characters: 3818
- Identifiers found: 48

### Extracted Identifiers

The following 48 identifiers were extracted from this file:

- `BatchingStrategy`
- `Config`
- `EngineType`
- `Err`
- `FileSink`
- `HashMap`
- `LoggingLayer`
- `OpendalSinkBackend`
- `PartialEq`
- `Properties`
- `RisingWave`
- `SinkError`
- `UnknownFields`
- `WebhdfsCommon`
- `WebhdfsConfig`
- `WebhdfsSink`
- `WithOptions`
- `batching_strategy`
- `btree_map`
- `clone`
- `default`
- `derive`
- `endpoint`
- `file_sink`
- `finish`
- `from_btreemap`
- `from_value`
- `get_batching_strategy`
- `get_engine_type`
- `get_path`
- `layer`
- `map_err`
- `max_row_count`
- `new`
- `new_operator`
- `new_webhdfs_sink`
- `opendal_sink`
- `path_partition_prefix`
- `rollover_seconds`
- `root`
- `serde`
- `serde_as`
- `serde_json`
- `serde_with`
- `to_value`
- `unknown_fields`
- `unwrap`
- `with_options`

## Code Structure

### Functions/Methods (7 found)

- `new_webhdfs_sink()`
- `unknown_fields()`
- `from_btreemap()`
- `new_operator()`
- `get_path()`
- `get_engine_type()`
- `get_batching_strategy()`

### Types/Classes (3 found)

- `WebhdfsCommon`
- `WebhdfsConfig`
- `WebhdfsSink`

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

# Documentation: elasticsearch.rs

## File Metadata
- **Path:** `src/connector/src/sink/elasticsearch_opensearch/elasticsearch.rs`
- **Type:** .rs
- **Size:** 2857 characters, 86 lines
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

use risingwave_common::catalog::Schema;
use tonic::async_trait;

use super::super::writer::{AsyncTruncateLogSinkerOf, AsyncTruncateSinkWriterExt};
use super::super::{DummySinkCommitCoordinator, Sink, SinkError, SinkParam, SinkWriterParam};
use super::elasticsearch_opensearch_client::ElasticSearchOpenSearchSinkWriter;
use super::elasticsearch_opensearch_config::ElasticSearchOpenSearchConfig;
use crate::enforce_secret::EnforceSecret;
use crate::sink::Result;

pub const ES_SINK: &str = "elasticsearch";

#[derive(Debug)]
pub struct ElasticSearchSink {
    config: ElasticSearchOpenSearchConfig,
    schema: Schema,
    pk_indices: Vec<usize>,
    is_append_only: bool,
}

impl EnforceSecret for ElasticSearchSink {
    fn enforce_secret<'a>(
        prop_iter: impl Iterator<Item = &'a str>,
    ) -> crate::error::ConnectorResult<()> {
        for prop in prop_iter {
            ElasticSearchOpenSearchConfig::enforce_one(prop)?;
        }
        Ok(())
    }
}

#[async_trait]
impl TryFrom<SinkParam> for ElasticSearchSink {
    type Error = SinkError;

    fn try_from(param: SinkParam) -> std::result::Result<Self, Self::Error> {
        let schema = param.schema();
        let config = ElasticSearchOpenSearchConfig::from_btreemap(param.properties)?;
        Ok(Self {
            config,
            schema,
            pk_indices: param.downstream_pk,
            is_append_only: param.sink_type.is_append_only(),
        })
    }
}

impl Sink for ElasticSearchSink {
    type Coordinator = DummySinkCommitCoordinator;
    type LogSinker = AsyncTruncateLogSinkerOf<ElasticSearchOpenSearchSinkWriter>;

    const SINK_NAME: &'static str = ES_SINK;

    async fn validate(&self) -> Result<()> {
        self.config.validate_config(&self.schema)?;
        let client = self.config.build_client(Self::SINK_NAME)?;
        client.ping().await?;
        Ok(())
    }

    async fn new_log_sinker(&self, _writer_param: SinkWriterParam) -> Result<Self::LogSinker> {
        Ok(ElasticSearchOpenSearchSinkWriter::new(
            self.config.clone(),
            self.schema.clone(),
            self.pk_indices.clone(),
            Self::SINK_NAME,
            self.is_append_only,
        )?
        .into_log_sinker(self.config.concurrent_requests))
    }
}

```

## High-Level Overview

This file (`elasticsearch.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 86
- Total characters: 2857
- Identifiers found: 40

### Extracted Identifiers

The following 40 identifiers were extracted from this file:

- `AsyncTruncateLogSinkerOf`
- `AsyncTruncateSinkWriterExt`
- `ConnectorResult`
- `Coordinator`
- `DummySinkCommitCoordinator`
- `ElasticSearchOpenSearchConfig`
- `ElasticSearchOpenSearchSinkWriter`
- `ElasticSearchSink`
- `EnforceSecret`
- `Error`
- `LogSinker`
- `RisingWave`
- `SinkError`
- `SinkParam`
- `SinkWriterParam`
- `TryFrom`
- `async_trait`
- `build_client`
- `clone`
- `concurrent_requests`
- `derive`
- `downstream_pk`
- `elasticsearch_opensearch_client`
- `elasticsearch_opensearch_config`
- `enforce_one`
- `enforce_secret`
- `from_btreemap`
- `into_log_sinker`
- `is_append_only`
- `new`
- `new_log_sinker`
- `ping`
- `pk_indices`
- `prop_iter`
- `risingwave_common`
- `schema`
- `sink_type`
- `try_from`
- `validate`
- `validate_config`

## Code Structure

### Functions/Methods (4 found)

- `enforce_secret()`
- `try_from()`
- `validate()`
- `new_log_sinker()`

### Types/Classes (1 found)

- `ElasticSearchSink`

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

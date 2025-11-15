# Documentation: reader.rs

## File Metadata
- **Path:** `src/connector/src/source/mqtt/source/reader.rs`
- **Type:** .rs
- **Size:** 3462 characters, 109 lines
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

use async_trait::async_trait;
use futures_async_stream::try_stream;
use rumqttc::v5::mqttbytes::QoS;
use rumqttc::v5::mqttbytes::v5::Filter;
use rumqttc::v5::{ConnectionError, Event, Incoming};
use thiserror_ext::AsReport;

use super::MqttSplit;
use super::message::MqttMessage;
use crate::error::ConnectorResult as Result;
use crate::parser::ParserConfig;
use crate::source::common::into_chunk_stream;
use crate::source::mqtt::MqttProperties;
use crate::source::{BoxSourceChunkStream, Column, SourceContextRef, SourceMessage, SplitReader};

pub struct MqttSplitReader {
    eventloop: rumqttc::v5::EventLoop,
    #[expect(dead_code)]
    client: rumqttc::v5::AsyncClient,
    #[expect(dead_code)]
    qos: QoS,
    #[expect(dead_code)]
    splits: Vec<MqttSplit>,
    #[expect(dead_code)]
    properties: MqttProperties,
    parser_config: ParserConfig,
    source_ctx: SourceContextRef,
}

#[async_trait]
impl SplitReader for MqttSplitReader {
    type Properties = MqttProperties;
    type Split = MqttSplit;

    async fn new(
        properties: MqttProperties,
        splits: Vec<MqttSplit>,
        parser_config: ParserConfig,
        source_ctx: SourceContextRef,
        _columns: Option<Vec<Column>>,
    ) -> Result<Self> {
        let (client, eventloop) = properties
            .common
            .build_client(source_ctx.actor_id, source_ctx.fragment_id as u64)
            .inspect_err(|e| tracing::error!("Failed to build mqtt client: {}", e.as_report()))?;

        let qos = properties.common.qos();

        client
            .subscribe_many(
                splits
                    .iter()
                    .cloned()
                    .map(|split| Filter::new(split.topic, qos)),
            )
            .await?;

        Ok(Self {
            eventloop,
            client,
            qos,
            splits,
            properties,
            parser_config,
            source_ctx,
        })
    }

    fn into_stream(self) -> BoxSourceChunkStream {
        let parser_config = self.parser_config.clone();
        let source_context = self.source_ctx.clone();
        into_chunk_stream(self.into_data_stream(), parser_config, source_context)
    }
}

impl MqttSplitReader {
    #[try_stream(ok = Vec<SourceMessage>, error = crate::error::ConnectorError)]
    async fn into_data_stream(self) {
        let mut eventloop = self.eventloop;
        loop {
            match eventloop.poll().await {
                Ok(Event::Incoming(Incoming::Publish(p))) => {
                    let msg = MqttMessage::new(p);
                    yield vec![SourceMessage::from(msg)];
                }
                Ok(_) => (),
                Err(ConnectionError::Timeout(_) | ConnectionError::RequestsDone) => {
                    continue;
                }
                Err(e) => return Err(e.into()),
            }
        }
    }
}

```

## High-Level Overview

This file (`reader.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 109
- Total characters: 3462
- Identifiers found: 51

### Extracted Identifiers

The following 51 identifiers were extracted from this file:

- `AsReport`
- `AsyncClient`
- `BoxSourceChunkStream`
- `ConnectionError`
- `ConnectorError`
- `ConnectorResult`
- `Err`
- `EventLoop`
- `Incoming`
- `MqttMessage`
- `MqttProperties`
- `MqttSplit`
- `MqttSplitReader`
- `ParserConfig`
- `Properties`
- `Publish`
- `RequestsDone`
- `RisingWave`
- `SourceContextRef`
- `SourceMessage`
- `Split`
- `SplitReader`
- `Timeout`
- `actor_id`
- `as_report`
- `async_trait`
- `build_client`
- `clone`
- `cloned`
- `dead_code`
- `expect`
- `fragment_id`
- `from`
- `futures_async_stream`
- `inspect_err`
- `into`
- `into_chunk_stream`
- `into_data_stream`
- `into_stream`
- `iter`
- `let`
- `map`
- `new`
- `parser_config`
- `poll`
- `qos`
- `source_context`
- `source_ctx`
- `subscribe_many`
- `thiserror_ext`

_(... and 1 more)_

## Code Structure

### Functions/Methods (3 found)

- `new()`
- `into_stream()`
- `into_data_stream()`

### Types/Classes (1 found)

- `MqttSplitReader`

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

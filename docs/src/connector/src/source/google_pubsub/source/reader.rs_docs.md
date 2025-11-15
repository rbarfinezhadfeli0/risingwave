# Documentation: reader.rs

## File Metadata
- **Path:** `src/connector/src/source/google_pubsub/source/reader.rs`
- **Type:** .rs
- **Size:** 3793 characters, 114 lines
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
use google_cloud_pubsub::subscription::Subscription;
use risingwave_common::{bail, ensure};
use tonic::Code;

use super::TaggedReceivedMessage;
use crate::error::{ConnectorError, ConnectorResult as Result};
use crate::parser::ParserConfig;
use crate::source::google_pubsub::{PubsubProperties, PubsubSplit};
use crate::source::{
    BoxSourceChunkStream, Column, SourceContextRef, SourceMessage, SplitId, SplitMetaData,
    SplitReader, into_chunk_stream,
};

const PUBSUB_MAX_FETCH_MESSAGES: usize = 1024;

pub struct PubsubSplitReader {
    subscription: Subscription,

    split_id: SplitId,
    parser_config: ParserConfig,
    source_ctx: SourceContextRef,
}

impl PubsubSplitReader {
    #[try_stream(ok = Vec<SourceMessage>, error = ConnectorError)]
    async fn into_data_stream(self) {
        loop {
            let pull_result = self
                .subscription
                .pull(PUBSUB_MAX_FETCH_MESSAGES as i32, None)
                .await;

            let raw_chunk = match pull_result {
                Ok(chunk) => chunk,
                Err(e) => match e.code() {
                    Code::NotFound => bail!("subscription not found"),
                    Code::PermissionDenied => bail!("not authorized to access subscription"),
                    _ => continue,
                },
            };

            // Sleep if we get an empty batch -- this should generally not happen
            // since subscription.pull claims to block until at least a single message is available.
            // But pull seems to time out at some point a return with no messages, so we need to see
            // ? if that's somehow adjustable or we can skip sleeping and hand it off to pull again
            if raw_chunk.is_empty() {
                continue;
            }

            let mut chunk: Vec<SourceMessage> = Vec::with_capacity(raw_chunk.len());

            for message in raw_chunk {
                chunk.push(SourceMessage::from(TaggedReceivedMessage(
                    self.split_id.clone(),
                    message,
                )));
            }

            yield chunk;
        }
    }
}

#[async_trait]
impl SplitReader for PubsubSplitReader {
    type Properties = PubsubProperties;
    type Split = PubsubSplit;

    async fn new(
        properties: PubsubProperties,
        splits: Vec<PubsubSplit>,
        parser_config: ParserConfig,
        source_ctx: SourceContextRef,
        _columns: Option<Vec<Column>>,
    ) -> Result<Self> {
        ensure!(
            splits.len() == 1,
            "the pubsub reader only supports a single split"
        );
        let split = splits.into_iter().next().unwrap();

        let subscription = properties.subscription_client().await?;

        Ok(Self {
            subscription,
            split_id: split.id(),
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

```

## High-Level Overview

This file (`reader.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 114
- Total characters: 3793
- Identifiers found: 47

### Extracted Identifiers

The following 47 identifiers were extracted from this file:

- `BoxSourceChunkStream`
- `ConnectorError`
- `ConnectorResult`
- `Err`
- `NotFound`
- `ParserConfig`
- `PermissionDenied`
- `Properties`
- `PubsubProperties`
- `PubsubSplit`
- `PubsubSplitReader`
- `RisingWave`
- `SourceContextRef`
- `SourceMessage`
- `Split`
- `SplitId`
- `SplitMetaData`
- `SplitReader`
- `TaggedReceivedMessage`
- `async_trait`
- `clone`
- `code`
- `from`
- `futures_async_stream`
- `google_cloud_pubsub`
- `google_pubsub`
- `into_chunk_stream`
- `into_data_stream`
- `into_iter`
- `into_stream`
- `is_empty`
- `len`
- `new`
- `next`
- `parser_config`
- `pull`
- `pull_result`
- `push`
- `raw_chunk`
- `risingwave_common`
- `source_context`
- `source_ctx`
- `split_id`
- `subscription_client`
- `try_stream`
- `unwrap`
- `with_capacity`

## Code Structure

### Functions/Methods (3 found)

- `into_data_stream()`
- `new()`
- `into_stream()`

### Types/Classes (1 found)

- `PubsubSplitReader`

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

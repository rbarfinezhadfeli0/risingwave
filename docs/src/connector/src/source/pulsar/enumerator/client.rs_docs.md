# Documentation: client.rs

## File Metadata
- **Path:** `src/connector/src/source/pulsar/enumerator/client.rs`
- **Type:** .rs
- **Size:** 3754 characters, 115 lines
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

use anyhow::anyhow;
use async_trait::async_trait;
use itertools::Itertools;
use pulsar::{Pulsar, TokioExecutor};
use risingwave_common::bail;
use serde::{Deserialize, Serialize};

use crate::error::ConnectorResult;
use crate::source::pulsar::PulsarProperties;
use crate::source::pulsar::split::PulsarSplit;
use crate::source::pulsar::topic::{Topic, parse_topic};
use crate::source::{SourceEnumeratorContextRef, SplitEnumerator};

pub struct PulsarSplitEnumerator {
    client: Pulsar<TokioExecutor>,
    topic: Topic,
    start_offset: PulsarEnumeratorOffset,
}

#[derive(Debug, Clone, Eq, PartialEq, Serialize, Deserialize, Hash)]
pub enum PulsarEnumeratorOffset {
    Earliest,
    Latest,
    MessageId(String),
    Timestamp(i64),
}

#[async_trait]
impl SplitEnumerator for PulsarSplitEnumerator {
    type Properties = PulsarProperties;
    type Split = PulsarSplit;

    async fn new(
        properties: PulsarProperties,
        _context: SourceEnumeratorContextRef,
    ) -> ConnectorResult<PulsarSplitEnumerator> {
        let pulsar = properties
            .common
            .build_client(&properties.oauth, &properties.aws_auth_props)
            .await?;
        let topic = properties.common.topic;
        let parsed_topic = parse_topic(&topic)?;

        let mut scan_start_offset = match properties
            .scan_startup_mode
            .map(|s| s.to_lowercase())
            .as_deref()
        {
            Some("earliest") => PulsarEnumeratorOffset::Earliest,
            Some("latest") => PulsarEnumeratorOffset::Latest,
            None => PulsarEnumeratorOffset::Earliest,
            _ => {
                bail!(
                    "properties `startup_mode` only supports earliest and latest or leaving it empty"
                );
            }
        };

        if let Some(s) = properties.time_offset {
            let time_offset = s.parse::<i64>().map_err(|e| anyhow!(e))?;
            scan_start_offset = PulsarEnumeratorOffset::Timestamp(time_offset)
        }

        Ok(PulsarSplitEnumerator {
            client: pulsar,
            topic: parsed_topic,
            start_offset: scan_start_offset,
        })
    }

    async fn list_splits(&mut self) -> ConnectorResult<Vec<PulsarSplit>> {
        let offset = self.start_offset.clone();
        // MessageId is only used when recovering from a State
        assert!(!matches!(offset, PulsarEnumeratorOffset::MessageId(_)));

        let topic_partitions = self
            .client
            .lookup_partitioned_topic_number(&self.topic.to_string())
            .await
            .map_err(|e| anyhow!(e))?;

        let splits = if topic_partitions > 0 {
            // partitioned topic
            (0..topic_partitions as i32)
                .map(|p| PulsarSplit {
                    topic: self.topic.sub_topic(p).unwrap(),
                    start_offset: offset.clone(),
                })
                .collect_vec()
        } else {
            // non partitioned topic
            vec![PulsarSplit {
                topic: self.topic.clone(),
                start_offset: offset.clone(),
            }]
        };

        Ok(splits)
    }
}

```

## High-Level Overview

This file (`client.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 115
- Total characters: 3754
- Identifiers found: 41

### Extracted Identifiers

The following 41 identifiers were extracted from this file:

- `ConnectorResult`
- `MessageId`
- `PartialEq`
- `Properties`
- `PulsarEnumeratorOffset`
- `PulsarProperties`
- `PulsarSplit`
- `PulsarSplitEnumerator`
- `RisingWave`
- `Some`
- `SourceEnumeratorContextRef`
- `Split`
- `SplitEnumerator`
- `Timestamp`
- `TokioExecutor`
- `as_deref`
- `async_trait`
- `aws_auth_props`
- `build_client`
- `clone`
- `collect_vec`
- `derive`
- `list_splits`
- `lookup_partitioned_topic_number`
- `map`
- `map_err`
- `new`
- `parse_topic`
- `parsed_topic`
- `risingwave_common`
- `scan_start_offset`
- `scan_startup_mode`
- `start_offset`
- `startup_mode`
- `sub_topic`
- `time_offset`
- `to_lowercase`
- `to_string`
- `topic`
- `topic_partitions`
- `unwrap`

## Code Structure

### Functions/Methods (2 found)

- `new()`
- `list_splits()`

### Types/Classes (2 found)

- `PulsarSplitEnumerator`
- `PulsarEnumeratorOffset`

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

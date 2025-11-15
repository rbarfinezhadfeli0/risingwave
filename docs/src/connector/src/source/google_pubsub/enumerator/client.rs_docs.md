# Documentation: client.rs

## File Metadata
- **Path:** `src/connector/src/source/google_pubsub/enumerator/client.rs`
- **Type:** .rs
- **Size:** 3345 characters, 100 lines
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

use anyhow::Context;
use async_trait::async_trait;
use chrono::{TimeZone, Utc};
use google_cloud_pubsub::subscription::SeekTo;
use risingwave_common::bail;

use crate::error::ConnectorResult;
use crate::source::SourceEnumeratorContextRef;
use crate::source::base::SplitEnumerator;
use crate::source::google_pubsub::PubsubProperties;
use crate::source::google_pubsub::split::PubsubSplit;

pub struct PubsubSplitEnumerator {
    subscription: String,
    split_count: u32,
}

#[async_trait]
impl SplitEnumerator for PubsubSplitEnumerator {
    type Properties = PubsubProperties;
    type Split = PubsubSplit;

    async fn new(
        properties: Self::Properties,
        _context: SourceEnumeratorContextRef,
    ) -> ConnectorResult<PubsubSplitEnumerator> {
        let split_count = properties.parallelism.unwrap_or(1);
        if split_count < 1 {
            bail!("parallelism must be >= 1");
        };

        if properties.credentials.is_none() && properties.emulator_host.is_none() {
            bail!("credentials must be set if not using the pubsub emulator")
        }

        let sub = properties.subscription_client().await?;
        if !sub
            .exists(None)
            .await
            .context("error checking subscription validity")?
        {
            bail!("subscription {} does not exist", &sub.id())
        }

        let seek_to = match (properties.start_offset, properties.start_snapshot) {
            (None, None) => None,
            (Some(start_offset), None) => {
                let ts = start_offset
                    .parse::<i64>()
                    .context("error parsing start_offset")
                    .map(|nanos| Utc.timestamp_nanos(nanos).into())?;
                Some(SeekTo::Timestamp(ts))
            }
            (None, Some(snapshot)) => Some(SeekTo::Snapshot(snapshot)),
            (Some(_), Some(_)) => {
                bail!("specify at most one of start_offset or start_snapshot")
            }
        };

        if let Some(seek_to) = seek_to {
            sub.seek(seek_to, None)
                .await
                .context("error seeking subscription")?;
        }

        Ok(Self {
            subscription: properties.subscription.to_owned(),
            split_count,
        })
    }

    async fn list_splits(&mut self) -> ConnectorResult<Vec<PubsubSplit>> {
        tracing::debug!("enumerating pubsub splits");
        let splits: Vec<PubsubSplit> = (0..self.split_count)
            .map(|i| PubsubSplit {
                index: i,
                subscription: self.subscription.to_owned(),
                __deprecated_start_offset: None,
                __deprecated_stop_offset: None,
            })
            .collect();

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
- Total lines: 100
- Total characters: 3345
- Identifiers found: 37

### Extracted Identifiers

The following 37 identifiers were extracted from this file:

- `ConnectorResult`
- `Properties`
- `PubsubProperties`
- `PubsubSplit`
- `PubsubSplitEnumerator`
- `RisingWave`
- `SeekTo`
- `Snapshot`
- `Some`
- `SourceEnumeratorContextRef`
- `Split`
- `SplitEnumerator`
- `TimeZone`
- `Timestamp`
- `async_trait`
- `collect`
- `context`
- `emulator_host`
- `exists`
- `google_cloud_pubsub`
- `google_pubsub`
- `into`
- `is_none`
- `list_splits`
- `map`
- `match`
- `new`
- `risingwave_common`
- `seek`
- `seek_to`
- `split_count`
- `start_offset`
- `start_snapshot`
- `subscription_client`
- `timestamp_nanos`
- `to_owned`
- `unwrap_or`

## Code Structure

### Functions/Methods (2 found)

- `new()`
- `list_splits()`

### Types/Classes (1 found)

- `PubsubSplitEnumerator`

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

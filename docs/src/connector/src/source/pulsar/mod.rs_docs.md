# Documentation: mod.rs

## File Metadata
- **Path:** `src/connector/src/source/pulsar/mod.rs`
- **Type:** .rs
- **Size:** 3077 characters, 101 lines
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

pub mod enumerator;
pub mod source;
pub mod split;
pub mod topic;

use std::collections::HashMap;

pub use enumerator::*;
use serde::Deserialize;
use serde_with::serde_as;
pub use split::*;
use with_options::WithOptions;

use self::source::reader::PulsarSplitReader;
use crate::connector_common::{AwsAuthProps, PulsarCommon, PulsarOauthCommon};
use crate::enforce_secret::EnforceSecret;
use crate::error::ConnectorError;
use crate::source::SourceProperties;

pub const PULSAR_CONNECTOR: &str = "pulsar";

impl SourceProperties for PulsarProperties {
    type Split = PulsarSplit;
    type SplitEnumerator = PulsarSplitEnumerator;
    type SplitReader = PulsarSplitReader;

    const SOURCE_NAME: &'static str = PULSAR_CONNECTOR;
}

impl crate::source::UnknownFields for PulsarProperties {
    fn unknown_fields(&self) -> HashMap<String, String> {
        self.unknown_fields.clone()
    }
}

impl EnforceSecret for PulsarProperties {
    fn enforce_secret<'a>(prop_iter: impl Iterator<Item = &'a str>) -> Result<(), ConnectorError> {
        for prop in prop_iter {
            PulsarCommon::enforce_one(prop)?;
        }
        Ok(())
    }
}

#[derive(Clone, Debug, Deserialize, WithOptions)]
#[serde_as]
pub struct PulsarProperties {
    #[serde(rename = "scan.startup.mode", alias = "pulsar.scan.startup.mode")]
    pub scan_startup_mode: Option<String>,

    #[serde(
        rename = "scan.startup.timestamp.millis",
        alias = "pulsar.time.offset",
        alias = "scan.startup.timestamp_millis"
    )]
    pub time_offset: Option<String>,

    #[serde(flatten)]
    pub common: PulsarCommon,

    #[serde(flatten)]
    pub oauth: Option<PulsarOauthCommon>,

    #[serde(flatten)]
    pub aws_auth_props: AwsAuthProps,

    #[serde(rename = "iceberg.enabled")]
    #[serde_as(as = "DisplayFromStr")]
    pub iceberg_loader_enabled: Option<bool>,

    #[serde(rename = "iceberg.bucket", default)]
    pub iceberg_bucket: Option<String>,

    /// Specify a custom consumer group id prefix for the source.
    /// Defaults to `rw-consumer`.
    ///
    /// Notes:
    /// - Each job (materialized view) will have multiple subscriptions and
    ///   contains a generated suffix in the subscription name.
    ///   The subscription name will be `{subscription_name_prefix}-{fragment_id}-{actor_id}`.
    #[serde(rename = "subscription.name.prefix")]
    pub subscription_name_prefix: Option<String>,

    #[serde(flatten)]
    pub unknown_fields: HashMap<String, String>,
}

```

## High-Level Overview

This file (`mod.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 101
- Total characters: 3077
- Identifiers found: 39

### Extracted Identifiers

The following 39 identifiers were extracted from this file:

- `AwsAuthProps`
- `ConnectorError`
- `DisplayFromStr`
- `EnforceSecret`
- `HashMap`
- `PulsarCommon`
- `PulsarOauthCommon`
- `PulsarProperties`
- `PulsarSplit`
- `PulsarSplitEnumerator`
- `PulsarSplitReader`
- `RisingWave`
- `SourceProperties`
- `Split`
- `SplitEnumerator`
- `SplitReader`
- `UnknownFields`
- `WithOptions`
- `actor_id`
- `aws_auth_props`
- `clone`
- `connector_common`
- `derive`
- `enforce_one`
- `enforce_secret`
- `fragment_id`
- `iceberg_bucket`
- `iceberg_loader_enabled`
- `job`
- `prop_iter`
- `scan_startup_mode`
- `serde`
- `serde_as`
- `serde_with`
- `subscription_name_prefix`
- `time_offset`
- `timestamp_millis`
- `unknown_fields`
- `with_options`

## Code Structure

### Functions/Methods (2 found)

- `unknown_fields()`
- `enforce_secret()`

### Types/Classes (1 found)

- `PulsarProperties`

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

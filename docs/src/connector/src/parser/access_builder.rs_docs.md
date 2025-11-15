# Documentation: access_builder.rs

## File Metadata
- **Path:** `src/connector/src/parser/access_builder.rs`
- **Type:** .rs
- **Size:** 3529 characters, 87 lines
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

use super::avro::AvroAccessBuilder;
use super::bytes_parser::BytesAccessBuilder;
use super::simd_json_parser::{DebeziumJsonAccessBuilder, DebeziumMongoJsonAccessBuilder};
use super::unified::AccessImpl;
use super::{
    AvroParserConfig, DebeziumAvroAccessBuilder, EncodingProperties, JsonAccessBuilder,
    ProtobufAccessBuilder, ProtobufParserConfig,
};
use crate::error::ConnectorResult;
use crate::source::SourceMeta;

/// Parses raw bytes into a specific format (avro, json, protobuf, ...), and then builds an [`Access`](risingwave_connector_codec::decoder::Access) from the parsed data.
pub trait AccessBuilder {
    async fn generate_accessor(
        &mut self,
        payload: Vec<u8>,
        source_meta: &SourceMeta,
    ) -> ConnectorResult<AccessImpl<'_>>;
}

#[derive(Debug)]
pub enum AccessBuilderImpl {
    Avro(AvroAccessBuilder),
    Protobuf(ProtobufAccessBuilder),
    Json(JsonAccessBuilder),
    Bytes(BytesAccessBuilder),
    DebeziumAvro(DebeziumAvroAccessBuilder),
    DebeziumJson(DebeziumJsonAccessBuilder),
    DebeziumMongoJson(DebeziumMongoJsonAccessBuilder),
}

impl AccessBuilderImpl {
    pub async fn new_default(config: EncodingProperties) -> ConnectorResult<Self> {
        let accessor = match config {
            EncodingProperties::Avro(_) => {
                let config = AvroParserConfig::new(config).await?;
                AccessBuilderImpl::Avro(AvroAccessBuilder::new(config)?)
            }
            EncodingProperties::Protobuf(_) => {
                let config = ProtobufParserConfig::new(config).await?;
                AccessBuilderImpl::Protobuf(ProtobufAccessBuilder::new(config)?)
            }
            EncodingProperties::Bytes(_) => {
                AccessBuilderImpl::Bytes(BytesAccessBuilder::new(config)?)
            }
            EncodingProperties::Json(config) => {
                AccessBuilderImpl::Json(JsonAccessBuilder::new(config)?)
            }
            _ => unreachable!(),
        };
        Ok(accessor)
    }

    pub async fn generate_accessor(
        &mut self,
        payload: Vec<u8>,
        source_meta: &SourceMeta,
    ) -> ConnectorResult<AccessImpl<'_>> {
        let accessor = match self {
            Self::Avro(builder) => builder.generate_accessor(payload, source_meta).await?,
            Self::Protobuf(builder) => builder.generate_accessor(payload, source_meta).await?,
            Self::Json(builder) => builder.generate_accessor(payload, source_meta).await?,
            Self::Bytes(builder) => builder.generate_accessor(payload, source_meta).await?,
            Self::DebeziumAvro(builder) => builder.generate_accessor(payload, source_meta).await?,
            Self::DebeziumJson(builder) => builder.generate_accessor(payload, source_meta).await?,
            Self::DebeziumMongoJson(builder) => {
                builder.generate_accessor(payload, source_meta).await?
            }
        };
        Ok(accessor)
    }
}

```

## High-Level Overview

This file (`access_builder.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 87
- Total characters: 3529
- Identifiers found: 32

### Extracted Identifiers

The following 32 identifiers were extracted from this file:

- `AccessBuilder`
- `AccessBuilderImpl`
- `AccessImpl`
- `Avro`
- `AvroAccessBuilder`
- `AvroParserConfig`
- `Bytes`
- `BytesAccessBuilder`
- `ConnectorResult`
- `DebeziumAvro`
- `DebeziumAvroAccessBuilder`
- `DebeziumJson`
- `DebeziumJsonAccessBuilder`
- `DebeziumMongoJson`
- `DebeziumMongoJsonAccessBuilder`
- `EncodingProperties`
- `Json`
- `JsonAccessBuilder`
- `Protobuf`
- `ProtobufAccessBuilder`
- `ProtobufParserConfig`
- `RisingWave`
- `SourceMeta`
- `bytes_parser`
- `derive`
- `format`
- `generate_accessor`
- `new`
- `new_default`
- `risingwave_connector_codec`
- `simd_json_parser`
- `source_meta`

## Code Structure

### Functions/Methods (3 found)

- `generate_accessor()`
- `new_default()`
- `generate_accessor()`

### Types/Classes (2 found)

- `AccessBuilder`
- `AccessBuilderImpl`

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

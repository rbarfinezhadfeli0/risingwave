# Documentation: bytes_parser.rs

## File Metadata
- **Path:** `src/connector/src/parser/bytes_parser.rs`
- **Type:** .rs
- **Size:** 3685 characters, 114 lines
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

use risingwave_common::try_match_expand;

use super::unified::AccessImpl;
use super::unified::bytes::BytesAccess;
use super::{AccessBuilder, EncodingProperties};
use crate::error::ConnectorResult;

#[derive(Debug)]
pub struct BytesAccessBuilder {
    column_name: Option<String>,
}

impl AccessBuilder for BytesAccessBuilder {
    #[allow(clippy::unused_async)]
    async fn generate_accessor(
        &mut self,
        payload: Vec<u8>,
        _: &crate::source::SourceMeta,
    ) -> ConnectorResult<AccessImpl<'_>> {
        Ok(AccessImpl::Bytes(BytesAccess::new(
            &self.column_name,
            payload,
        )))
    }
}

impl BytesAccessBuilder {
    pub fn new(encoding_properties: EncodingProperties) -> ConnectorResult<Self> {
        let config = try_match_expand!(encoding_properties, EncodingProperties::Bytes)?;
        Ok(Self {
            column_name: config.column_name,
        })
    }
}

#[cfg(test)]
mod tests {
    use risingwave_common::array::Op;
    use risingwave_common::row::Row;
    use risingwave_common::types::{DataType, ScalarImpl, ToOwnedDatum};

    use crate::parser::plain_parser::PlainParser;
    use crate::parser::{
        BytesProperties, EncodingProperties, ProtocolProperties, SourceColumnDesc,
        SourceStreamChunkBuilder, SpecificParserConfig,
    };
    use crate::source::{SourceContext, SourceCtrlOpts};

    fn get_payload() -> Vec<Vec<u8>> {
        vec![br#"t"#.to_vec(), br#"random"#.to_vec()]
    }

    async fn test_bytes_parser(get_payload: fn() -> Vec<Vec<u8>>) {
        let descs = vec![SourceColumnDesc::simple("id", DataType::Bytea, 0.into())];
        let props = SpecificParserConfig {
            encoding_config: EncodingProperties::Bytes(BytesProperties { column_name: None }),
            protocol_config: ProtocolProperties::Plain,
        };
        let mut parser = PlainParser::new(props, descs.clone(), SourceContext::dummy().into())
            .await
            .unwrap();

        let mut builder = SourceStreamChunkBuilder::new(descs, SourceCtrlOpts::for_test());

        for payload in get_payload() {
            let writer = builder.row_writer();
            parser
                .parse_inner(None, Some(payload), writer)
                .await
                .unwrap();
        }

        builder.finish_current_chunk();
        let chunk = builder.consume_ready_chunks().next().unwrap();
        let mut rows = chunk.rows();
        {
            let (op, row) = rows.next().unwrap();
            assert_eq!(op, Op::Insert);
            assert_eq!(
                row.datum_at(0).to_owned_datum(),
                Some(ScalarImpl::Bytea("t".as_bytes().into()))
            );
        }

        {
            let (op, row) = rows.next().unwrap();
            assert_eq!(op, Op::Insert);
            assert_eq!(
                row.datum_at(0).to_owned_datum(),
                Some(ScalarImpl::Bytea("random".as_bytes().into()))
            );
        }
    }

    #[tokio::test]
    async fn test_bytes_parse_object_top_level() {
        test_bytes_parser(get_payload).await;
    }
}

```

## High-Level Overview

This file (`bytes_parser.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 114
- Total characters: 3685
- Identifiers found: 56

### Extracted Identifiers

The following 56 identifiers were extracted from this file:

- `AccessBuilder`
- `AccessImpl`
- `Bytea`
- `Bytes`
- `BytesAccess`
- `BytesAccessBuilder`
- `BytesProperties`
- `ConnectorResult`
- `DataType`
- `EncodingProperties`
- `PlainParser`
- `ProtocolProperties`
- `RisingWave`
- `ScalarImpl`
- `Some`
- `SourceColumnDesc`
- `SourceContext`
- `SourceCtrlOpts`
- `SourceMeta`
- `SourceStreamChunkBuilder`
- `SpecificParserConfig`
- `ToOwnedDatum`
- `allow`
- `as_bytes`
- `assert_eq`
- `cfg`
- `clone`
- `column_name`
- `consume_ready_chunks`
- `datum_at`
- `derive`
- `dummy`
- `encoding_config`
- `encoding_properties`
- `finish_current_chunk`
- `for_test`
- `generate_accessor`
- `get_payload`
- `into`
- `let`
- `new`
- `next`
- `parse_inner`
- `plain_parser`
- `protocol_config`
- `risingwave_common`
- `row_writer`
- `rows`
- `simple`
- `test_bytes_parse_object_top_level`

_(... and 6 more)_

## Code Structure

### Functions/Methods (5 found)

- `generate_accessor()`
- `new()`
- `get_payload()`
- `test_bytes_parser()`
- `test_bytes_parse_object_top_level()`

### Types/Classes (1 found)

- `BytesAccessBuilder`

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

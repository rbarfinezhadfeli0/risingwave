# Documentation: upsert_parser.rs

## File Metadata
- **Path:** `src/connector/src/parser/upsert_parser.rs`
- **Type:** .rs
- **Size:** 4944 characters, 145 lines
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

use risingwave_common::bail;
use risingwave_pb::plan_common::additional_column::ColumnType as AdditionalColumnType;

use super::bytes_parser::BytesAccessBuilder;
use super::unified::{AccessImpl, ChangeEventOperation};
use super::{
    AccessBuilderImpl, ByteStreamSourceParser, BytesProperties, EncodingProperties,
    SourceStreamChunkRowWriter, SpecificParserConfig,
};
use crate::error::ConnectorResult;
use crate::parser::ParserFormat;
use crate::parser::unified::kv_event::KvEvent;
use crate::source::{SourceColumnDesc, SourceContext, SourceContextRef};

#[derive(Debug)]
pub struct UpsertParser {
    key_builder: AccessBuilderImpl,
    payload_builder: AccessBuilderImpl,
    pub(crate) rw_columns: Vec<SourceColumnDesc>,
    source_ctx: SourceContextRef,
}

async fn build_accessor_builder(config: EncodingProperties) -> ConnectorResult<AccessBuilderImpl> {
    match config {
        EncodingProperties::Json(_)
        | EncodingProperties::Protobuf(_)
        | EncodingProperties::Avro(_) => Ok(AccessBuilderImpl::new_default(config).await?),
        _ => bail!("unsupported encoding for Upsert"),
    }
}

pub fn get_key_column_name(columns: &[SourceColumnDesc]) -> Option<String> {
    columns.iter().find_map(|column| {
        if matches!(
            column.additional_column.column_type,
            Some(AdditionalColumnType::Key(_))
        ) {
            Some(column.name.clone())
        } else {
            None
        }
    })
}

impl UpsertParser {
    pub async fn new(
        props: SpecificParserConfig,
        rw_columns: Vec<SourceColumnDesc>,
        source_ctx: SourceContextRef,
    ) -> ConnectorResult<Self> {
        // check whether columns has Key as AdditionalColumnType, if so, the key accessor should be
        // bytes
        let key_builder = if let Some(key_column_name) = get_key_column_name(&rw_columns) {
            // later: if key column has other type other than bytes, build other accessor.
            // For now, all key columns are bytes
            AccessBuilderImpl::Bytes(BytesAccessBuilder::new(EncodingProperties::Bytes(
                BytesProperties {
                    column_name: Some(key_column_name),
                },
            ))?)
        } else {
            unreachable!("format upsert must have key column")
        };
        let payload_builder = build_accessor_builder(props.encoding_config).await?;
        Ok(Self {
            key_builder,
            payload_builder,
            rw_columns,
            source_ctx,
        })
    }

    pub async fn parse_inner(
        &mut self,
        key: Option<Vec<u8>>,
        payload: Option<Vec<u8>>,
        mut writer: SourceStreamChunkRowWriter<'_>,
    ) -> ConnectorResult<()> {
        let meta = writer.source_meta();
        let mut row_op: KvEvent<AccessImpl<'_>, AccessImpl<'_>> = KvEvent::default();
        if let Some(data) = key {
            row_op.with_key(self.key_builder.generate_accessor(data, meta).await?);
        }
        // Empty payload of kafka is Some(vec![])
        let change_event_op;
        if let Some(data) = payload
            && !data.is_empty()
        {
            row_op.with_value(self.payload_builder.generate_accessor(data, meta).await?);
            change_event_op = ChangeEventOperation::Upsert;
        } else {
            change_event_op = ChangeEventOperation::Delete;
        }

        match change_event_op {
            ChangeEventOperation::Upsert => {
                let f = |column: &SourceColumnDesc| row_op.access_field::<false>(column);
                writer.do_insert(f)?
            }
            ChangeEventOperation::Delete => {
                let f = |column: &SourceColumnDesc| row_op.access_field::<true>(column);
                writer.do_delete(f)?
            }
        }
        Ok(())
    }
}

impl ByteStreamSourceParser for UpsertParser {
    fn columns(&self) -> &[SourceColumnDesc] {
        &self.rw_columns
    }

    fn source_ctx(&self) -> &SourceContext {
        &self.source_ctx
    }

    fn parser_format(&self) -> ParserFormat {
        ParserFormat::Upsert
    }

    async fn parse_one<'a>(
        &'a mut self,
        key: Option<Vec<u8>>,
        payload: Option<Vec<u8>>,
        writer: SourceStreamChunkRowWriter<'a>,
    ) -> ConnectorResult<()> {
        self.parse_inner(key, payload, writer).await
    }
}

```

## High-Level Overview

This file (`upsert_parser.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 145
- Total characters: 4944
- Identifiers found: 64

### Extracted Identifiers

The following 64 identifiers were extracted from this file:

- `AccessBuilderImpl`
- `AccessImpl`
- `AdditionalColumnType`
- `Avro`
- `ByteStreamSourceParser`
- `Bytes`
- `BytesAccessBuilder`
- `BytesProperties`
- `ChangeEventOperation`
- `ColumnType`
- `ConnectorResult`
- `EncodingProperties`
- `Json`
- `Key`
- `KvEvent`
- `ParserFormat`
- `Protobuf`
- `RisingWave`
- `Some`
- `SourceColumnDesc`
- `SourceContext`
- `SourceContextRef`
- `SourceStreamChunkRowWriter`
- `SpecificParserConfig`
- `UpsertParser`
- `access_field`
- `additional_column`
- `build_accessor_builder`
- `bytes_parser`
- `change_event_op`
- `clone`
- `column_name`
- `column_type`
- `columns`
- `default`
- `derive`
- `do_delete`
- `do_insert`
- `encoding_config`
- `find_map`
- `generate_accessor`
- `get_key_column_name`
- `is_empty`
- `iter`
- `key_builder`
- `key_column_name`
- `kv_event`
- `new`
- `new_default`
- `other`

_(... and 14 more)_

## Code Structure

### Functions/Methods (8 found)

- `build_accessor_builder()`
- `get_key_column_name()`
- `new()`
- `parse_inner()`
- `columns()`
- `source_ctx()`
- `parser_format()`
- `parse_one()`

### Types/Classes (1 found)

- `UpsertParser`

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

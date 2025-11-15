# Documentation: message.rs

## File Metadata
- **Path:** `src/connector/src/source/cdc/source/message.rs`
- **Type:** .rs
- **Size:** 3778 characters, 112 lines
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

use risingwave_common::types::{DatumRef, ScalarRefImpl, Timestamptz};
use risingwave_pb::connector_service::{CdcMessage, cdc_message};

use crate::source::SourceMeta;
use crate::source::base::SourceMessage;

#[derive(Clone, Debug)]
pub enum CdcMessageType {
    Unspecified,
    Heartbeat,
    Data,
    TransactionMeta,
    SchemaChange,
}

impl From<cdc_message::CdcMessageType> for CdcMessageType {
    fn from(msg_type: cdc_message::CdcMessageType) -> Self {
        match msg_type {
            cdc_message::CdcMessageType::Data => CdcMessageType::Data,
            cdc_message::CdcMessageType::Heartbeat => CdcMessageType::Heartbeat,
            cdc_message::CdcMessageType::TransactionMeta => CdcMessageType::TransactionMeta,
            cdc_message::CdcMessageType::SchemaChange => CdcMessageType::SchemaChange,
            cdc_message::CdcMessageType::Unspecified => CdcMessageType::Unspecified,
        }
    }
}

#[derive(Debug, Clone)]
pub struct DebeziumCdcMeta {
    db_name_prefix_len: usize,

    pub full_table_name: String,
    // extracted from `payload.source.ts_ms`, the time that the change event was made in the database
    pub source_ts_ms: i64,
    pub msg_type: CdcMessageType,
}

impl DebeziumCdcMeta {
    // These `extract_xxx` methods are used to support the `INCLUDE TIMESTAMP/DATABASE_NAME/TABLE_NAME` feature
    pub fn extract_timestamp(&self) -> DatumRef<'_> {
        Some(ScalarRefImpl::Timestamptz(
            Timestamptz::from_millis(self.source_ts_ms).unwrap(),
        ))
    }

    pub fn extract_database_name(&self) -> DatumRef<'_> {
        Some(ScalarRefImpl::Utf8(
            &self.full_table_name.as_str()[0..self.db_name_prefix_len],
        ))
    }

    pub fn extract_table_name(&self) -> DatumRef<'_> {
        Some(ScalarRefImpl::Utf8(
            &self.full_table_name.as_str()[self.db_name_prefix_len..],
        ))
    }

    pub fn new(
        full_table_name: String,
        source_ts_ms: i64,
        msg_type: cdc_message::CdcMessageType,
    ) -> Self {
        // full_table_name is in the format of `database_name.table_name`
        let db_name_prefix_len = full_table_name.as_str().find('.').unwrap_or(0);
        Self {
            db_name_prefix_len,
            full_table_name,
            source_ts_ms,
            msg_type: msg_type.into(),
        }
    }
}

impl From<CdcMessage> for SourceMessage {
    fn from(message: CdcMessage) -> Self {
        let msg_type = message.get_msg_type().expect("invalid message type");
        SourceMessage {
            key: if message.key.is_empty() {
                None // only data message has key
            } else {
                Some(message.key.as_bytes().to_vec())
            },
            payload: if message.payload.is_empty() {
                None // heartbeat message
            } else {
                Some(message.payload.as_bytes().to_vec())
            },
            offset: message.offset,
            split_id: message.partition.into(),
            meta: SourceMeta::DebeziumCdc(DebeziumCdcMeta::new(
                message.full_table_name,
                message.source_ts_ms,
                msg_type,
            )),
        }
    }
}

```

## High-Level Overview

This file (`message.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 112
- Total characters: 3778
- Identifiers found: 44

### Extracted Identifiers

The following 44 identifiers were extracted from this file:

- `CdcMessage`
- `CdcMessageType`
- `DatumRef`
- `DebeziumCdc`
- `DebeziumCdcMeta`
- `RisingWave`
- `ScalarRefImpl`
- `SchemaChange`
- `Some`
- `SourceMessage`
- `SourceMeta`
- `Timestamptz`
- `TransactionMeta`
- `Utf8`
- `as_bytes`
- `as_str`
- `cdc_message`
- `connector_service`
- `database_name`
- `db_name_prefix_len`
- `derive`
- `expect`
- `extract_database_name`
- `extract_table_name`
- `extract_timestamp`
- `extract_xxx`
- `find`
- `from`
- `from_millis`
- `full_table_name`
- `get_msg_type`
- `into`
- `is_empty`
- `msg_type`
- `new`
- `risingwave_common`
- `risingwave_pb`
- `source_ts_ms`
- `split_id`
- `table_name`
- `to_vec`
- `ts_ms`
- `unwrap`
- `unwrap_or`

## Code Structure

### Functions/Methods (6 found)

- `from()`
- `extract_timestamp()`
- `extract_database_name()`
- `extract_table_name()`
- `new()`
- `from()`

### Types/Classes (2 found)

- `CdcMessageType`
- `DebeziumCdcMeta`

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

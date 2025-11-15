# Documentation: message.rs

## File Metadata
- **Path:** `src/connector/src/source/kafka/source/message.rs`
- **Type:** .rs
- **Size:** 3913 characters, 111 lines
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

use std::borrow::Cow;

use itertools::Itertools;
use rdkafka::message::{BorrowedMessage, Headers, OwnedHeaders};
use rdkafka::{Message, Timestamp};
use risingwave_common::types::{
    Datum, DatumCow, DatumRef, ListValue, ScalarImpl, ScalarRefImpl, StructValue,
};
use risingwave_pb::data::DataType as PbDataType;
use risingwave_pb::data::data_type::TypeName as PbTypeName;

use crate::parser::additional_columns::get_kafka_header_item_datatype;
use crate::source::SourceMeta;
use crate::source::base::SourceMessage;

#[derive(Debug, Clone)]
pub struct KafkaMeta {
    pub timestamp: Timestamp,
    pub headers: Option<OwnedHeaders>,
}

impl KafkaMeta {
    pub fn extract_timestamp(&self) -> DatumRef<'_> {
        Some(
            risingwave_common::types::Timestamptz::from_millis(self.timestamp.to_millis()?)?.into(),
        )
    }

    pub fn extract_header_inner<'a>(
        &'a self,
        inner_field: &str,
        data_type: Option<&PbDataType>,
    ) -> Option<DatumCow<'a>> {
        let target_value = self.headers.as_ref().iter().find_map(|headers| {
            headers
                .iter()
                .find(|header| header.key == inner_field)
                .map(|header| header.value)
        })?; // if not found the specified column, return None

        let Some(target_value) = target_value else {
            return Some(Datum::None.into());
        };

        let datum = if let Some(data_type) = data_type
            && data_type.type_name == PbTypeName::Varchar as i32
        {
            match String::from_utf8_lossy(target_value) {
                Cow::Borrowed(str) => Some(ScalarRefImpl::Utf8(str)).into(),
                Cow::Owned(string) => Some(ScalarImpl::Utf8(string.into())).into(),
            }
        } else {
            Some(ScalarRefImpl::Bytea(target_value)).into()
        };

        Some(datum)
    }

    pub fn extract_headers(&self) -> Option<Datum> {
        self.headers.as_ref().map(|headers| {
            let header_item: Vec<Datum> = headers
                .iter()
                .map(|header| {
                    Some(ScalarImpl::Struct(StructValue::new(vec![
                        Some(ScalarImpl::Utf8(header.key.to_owned().into())),
                        header.value.map(|byte| ScalarImpl::Bytea(byte.into())),
                    ])))
                })
                .collect_vec();
            Some(ScalarImpl::List(ListValue::from_datum_iter(
                &get_kafka_header_item_datatype(),
                header_item,
            )))
        })
    }
}

impl SourceMessage {
    pub fn from_kafka_message(message: &BorrowedMessage<'_>, require_header: bool) -> Self {
        SourceMessage {
            // TODO(TaoWu): Possible performance improvement: avoid memory copying here.
            key: message.key().map(|p| p.to_vec()),
            payload: message.payload().map(|p| p.to_vec()),
            offset: message.offset().to_string(),
            split_id: message.partition().to_string().into(),
            meta: SourceMeta::Kafka(KafkaMeta {
                timestamp: message.timestamp(),
                headers: if require_header {
                    message.headers().map(|headers| headers.detach())
                } else {
                    None
                },
            }),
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
- Total lines: 111
- Total characters: 3913
- Identifiers found: 64

### Extracted Identifiers

The following 64 identifiers were extracted from this file:

- `Borrowed`
- `BorrowedMessage`
- `Bytea`
- `DataType`
- `DatumCow`
- `DatumRef`
- `Kafka`
- `KafkaMeta`
- `List`
- `ListValue`
- `Owned`
- `OwnedHeaders`
- `PbDataType`
- `PbTypeName`
- `RisingWave`
- `ScalarImpl`
- `ScalarRefImpl`
- `Some`
- `SourceMessage`
- `SourceMeta`
- `Struct`
- `StructValue`
- `TODO`
- `TaoWu`
- `TypeName`
- `Utf8`
- `additional_columns`
- `as_ref`
- `collect_vec`
- `data_type`
- `derive`
- `detach`
- `extract_header_inner`
- `extract_headers`
- `extract_timestamp`
- `find`
- `find_map`
- `from_datum_iter`
- `from_kafka_message`
- `from_millis`
- `from_utf8_lossy`
- `get_kafka_header_item_datatype`
- `header_item`
- `headers`
- `inner_field`
- `into`
- `iter`
- `key`
- `map`
- `new`

_(... and 14 more)_

## Code Structure

### Functions/Methods (4 found)

- `extract_timestamp()`
- `extract_header_inner()`
- `extract_headers()`
- `from_kafka_message()`

### Types/Classes (1 found)

- `KafkaMeta`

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

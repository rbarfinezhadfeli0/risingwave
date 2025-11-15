# Documentation: trivial.rs

## File Metadata
- **Path:** `src/connector/src/sink/trivial.rs`
- **Type:** .rs
- **Size:** 3412 characters, 107 lines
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

use std::marker::PhantomData;

use async_trait::async_trait;
use phf::{Set, phf_set};
use risingwave_common::session_config::sink_decouple::SinkDecouple;

use crate::enforce_secret::EnforceSecret;
use crate::sink::log_store::{LogStoreReadItem, TruncateOffset};
use crate::sink::{
    DummySinkCommitCoordinator, LogSinker, Result, Sink, SinkError, SinkLogReader, SinkParam,
    SinkWriterParam,
};

pub const BLACKHOLE_SINK: &str = "blackhole";
pub const TABLE_SINK: &str = "table";

pub trait TrivialSinkName: Send + 'static {
    const SINK_NAME: &'static str;
}

#[derive(Debug)]
pub struct BlackHoleSinkName;

impl TrivialSinkName for BlackHoleSinkName {
    const SINK_NAME: &'static str = BLACKHOLE_SINK;
}

pub type BlackHoleSink = TrivialSink<BlackHoleSinkName>;

#[derive(Debug)]
pub struct TableSinkName;

impl TrivialSinkName for TableSinkName {
    const SINK_NAME: &'static str = TABLE_SINK;
}

pub type TableSink = TrivialSink<TableSinkName>;

#[derive(Debug)]
pub struct TrivialSink<T: TrivialSinkName>(PhantomData<T>);

impl<T: TrivialSinkName> EnforceSecret for TrivialSink<T> {
    const ENFORCE_SECRET_PROPERTIES: Set<&'static str> = phf_set! {};
}

impl<T: TrivialSinkName> TryFrom<SinkParam> for TrivialSink<T> {
    type Error = SinkError;

    fn try_from(_value: SinkParam) -> std::result::Result<Self, Self::Error> {
        Ok(Self(PhantomData))
    }
}

impl<T: TrivialSinkName> Sink for TrivialSink<T> {
    type Coordinator = DummySinkCommitCoordinator;
    type LogSinker = Self;

    const SINK_NAME: &'static str = T::SINK_NAME;

    /// Enable sink decoupling for sink-into-table.
    /// Disable sink decoupling for blackhole sink. It introduces overhead without any benefit
    fn is_sink_decouple(user_specified: &SinkDecouple) -> Result<bool> {
        // TODO(kwannoel): also enable by default, once it's shown to be stable
        Ok(T::SINK_NAME == TABLE_SINK && matches!(user_specified, SinkDecouple::Enable))
    }

    async fn new_log_sinker(&self, _writer_env: SinkWriterParam) -> Result<Self::LogSinker> {
        Ok(Self(PhantomData))
    }

    async fn validate(&self) -> Result<()> {
        Ok(())
    }
}

#[async_trait]
impl<T: TrivialSinkName> LogSinker for TrivialSink<T> {
    async fn consume_log_and_sink(self, mut log_reader: impl SinkLogReader) -> Result<!> {
        log_reader.start_from(None).await?;
        loop {
            let (epoch, item) = log_reader.next_item().await?;
            match item {
                LogStoreReadItem::StreamChunk { chunk_id, .. } => {
                    log_reader.truncate(TruncateOffset::Chunk { epoch, chunk_id })?;
                }
                LogStoreReadItem::Barrier { .. } => {
                    log_reader.truncate(TruncateOffset::Barrier { epoch })?;
                }
            }
        }
    }
}

```

## High-Level Overview

This file (`trivial.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 107
- Total characters: 3412
- Identifiers found: 44

### Extracted Identifiers

The following 44 identifiers were extracted from this file:

- `BlackHoleSink`
- `BlackHoleSinkName`
- `Coordinator`
- `DummySinkCommitCoordinator`
- `EnforceSecret`
- `Error`
- `LogSinker`
- `LogStoreReadItem`
- `PhantomData`
- `RisingWave`
- `Self`
- `SinkDecouple`
- `SinkError`
- `SinkLogReader`
- `SinkParam`
- `SinkWriterParam`
- `StreamChunk`
- `TODO`
- `TableSink`
- `TableSinkName`
- `TrivialSink`
- `TrivialSinkName`
- `TruncateOffset`
- `TryFrom`
- `async_trait`
- `chunk_id`
- `consume_log_and_sink`
- `derive`
- `enforce_secret`
- `is_sink_decouple`
- `let`
- `log_reader`
- `log_store`
- `new_log_sinker`
- `next_item`
- `phf_set`
- `risingwave_common`
- `session_config`
- `sink_decouple`
- `start_from`
- `truncate`
- `try_from`
- `user_specified`
- `validate`

## Code Structure

### Functions/Methods (5 found)

- `try_from()`
- `is_sink_decouple()`
- `new_log_sinker()`
- `validate()`
- `consume_log_and_sink()`

### Types/Classes (4 found)

- `TrivialSinkName`
- `BlackHoleSinkName`
- `TableSinkName`
- `TrivialSink`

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

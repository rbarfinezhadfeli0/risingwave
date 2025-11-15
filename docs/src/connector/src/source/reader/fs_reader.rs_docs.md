# Documentation: fs_reader.rs

## File Metadata
- **Path:** `src/connector/src/source/reader/fs_reader.rs`
- **Type:** .rs
- **Size:** 3317 characters, 108 lines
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

#![deprecated = "will be replaced by new fs source (list + fetch)"]

use std::sync::Arc;

use anyhow::Context;
use futures::StreamExt;
use futures::stream::pending;
use risingwave_common::catalog::ColumnId;

use crate::WithOptionsSecResolved;
use crate::error::ConnectorResult;
use crate::parser::{CommonParserConfig, ParserConfig, SpecificParserConfig};
use crate::source::{
    BoxSourceChunkStream, ConnectorProperties, ConnectorState, SourceColumnDesc, SourceContext,
};

#[derive(Clone, Debug)]
pub struct LegacyFsSourceReader {
    pub config: ConnectorProperties,
    pub columns: Vec<SourceColumnDesc>,
    pub properties: WithOptionsSecResolved,
    pub parser_config: SpecificParserConfig,
}

impl LegacyFsSourceReader {
    pub fn new(
        properties: WithOptionsSecResolved,
        columns: Vec<SourceColumnDesc>,
        parser_config: SpecificParserConfig,
    ) -> ConnectorResult<Self> {
        // Store the connector node address to properties for later use.
        let config = ConnectorProperties::extract(properties.clone(), false)?;

        Ok(Self {
            config,
            columns,
            properties,
            parser_config,
        })
    }

    fn get_target_columns(
        &self,
        column_ids: Vec<ColumnId>,
    ) -> ConnectorResult<Vec<SourceColumnDesc>> {
        column_ids
            .iter()
            .map(|id| {
                self.columns
                    .iter()
                    .find(|c| c.column_id == *id)
                    .with_context(|| {
                        format!("Failed to find column id: {} in source: {:?}", id, self)
                    })
                    .cloned()
            })
            .try_collect()
            .map_err(Into::into)
    }

    pub async fn to_stream(
        &self,
        state: ConnectorState,
        column_ids: Vec<ColumnId>,
        source_ctx: Arc<SourceContext>,
    ) -> ConnectorResult<BoxSourceChunkStream> {
        let config = self.config.clone();
        let columns = self.get_target_columns(column_ids)?;

        let parser_config = ParserConfig {
            specific: self.parser_config.clone(),
            common: CommonParserConfig {
                rw_columns: columns,
            },
        };
        let stream = match state {
            None => pending().boxed(),
            Some(splits) => {
                config
                    .create_split_reader(
                        splits,
                        parser_config,
                        source_ctx,
                        None,
                        Default::default(),
                    )
                    .await?
                    .0
            }
        };
        Ok(stream)
    }
}

```

## High-Level Overview

This file (`fs_reader.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 108
- Total characters: 3317
- Identifiers found: 39

### Extracted Identifiers

The following 39 identifiers were extracted from this file:

- `BoxSourceChunkStream`
- `ColumnId`
- `CommonParserConfig`
- `ConnectorProperties`
- `ConnectorResult`
- `ConnectorState`
- `LegacyFsSourceReader`
- `ParserConfig`
- `RisingWave`
- `Some`
- `SourceColumnDesc`
- `SourceContext`
- `SpecificParserConfig`
- `StreamExt`
- `WithOptionsSecResolved`
- `boxed`
- `clone`
- `cloned`
- `column_id`
- `column_ids`
- `create_split_reader`
- `default`
- `derive`
- `extract`
- `find`
- `get_target_columns`
- `iter`
- `map`
- `map_err`
- `new`
- `parser_config`
- `pending`
- `risingwave_common`
- `rw_columns`
- `source`
- `source_ctx`
- `to_stream`
- `try_collect`
- `with_context`

## Code Structure

### Functions/Methods (3 found)

- `new()`
- `get_target_columns()`
- `to_stream()`

### Types/Classes (1 found)

- `LegacyFsSourceReader`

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

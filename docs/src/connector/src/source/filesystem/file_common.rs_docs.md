# Documentation: file_common.rs

## File Metadata
- **Path:** `src/connector/src/source/filesystem/file_common.rs`
- **Type:** .rs
- **Size:** 3111 characters, 106 lines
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
use std::fmt::Debug;
use std::hash::Hash;
use std::marker::PhantomData;

use aws_sdk_s3::types::Object;
use risingwave_common::types::{JsonbVal, Timestamptz};
use serde::{Deserialize, Serialize};
use strum::Display;

use super::opendal_source::OpendalSource;
use crate::error::ConnectorResult;
use crate::source::{SplitId, SplitMetaData};

///  [`OpendalFsSplit`] Describes a file or a split of a file. A file is a generic concept,
/// and can be a local file, a distributed file system, or am object in S3 bucket.
#[derive(Debug, Clone, Eq, PartialEq, Hash, Serialize, Deserialize)]
pub struct OpendalFsSplit<Src: OpendalSource> {
    pub name: String,
    pub offset: usize,
    // For Parquet encoding, the `size` represents the number of rows, while for other encodings, the `size` denotes the file size.
    pub size: usize,
    _marker: PhantomData<Src>,
}

impl<Src: OpendalSource> From<&Object> for OpendalFsSplit<Src> {
    fn from(value: &Object) -> Self {
        Self {
            name: value.key().unwrap().to_owned(),
            offset: 0,
            size: value.size().unwrap_or_default() as usize,
            _marker: PhantomData,
        }
    }
}

impl<Src: OpendalSource> SplitMetaData for OpendalFsSplit<Src> {
    fn id(&self) -> SplitId {
        self.name.as_str().into()
    }

    fn restore_from_json(value: JsonbVal) -> ConnectorResult<Self> {
        serde_json::from_value(value.take()).map_err(Into::into)
    }

    fn encode_to_json(&self) -> JsonbVal {
        serde_json::to_value(self.clone()).unwrap().into()
    }

    fn update_offset(&mut self, last_seen_offset: String) -> ConnectorResult<()> {
        let offset = last_seen_offset.parse().unwrap();
        self.offset = offset;
        Ok(())
    }
}

impl<Src: OpendalSource> OpendalFsSplit<Src> {
    pub fn new(name: String, start: usize, size: usize) -> Self {
        Self {
            name,
            offset: start,
            size,
            _marker: PhantomData,
        }
    }

    pub fn empty_split() -> Self {
        Self {
            name: "empty_split".to_owned(),
            offset: 0,
            size: 0,
            _marker: PhantomData,
        }
    }
}

#[derive(Clone, Debug)]
pub struct FsPageItem {
    pub name: String,
    pub size: i64,
    pub timestamp: Timestamptz,
}

pub type FsPage = Vec<FsPageItem>;

#[derive(Debug, Default, Clone, PartialEq, Display, Deserialize)]
pub enum CompressionFormat {
    #[default]
    None,

    #[serde(rename = "gzip", alias = "gz")]
    Gzip,
}

```

## High-Level Overview

This file (`file_common.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 106
- Total characters: 3111
- Identifiers found: 37

### Extracted Identifiers

The following 37 identifiers were extracted from this file:

- `CompressionFormat`
- `ConnectorResult`
- `FsPage`
- `FsPageItem`
- `JsonbVal`
- `OpendalFsSplit`
- `OpendalSource`
- `PartialEq`
- `PhantomData`
- `RisingWave`
- `SplitId`
- `SplitMetaData`
- `as_str`
- `clone`
- `derive`
- `empty_split`
- `encode_to_json`
- `from`
- `from_value`
- `into`
- `key`
- `last_seen_offset`
- `map_err`
- `new`
- `opendal_source`
- `parse`
- `restore_from_json`
- `risingwave_common`
- `serde`
- `serde_json`
- `size`
- `take`
- `to_owned`
- `to_value`
- `unwrap`
- `unwrap_or_default`
- `update_offset`

## Code Structure

### Functions/Methods (7 found)

- `from()`
- `id()`
- `restore_from_json()`
- `encode_to_json()`
- `update_offset()`
- `new()`
- `empty_split()`

### Types/Classes (3 found)

- `OpendalFsSplit`
- `FsPageItem`
- `CompressionFormat`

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

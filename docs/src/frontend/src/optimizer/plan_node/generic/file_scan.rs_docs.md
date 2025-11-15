# Documentation: file_scan.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/generic/file_scan.rs`
- **Type:** .rs
- **Size:** 6384 characters, 234 lines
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

use educe::Educe;
use risingwave_common::catalog::{ColumnDesc, ColumnId, Schema};

use super::GenericPlanNode;
use crate::optimizer::optimizer_context::OptimizerContextRef;
use crate::optimizer::property::FunctionalDependencySet;

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub enum FileFormat {
    Parquet,
}

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub enum StorageType {
    S3,
    Gcs,
    Azblob,
}

#[allow(clippy::enum_variant_names)]
#[derive(Debug, Clone, Educe)]
#[educe(PartialEq, Eq, Hash)]
pub enum FileScanBackend {
    FileScan(FileScan),
    GcsFileScan(GcsFileScan),
    AzblobFileScan(AzblobFileScan),
}

#[derive(Debug, Clone, Educe)]
#[educe(PartialEq, Eq, Hash)]
pub struct GcsFileScan {
    pub schema: Schema,
    pub file_format: FileFormat,
    pub storage_type: StorageType,
    pub credential: String,
    pub file_location: Vec<String>,

    #[educe(PartialEq(ignore))]
    #[educe(Hash(ignore))]
    pub ctx: OptimizerContextRef,
}

impl GenericPlanNode for GcsFileScan {
    fn schema(&self) -> Schema {
        self.schema.clone()
    }

    fn stream_key(&self) -> Option<Vec<usize>> {
        None
    }

    fn ctx(&self) -> OptimizerContextRef {
        self.ctx.clone()
    }

    fn functional_dependency(&self) -> FunctionalDependencySet {
        FunctionalDependencySet::new(self.schema.len())
    }
}

#[derive(Debug, Clone, Educe)]
#[educe(PartialEq, Eq, Hash)]
pub struct AzblobFileScan {
    pub schema: Schema,
    pub file_format: FileFormat,
    pub storage_type: StorageType,
    pub account_name: String,
    pub account_key: String,
    pub endpoint: String,
    pub file_location: Vec<String>,

    #[educe(PartialEq(ignore))]
    #[educe(Hash(ignore))]
    pub ctx: OptimizerContextRef,
}

impl GenericPlanNode for AzblobFileScan {
    fn schema(&self) -> Schema {
        self.schema.clone()
    }

    fn stream_key(&self) -> Option<Vec<usize>> {
        None
    }

    fn ctx(&self) -> OptimizerContextRef {
        self.ctx.clone()
    }

    fn functional_dependency(&self) -> FunctionalDependencySet {
        FunctionalDependencySet::new(self.schema.len())
    }
}

impl FileScan {
    pub fn columns(&self) -> Vec<ColumnDesc> {
        self.schema
            .fields
            .iter()
            .enumerate()
            .map(|(i, f)| {
                ColumnDesc::named(f.name.clone(), ColumnId::new(i as i32), f.data_type.clone())
            })
            .collect()
    }
}
#[derive(Debug, Clone, Educe)]
#[educe(PartialEq, Eq, Hash)]
pub struct FileScan {
    pub schema: Schema,
    pub file_format: FileFormat,
    pub storage_type: StorageType,
    pub s3_region: String,
    pub s3_access_key: String,
    pub s3_secret_key: String,
    pub file_location: Vec<String>,
    pub s3_endpoint: String,

    #[educe(PartialEq(ignore))]
    #[educe(Hash(ignore))]
    pub ctx: OptimizerContextRef,
}

impl GenericPlanNode for FileScan {
    fn schema(&self) -> Schema {
        self.schema.clone()
    }

    fn stream_key(&self) -> Option<Vec<usize>> {
        None
    }

    fn ctx(&self) -> OptimizerContextRef {
        self.ctx.clone()
    }

    fn functional_dependency(&self) -> FunctionalDependencySet {
        FunctionalDependencySet::new(self.schema.len())
    }
}

impl GcsFileScan {
    pub fn columns(&self) -> Vec<ColumnDesc> {
        self.schema
            .fields
            .iter()
            .enumerate()
            .map(|(i, f)| {
                ColumnDesc::named(f.name.clone(), ColumnId::new(i as i32), f.data_type.clone())
            })
            .collect()
    }
}

impl AzblobFileScan {
    pub fn columns(&self) -> Vec<ColumnDesc> {
        self.schema
            .fields
            .iter()
            .enumerate()
            .map(|(i, f)| {
                ColumnDesc::named(f.name.clone(), ColumnId::new(i as i32), f.data_type.clone())
            })
            .collect()
    }
}

impl GenericPlanNode for FileScanBackend {
    fn schema(&self) -> Schema {
        match self {
            FileScanBackend::FileScan(file_scan) => file_scan.schema(),
            FileScanBackend::GcsFileScan(gcs_file_scan) => gcs_file_scan.schema(),

            FileScanBackend::AzblobFileScan(azblob_file_scan) => azblob_file_scan.schema(),
        }
    }

    fn stream_key(&self) -> Option<Vec<usize>> {
        match self {
            FileScanBackend::FileScan(file_scan) => file_scan.stream_key(),
            FileScanBackend::GcsFileScan(gcs_file_scan) => gcs_file_scan.stream_key(),

            FileScanBackend::AzblobFileScan(azblob_file_scan) => azblob_file_scan.stream_key(),
        }
    }

    fn ctx(&self) -> OptimizerContextRef {
        match self {
            FileScanBackend::FileScan(file_scan) => file_scan.ctx(),
            FileScanBackend::GcsFileScan(gcs_file_scan) => gcs_file_scan.ctx(),

            FileScanBackend::AzblobFileScan(azblob_file_scan) => azblob_file_scan.ctx(),
        }
    }

    fn functional_dependency(&self) -> FunctionalDependencySet {
        match self {
            FileScanBackend::FileScan(file_scan) => file_scan.functional_dependency(),
            FileScanBackend::GcsFileScan(gcs_file_scan) => gcs_file_scan.functional_dependency(),

            FileScanBackend::AzblobFileScan(azblob_file_scan) => {
                azblob_file_scan.functional_dependency()
            }
        }
    }
}

impl FileScanBackend {
    pub fn file_location(&self) -> Vec<String> {
        match self {
            FileScanBackend::FileScan(file_scan) => file_scan.file_location.clone(),
            FileScanBackend::GcsFileScan(gcs_file_scan) => gcs_file_scan.file_location.clone(),

            FileScanBackend::AzblobFileScan(azblob_file_scan) => {
                azblob_file_scan.file_location.clone()
            }
        }
    }
}

```

## High-Level Overview

This file (`file_scan.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 234
- Total characters: 6384
- Identifiers found: 42

### Extracted Identifiers

The following 42 identifiers were extracted from this file:

- `AzblobFileScan`
- `ColumnDesc`
- `ColumnId`
- `FileFormat`
- `FileScan`
- `FileScanBackend`
- `FunctionalDependencySet`
- `GcsFileScan`
- `GenericPlanNode`
- `Hash`
- `OptimizerContextRef`
- `PartialEq`
- `RisingWave`
- `StorageType`
- `account_key`
- `account_name`
- `allow`
- `azblob_file_scan`
- `clone`
- `collect`
- `columns`
- `ctx`
- `data_type`
- `derive`
- `educe`
- `enum_variant_names`
- `enumerate`
- `file_format`
- `file_location`
- `file_scan`
- `functional_dependency`
- `gcs_file_scan`
- `iter`
- `len`
- `map`
- `named`
- `new`
- `optimizer_context`
- `risingwave_common`
- `schema`
- `storage_type`
- `stream_key`

## Code Structure

### Functions/Methods (20 found)

- `schema()`
- `stream_key()`
- `ctx()`
- `functional_dependency()`
- `schema()`
- `stream_key()`
- `ctx()`
- `functional_dependency()`
- `columns()`
- `schema()`
- `stream_key()`
- `ctx()`
- `functional_dependency()`
- `columns()`
- `columns()`
- `schema()`
- `stream_key()`
- `ctx()`
- `functional_dependency()`
- `file_location()`

### Types/Classes (6 found)

- `FileFormat`
- `StorageType`
- `FileScanBackend`
- `GcsFileScan`
- `AzblobFileScan`
- `FileScan`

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

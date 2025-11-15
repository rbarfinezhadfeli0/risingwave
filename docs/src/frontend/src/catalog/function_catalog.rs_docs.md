# Documentation: function_catalog.rs

## File Metadata
- **Path:** `src/frontend/src/catalog/function_catalog.rs`
- **Type:** .rs
- **Size:** 3758 characters, 109 lines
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

use enum_as_inner::EnumAsInner;
use parse_display::Display;
use risingwave_common::catalog::FunctionId;
use risingwave_common::types::DataType;
use risingwave_pb::catalog::PbFunction;
use risingwave_pb::catalog::function::PbKind;
use risingwave_pb::expr::{PbUdfExprVersion, PbUserDefinedFunctionMetadata};

use crate::catalog::OwnedByUserCatalog;

#[derive(Clone, PartialEq, Eq, Hash, Debug)]
pub struct FunctionCatalog {
    pub id: FunctionId,
    pub name: String,
    pub owner: u32,
    pub kind: FunctionKind,
    pub arg_names: Vec<String>,
    pub arg_types: Vec<DataType>,
    pub return_type: DataType,
    pub language: String,
    pub runtime: Option<String>,
    pub name_in_runtime: Option<String>,
    pub body: Option<String>,
    pub link: Option<String>,
    pub compressed_binary: Option<Vec<u8>>,
    pub always_retry_on_network_error: bool,
    pub is_async: Option<bool>,
    pub is_batched: Option<bool>,
}

#[derive(Clone, Display, PartialEq, Eq, Hash, Debug, EnumAsInner)]
#[display(style = "UPPERCASE")]
pub enum FunctionKind {
    Scalar,
    Table,
    Aggregate,
}

impl From<&PbKind> for FunctionKind {
    fn from(prost: &PbKind) -> Self {
        use risingwave_pb::catalog::function::*;
        match prost {
            Kind::Scalar(ScalarFunction {}) => Self::Scalar,
            Kind::Table(TableFunction {}) => Self::Table,
            Kind::Aggregate(AggregateFunction {}) => Self::Aggregate,
        }
    }
}

impl From<&PbFunction> for FunctionCatalog {
    fn from(prost: &PbFunction) -> Self {
        FunctionCatalog {
            id: prost.id.into(),
            name: prost.name.clone(),
            owner: prost.owner,
            kind: prost.kind.as_ref().unwrap().into(),
            arg_names: prost.arg_names.clone(),
            arg_types: prost.arg_types.iter().map(|arg| arg.into()).collect(),
            return_type: prost.return_type.as_ref().expect("no return type").into(),
            language: prost.language.clone(),
            runtime: prost.runtime.clone(),
            name_in_runtime: prost.name_in_runtime.clone(),
            body: prost.body.clone(),
            link: prost.link.clone(),
            compressed_binary: prost.compressed_binary.clone(),
            always_retry_on_network_error: prost.always_retry_on_network_error,
            is_async: prost.is_async,
            is_batched: prost.is_batched,
        }
    }
}

impl From<&FunctionCatalog> for PbUserDefinedFunctionMetadata {
    fn from(c: &FunctionCatalog) -> Self {
        PbUserDefinedFunctionMetadata {
            arg_names: c.arg_names.clone(),
            arg_types: c.arg_types.iter().map(|t| t.to_protobuf()).collect(),
            return_type: Some(c.return_type.to_protobuf()),
            language: c.language.clone(),
            runtime: c.runtime.clone(),
            link: c.link.clone(),
            identifier: c.name_in_runtime.clone(),
            body: c.body.clone(),
            compressed_binary: c.compressed_binary.clone(),
            version: PbUdfExprVersion::LATEST as _,
        }
    }
}

impl OwnedByUserCatalog for FunctionCatalog {
    fn owner(&self) -> u32 {
        self.owner
    }
}

```

## High-Level Overview

This file (`function_catalog.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 109
- Total characters: 3758
- Identifiers found: 44

### Extracted Identifiers

The following 44 identifiers were extracted from this file:

- `Aggregate`
- `AggregateFunction`
- `DataType`
- `EnumAsInner`
- `FunctionCatalog`
- `FunctionId`
- `FunctionKind`
- `OwnedByUserCatalog`
- `PartialEq`
- `PbFunction`
- `PbKind`
- `PbUdfExprVersion`
- `PbUserDefinedFunctionMetadata`
- `RisingWave`
- `Scalar`
- `ScalarFunction`
- `Some`
- `Table`
- `TableFunction`
- `always_retry_on_network_error`
- `arg_names`
- `arg_types`
- `as_ref`
- `clone`
- `collect`
- `compressed_binary`
- `derive`
- `display`
- `enum_as_inner`
- `expect`
- `from`
- `into`
- `is_async`
- `is_batched`
- `iter`
- `map`
- `name_in_runtime`
- `owner`
- `parse_display`
- `return_type`
- `risingwave_common`
- `risingwave_pb`
- `to_protobuf`
- `unwrap`

## Code Structure

### Functions/Methods (4 found)

- `from()`
- `from()`
- `from()`
- `owner()`

### Types/Classes (2 found)

- `FunctionCatalog`
- `FunctionKind`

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

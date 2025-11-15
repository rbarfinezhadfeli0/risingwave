# Documentation: user_defined_function.rs

## File Metadata
- **Path:** `src/frontend/src/expr/user_defined_function.rs`
- **Type:** .rs
- **Size:** 4590 characters, 129 lines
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

use std::sync::Arc;

use itertools::Itertools;
use risingwave_common::catalog::{FunctionId, Schema};
use risingwave_common::types::DataType;

use super::{Expr, ExprDisplay, ExprImpl};
use crate::catalog::function_catalog::{FunctionCatalog, FunctionKind};

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct UserDefinedFunction {
    pub args: Vec<ExprImpl>,
    pub catalog: Arc<FunctionCatalog>,
}

impl UserDefinedFunction {
    pub fn new(catalog: Arc<FunctionCatalog>, args: Vec<ExprImpl>) -> Self {
        Self { args, catalog }
    }

    pub(super) fn from_expr_proto(
        udf: &risingwave_pb::expr::UserDefinedFunction,
        return_type: DataType,
    ) -> crate::error::Result<Self> {
        let args: Vec<_> = udf
            .get_children()
            .iter()
            .map(ExprImpl::from_expr_proto)
            .try_collect()?;

        // function catalog
        let arg_types = udf.get_arg_types().iter().map_into().collect_vec();
        let catalog = FunctionCatalog {
            // FIXME(yuhao): function id is not in udf proto.
            id: FunctionId::placeholder(),
            name: udf.name.clone(),
            // FIXME(yuhao): owner is not in udf proto.
            owner: u32::MAX - 1,
            kind: FunctionKind::Scalar,
            arg_names: udf.arg_names.clone(),
            arg_types,
            return_type,
            language: udf.language.clone(),
            runtime: udf.runtime.clone(),
            name_in_runtime: udf.name_in_runtime().map(|x| x.to_owned()),
            body: udf.body.clone(),
            link: udf.link.clone(),
            compressed_binary: udf.compressed_binary.clone(),
            always_retry_on_network_error: udf.always_retry_on_network_error,
            is_batched: udf.is_batched,
            is_async: udf.is_async,
        };

        Ok(Self {
            args,
            catalog: Arc::new(catalog),
        })
    }
}

impl Expr for UserDefinedFunction {
    fn return_type(&self) -> DataType {
        self.catalog.return_type.clone()
    }

    fn to_expr_proto(&self) -> risingwave_pb::expr::ExprNode {
        use risingwave_pb::expr::expr_node::*;
        use risingwave_pb::expr::*;
        ExprNode {
            function_type: Type::Unspecified.into(),
            return_type: Some(self.return_type().to_protobuf()),
            rex_node: Some(RexNode::Udf(Box::new(UserDefinedFunction {
                children: self.args.iter().map(Expr::to_expr_proto).collect(),
                name: self.catalog.name.clone(),
                arg_names: self.catalog.arg_names.clone(),
                arg_types: self
                    .catalog
                    .arg_types
                    .iter()
                    .map(|t| t.to_protobuf())
                    .collect(),
                language: self.catalog.language.clone(),
                runtime: self.catalog.runtime.clone(),
                identifier: self.catalog.name_in_runtime.clone(),
                link: self.catalog.link.clone(),
                body: self.catalog.body.clone(),
                compressed_binary: self.catalog.compressed_binary.clone(),
                always_retry_on_network_error: self.catalog.always_retry_on_network_error,
                is_async: self.catalog.is_async,
                is_batched: self.catalog.is_batched,
                version: PbUdfExprVersion::LATEST as _,
            }))),
        }
    }
}

pub struct UserDefinedFunctionDisplay<'a> {
    pub func_call: &'a UserDefinedFunction,
    pub input_schema: &'a Schema,
}

impl std::fmt::Debug for UserDefinedFunctionDisplay<'_> {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        let that = self.func_call;
        let mut builder = f.debug_tuple(&that.catalog.name);
        that.args.iter().for_each(|arg| {
            builder.field(&ExprDisplay {
                expr: arg,
                input_schema: self.input_schema,
            });
        });
        builder.finish()
    }
}

```

## High-Level Overview

This file (`user_defined_function.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 129
- Total characters: 4590
- Identifiers found: 56

### Extracted Identifiers

The following 56 identifiers were extracted from this file:

- `DataType`
- `ExprDisplay`
- `ExprImpl`
- `ExprNode`
- `FIXME`
- `FunctionCatalog`
- `FunctionId`
- `FunctionKind`
- `PartialEq`
- `PbUdfExprVersion`
- `RexNode`
- `RisingWave`
- `Some`
- `Udf`
- `UserDefinedFunction`
- `UserDefinedFunctionDisplay`
- `always_retry_on_network_error`
- `arg_names`
- `arg_types`
- `catalog`
- `clone`
- `collect`
- `collect_vec`
- `compressed_binary`
- `debug_tuple`
- `derive`
- `expr_node`
- `field`
- `finish`
- `fmt`
- `for_each`
- `from_expr_proto`
- `func_call`
- `function_catalog`
- `function_type`
- `get_arg_types`
- `get_children`
- `input_schema`
- `into`
- `is_async`
- `is_batched`
- `iter`
- `map`
- `map_into`
- `name_in_runtime`
- `new`
- `placeholder`
- `pub`
- `return_type`
- `rex_node`

_(... and 6 more)_

## Code Structure

### Functions/Methods (5 found)

- `new()`
- `from_expr_proto()`
- `return_type()`
- `to_expr_proto()`
- `fmt()`

### Types/Classes (2 found)

- `UserDefinedFunction`
- `UserDefinedFunctionDisplay`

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

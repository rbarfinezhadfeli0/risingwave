# Documentation: function_call_with_lambda.rs

## File Metadata
- **Path:** `src/frontend/src/expr/function_call_with_lambda.rs`
- **Type:** .rs
- **Size:** 3750 characters, 118 lines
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

use risingwave_common::types::DataType;

use super::{ExprImpl, FunctionCall};
use crate::expr::{Expr, ExprType};

/// Similar to [`FunctionCall`], with an extra lambda function argument.
#[derive(Clone, PartialEq, Eq, Hash)]
pub struct FunctionCallWithLambda {
    base: FunctionCall,
    lambda_arg: ExprImpl,
}

impl std::fmt::Debug for FunctionCallWithLambda {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        if f.alternate() {
            f.debug_struct("FunctionCallWithLambda")
                .field("func_type", &self.base.func_type)
                .field("return_type", &self.base.return_type)
                .field("inputs", &self.base.inputs)
                .field("lambda_arg", &self.lambda_arg)
                .finish()
        } else {
            let func_name = format!("{:?}", self.base.func_type);
            let mut builder = f.debug_tuple(&func_name);
            for input in &self.base.inputs {
                builder.field(input);
            }
            builder.field(&self.lambda_arg);
            builder.finish()
        }
    }
}

impl FunctionCallWithLambda {
    pub fn new_unchecked(
        func_type: ExprType,
        inputs: Vec<ExprImpl>,
        lambda_arg: ExprImpl,
        return_type: DataType,
    ) -> Self {
        assert!([ExprType::ArrayTransform].contains(&func_type));
        Self {
            base: FunctionCall::new_unchecked(func_type, inputs, return_type),
            lambda_arg,
        }
    }

    pub fn inputs(&self) -> &[ExprImpl] {
        self.base.inputs()
    }

    pub fn func_type(&self) -> ExprType {
        self.base.func_type()
    }

    pub fn return_type(&self) -> DataType {
        self.base.return_type()
    }

    pub fn base(&self) -> &FunctionCall {
        &self.base
    }

    pub fn base_mut(&mut self) -> &mut FunctionCall {
        &mut self.base
    }

    pub fn inputs_with_lambda_arg(&self) -> impl Iterator<Item = &'_ ExprImpl> {
        self.inputs().iter().chain([&self.lambda_arg])
    }

    pub fn to_full_function_call(&self) -> FunctionCall {
        let full_inputs = self.inputs_with_lambda_arg().cloned();
        FunctionCall::new_unchecked(self.func_type(), full_inputs.collect(), self.return_type())
    }

    pub fn into_parts(self) -> (ExprType, Vec<ExprImpl>, ExprImpl, DataType) {
        let Self { base, lambda_arg } = self;
        let (func_type, inputs, return_type) = base.decompose();
        (func_type, inputs, lambda_arg, return_type)
    }
}

impl Expr for FunctionCallWithLambda {
    fn return_type(&self) -> DataType {
        self.base.return_type()
    }

    fn to_expr_proto(&self) -> risingwave_pb::expr::ExprNode {
        use risingwave_pb::expr::expr_node::*;
        use risingwave_pb::expr::*;
        ExprNode {
            function_type: self.func_type().into(),
            return_type: Some(self.return_type().to_protobuf()),
            rex_node: Some(RexNode::FuncCall(FunctionCall {
                children: self
                    .inputs_with_lambda_arg()
                    .map(Expr::to_expr_proto)
                    .collect(),
            })),
        }
    }
}

```

## High-Level Overview

This file (`function_call_with_lambda.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 118
- Total characters: 3750
- Identifiers found: 48

### Extracted Identifiers

The following 48 identifiers were extracted from this file:

- `ArrayTransform`
- `DataType`
- `ExprImpl`
- `ExprNode`
- `ExprType`
- `FuncCall`
- `FunctionCall`
- `FunctionCallWithLambda`
- `PartialEq`
- `RexNode`
- `RisingWave`
- `Some`
- `alternate`
- `argument`
- `base`
- `base_mut`
- `chain`
- `cloned`
- `collect`
- `contains`
- `debug_struct`
- `debug_tuple`
- `decompose`
- `derive`
- `expr_node`
- `field`
- `finish`
- `fmt`
- `full_inputs`
- `func_name`
- `func_type`
- `function_type`
- `inputs`
- `inputs_with_lambda_arg`
- `into`
- `into_parts`
- `iter`
- `lambda_arg`
- `let`
- `map`
- `new_unchecked`
- `return_type`
- `rex_node`
- `risingwave_common`
- `risingwave_pb`
- `to_expr_proto`
- `to_full_function_call`
- `to_protobuf`

## Code Structure

### Functions/Methods (12 found)

- `fmt()`
- `new_unchecked()`
- `inputs()`
- `func_type()`
- `return_type()`
- `base()`
- `base_mut()`
- `inputs_with_lambda_arg()`
- `to_full_function_call()`
- `into_parts()`
- `return_type()`
- `to_expr_proto()`

### Types/Classes (1 found)

- `FunctionCallWithLambda`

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

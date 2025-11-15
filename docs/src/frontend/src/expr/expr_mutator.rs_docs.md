# Documentation: expr_mutator.rs

## File Metadata
- **Path:** `src/frontend/src/expr/expr_mutator.rs`
- **Type:** .rs
- **Size:** 3460 characters, 82 lines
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

use super::{
    AggCall, CorrelatedInputRef, ExprImpl, FunctionCall, FunctionCallWithLambda, InputRef, Literal,
    Now, Parameter, Subquery, TableFunction, UserDefinedFunction, WindowFunction,
};

/// with the same visit logic of `ExprVisitor`, but mutable.
pub trait ExprMutator {
    fn visit_expr(&mut self, expr: &mut ExprImpl) {
        match expr {
            ExprImpl::InputRef(inner) => self.visit_input_ref(inner),
            ExprImpl::Literal(inner) => self.visit_literal(inner),
            ExprImpl::FunctionCall(inner) => self.visit_function_call(inner),
            ExprImpl::FunctionCallWithLambda(inner) => self.visit_function_call_with_lambda(inner),
            ExprImpl::AggCall(inner) => self.visit_agg_call(inner),
            ExprImpl::Subquery(inner) => self.visit_subquery(inner),
            ExprImpl::CorrelatedInputRef(inner) => self.visit_correlated_input_ref(inner),
            ExprImpl::TableFunction(inner) => self.visit_table_function(inner),
            ExprImpl::WindowFunction(inner) => self.visit_window_function(inner),
            ExprImpl::UserDefinedFunction(inner) => self.visit_user_defined_function(inner),
            ExprImpl::Parameter(inner) => self.visit_parameter(inner),
            ExprImpl::Now(inner) => self.visit_now(inner),
        }
    }
    fn visit_function_call(&mut self, func_call: &mut FunctionCall) {
        func_call
            .inputs_mut()
            .iter_mut()
            .for_each(|expr| self.visit_expr(expr))
    }

    fn visit_function_call_with_lambda(&mut self, func_call: &mut FunctionCallWithLambda) {
        self.visit_function_call(func_call.base_mut())
    }

    fn visit_agg_call(&mut self, agg_call: &mut AggCall) {
        agg_call
            .args_mut()
            .iter_mut()
            .for_each(|expr| self.visit_expr(expr));
        agg_call.order_by_mut().visit_expr_mut(self);
        agg_call.filter_mut().visit_expr_mut(self);
    }
    fn visit_literal(&mut self, _: &mut Literal) {}
    fn visit_parameter(&mut self, _: &mut Parameter) {}
    fn visit_input_ref(&mut self, _: &mut InputRef) {}
    fn visit_subquery(&mut self, _: &mut Subquery) {}
    fn visit_correlated_input_ref(&mut self, _: &mut CorrelatedInputRef) {}
    fn visit_table_function(&mut self, func_call: &mut TableFunction) {
        func_call
            .args
            .iter_mut()
            .for_each(|expr| self.visit_expr(expr))
    }
    fn visit_window_function(&mut self, func_call: &mut WindowFunction) {
        func_call
            .args
            .iter_mut()
            .for_each(|expr| self.visit_expr(expr));
    }
    fn visit_user_defined_function(&mut self, func_call: &mut UserDefinedFunction) {
        func_call
            .args
            .iter_mut()
            .for_each(|expr| self.visit_expr(expr));
    }
    fn visit_now(&mut self, _: &mut Now) {}
}

```

## High-Level Overview

This file (`expr_mutator.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 82
- Total characters: 3460
- Identifiers found: 39

### Extracted Identifiers

The following 39 identifiers were extracted from this file:

- `AggCall`
- `CorrelatedInputRef`
- `ExprImpl`
- `ExprMutator`
- `ExprVisitor`
- `FunctionCall`
- `FunctionCallWithLambda`
- `InputRef`
- `Literal`
- `Now`
- `Parameter`
- `RisingWave`
- `Subquery`
- `TableFunction`
- `UserDefinedFunction`
- `WindowFunction`
- `agg_call`
- `args_mut`
- `base_mut`
- `filter_mut`
- `for_each`
- `func_call`
- `inputs_mut`
- `iter_mut`
- `order_by_mut`
- `visit_agg_call`
- `visit_correlated_input_ref`
- `visit_expr`
- `visit_expr_mut`
- `visit_function_call`
- `visit_function_call_with_lambda`
- `visit_input_ref`
- `visit_literal`
- `visit_now`
- `visit_parameter`
- `visit_subquery`
- `visit_table_function`
- `visit_user_defined_function`
- `visit_window_function`

## Code Structure

### Functions/Methods (13 found)

- `visit_expr()`
- `visit_function_call()`
- `visit_function_call_with_lambda()`
- `visit_agg_call()`
- `visit_literal()`
- `visit_parameter()`
- `visit_input_ref()`
- `visit_subquery()`
- `visit_correlated_input_ref()`
- `visit_table_function()`
- `visit_window_function()`
- `visit_user_defined_function()`
- `visit_now()`

### Types/Classes (1 found)

- `ExprMutator`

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

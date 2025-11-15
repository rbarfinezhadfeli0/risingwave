# Documentation: agg_call.rs

## File Metadata
- **Path:** `src/frontend/src/expr/agg_call.rs`
- **Type:** .rs
- **Size:** 4197 characters, 144 lines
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
use risingwave_expr::aggregate::AggType;

use super::{Expr, ExprImpl, Literal, OrderBy, infer_type};
use crate::error::Result;
use crate::utils::Condition;

#[derive(Clone, Eq, PartialEq, Hash)]
pub struct AggCall {
    pub agg_type: AggType,
    pub return_type: DataType,
    pub args: Vec<ExprImpl>,
    pub distinct: bool,
    pub order_by: OrderBy,
    pub filter: Condition,
    pub direct_args: Vec<Literal>,
}

impl std::fmt::Debug for AggCall {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        if f.alternate() {
            f.debug_struct("AggCall")
                .field("agg_type", &self.agg_type)
                .field("return_type", &self.return_type)
                .field("args", &self.args)
                .field("filter", &self.filter)
                .field("distinct", &self.distinct)
                .field("order_by", &self.order_by)
                .field("direct_args", &self.direct_args)
                .finish()
        } else {
            let mut builder = f.debug_tuple(&format!("{}", self.agg_type));
            self.args.iter().for_each(|child| {
                builder.field(child);
            });
            builder.finish()
        }
    }
}

impl AggCall {
    /// Returns error if the function name matches with an existing function
    /// but with illegal arguments.
    pub fn new(
        agg_type: AggType,
        mut args: Vec<ExprImpl>,
        distinct: bool,
        order_by: OrderBy,
        filter: Condition,
        direct_args: Vec<Literal>,
    ) -> Result<Self> {
        let return_type = match &agg_type {
            AggType::Builtin(kind) => infer_type((*kind).into(), &mut args)?,
            AggType::UserDefined(udf) => udf.return_type.as_ref().unwrap().into(),
            AggType::WrapScalar(expr) => expr.return_type.as_ref().unwrap().into(),
        };
        Ok(AggCall {
            agg_type,
            return_type,
            args,
            distinct,
            order_by,
            filter,
            direct_args,
        })
    }

    /// Constructs an `AggCall` without type inference.
    pub fn new_unchecked(
        agg_type: AggType,
        args: Vec<ExprImpl>,
        return_type: DataType,
    ) -> Result<Self> {
        Ok(AggCall {
            agg_type,
            return_type,
            args,
            distinct: false,
            order_by: OrderBy::any(),
            filter: Condition::true_cond(),
            direct_args: vec![],
        })
    }

    pub fn agg_type(&self) -> AggType {
        self.agg_type.clone()
    }

    /// Get a reference to the agg call's arguments.
    pub fn args(&self) -> &[ExprImpl] {
        self.args.as_ref()
    }

    pub fn args_mut(&mut self) -> &mut [ExprImpl] {
        self.args.as_mut()
    }

    pub fn order_by(&self) -> &OrderBy {
        &self.order_by
    }

    pub fn order_by_mut(&mut self) -> &mut OrderBy {
        &mut self.order_by
    }

    pub fn filter(&self) -> &Condition {
        &self.filter
    }

    pub fn filter_mut(&mut self) -> &mut Condition {
        &mut self.filter
    }
}

impl Expr for AggCall {
    fn return_type(&self) -> DataType {
        self.return_type.clone()
    }

    fn to_expr_proto(&self) -> risingwave_pb::expr::ExprNode {
        // This function is always called on the physical planning step, where
        // `ExprImpl::AggCall` must have been rewritten to aggregate operators.

        unreachable!(
            "AggCall {:?} has not been rewritten to physical aggregate operators",
            self
        )
    }
}

```

## High-Level Overview

This file (`agg_call.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 144
- Total characters: 4197
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `AggCall`
- `AggType`
- `Builtin`
- `DataType`
- `ExprImpl`
- `ExprNode`
- `OrderBy`
- `PartialEq`
- `RisingWave`
- `UserDefined`
- `WrapScalar`
- `agg_type`
- `alternate`
- `any`
- `args`
- `args_mut`
- `as_mut`
- `as_ref`
- `clone`
- `debug_struct`
- `debug_tuple`
- `derive`
- `direct_args`
- `field`
- `filter`
- `filter_mut`
- `finish`
- `fmt`
- `for_each`
- `infer_type`
- `inference`
- `into`
- `iter`
- `name`
- `new`
- `new_unchecked`
- `order_by`
- `order_by_mut`
- `return_type`
- `risingwave_common`
- `risingwave_expr`
- `risingwave_pb`
- `to_expr_proto`
- `true_cond`
- `unwrap`

## Code Structure

### Functions/Methods (12 found)

- `fmt()`
- `new()`
- `new_unchecked()`
- `agg_type()`
- `args()`
- `args_mut()`
- `order_by()`
- `order_by_mut()`
- `filter()`
- `filter_mut()`
- `return_type()`
- `to_expr_proto()`

### Types/Classes (1 found)

- `AggCall`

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

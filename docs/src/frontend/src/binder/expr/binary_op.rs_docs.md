# Documentation: binary_op.rs

## File Metadata
- **Path:** `src/frontend/src/binder/expr/binary_op.rs`
- **Type:** .rs
- **Size:** 9805 characters, 216 lines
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

use risingwave_common::bail_not_implemented;
use risingwave_common::types::{DataType, JsonbVal};
use risingwave_sqlparser::ast::{BinaryOperator, Expr};

use crate::binder::Binder;
use crate::error::{ErrorCode, Result};
use crate::expr::{Expr as _, ExprImpl, ExprType, FunctionCall};

impl Binder {
    pub(super) fn bind_binary_op(
        &mut self,
        left: Expr,
        op: BinaryOperator,
        mut right: Expr,
    ) -> Result<ExprImpl> {
        let bound_left = self.bind_expr_inner(left)?;

        let mut func_types = vec![];

        right = match right {
            Expr::SomeOp(expr) => {
                func_types.push(ExprType::Some);
                *expr
            }
            Expr::AllOp(expr) => {
                func_types.push(ExprType::All);
                *expr
            }
            right => right,
        };

        let bound_right = self.bind_expr_inner(right)?;

        if matches!(op, BinaryOperator::PathMatch | BinaryOperator::PathExists) {
            // jsonb @? jsonpath => jsonb_path_exists(jsonb, jsonpath, '{}', silent => true)
            // jsonb @@ jsonpath => jsonb_path_match(jsonb, jsonpath, '{}', silent => true)
            return Ok(FunctionCall::new_unchecked(
                match op {
                    BinaryOperator::PathMatch => ExprType::JsonbPathMatch,
                    BinaryOperator::PathExists => ExprType::JsonbPathExists,
                    _ => unreachable!(),
                },
                vec![
                    bound_left,
                    bound_right,
                    ExprImpl::literal_jsonb(JsonbVal::empty_object()), // vars
                    ExprImpl::literal_bool(true),                      // silent
                ],
                DataType::Boolean,
            )
            .into());
        }

        func_types.extend(Self::resolve_binary_operator(
            op,
            &bound_left,
            &bound_right,
        )?);

        FunctionCall::new_binary_op_func(func_types, vec![bound_left, bound_right])
    }

    fn resolve_binary_operator(
        op: BinaryOperator,
        bound_left: &ExprImpl,
        bound_right: &ExprImpl,
    ) -> Result<Vec<ExprType>> {
        let mut func_types = vec![];
        let final_type = match op {
            BinaryOperator::Plus => ExprType::Add,
            BinaryOperator::Minus => ExprType::Subtract,
            BinaryOperator::Multiply => ExprType::Multiply,
            BinaryOperator::Divide => ExprType::Divide,
            BinaryOperator::Modulo => ExprType::Modulus,
            BinaryOperator::NotEq => ExprType::NotEqual,
            BinaryOperator::Eq => ExprType::Equal,
            BinaryOperator::Lt => ExprType::LessThan,
            BinaryOperator::LtEq => ExprType::LessThanOrEqual,
            BinaryOperator::Gt => ExprType::GreaterThan,
            BinaryOperator::GtEq => ExprType::GreaterThanOrEqual,
            BinaryOperator::And => ExprType::And,
            BinaryOperator::Or => ExprType::Or,
            BinaryOperator::PGLikeMatch => ExprType::Like,
            BinaryOperator::PGNotLikeMatch => {
                func_types.push(ExprType::Not);
                ExprType::Like
            }
            BinaryOperator::PGILikeMatch => ExprType::ILike,
            BinaryOperator::PGNotILikeMatch => {
                func_types.push(ExprType::Not);
                ExprType::ILike
            }
            BinaryOperator::BitwiseOr => ExprType::BitwiseOr,
            BinaryOperator::BitwiseAnd => ExprType::BitwiseAnd,
            BinaryOperator::BitwiseXor => ExprType::Pow,
            BinaryOperator::PGBitwiseXor => ExprType::BitwiseXor,
            BinaryOperator::PGBitwiseShiftLeft => ExprType::BitwiseShiftLeft,
            BinaryOperator::PGBitwiseShiftRight => ExprType::BitwiseShiftRight,
            BinaryOperator::Arrow => ExprType::JsonbAccess,
            BinaryOperator::LongArrow => ExprType::JsonbAccessStr,
            BinaryOperator::HashMinus => ExprType::JsonbDeletePath,
            BinaryOperator::HashArrow => ExprType::JsonbExtractPathVariadic,
            BinaryOperator::HashLongArrow => ExprType::JsonbExtractPathTextVariadic,
            BinaryOperator::Prefix => ExprType::StartsWith,
            BinaryOperator::Contains => {
                let left_type = (!bound_left.is_untyped()).then(|| bound_left.return_type());
                let right_type = (!bound_right.is_untyped()).then(|| bound_right.return_type());
                match (left_type, right_type) {
                    (Some(DataType::List { .. }), Some(DataType::List { .. }))
                    | (Some(DataType::List { .. }), None)
                    | (None, Some(DataType::List { .. })) => ExprType::ArrayContains,
                    (Some(DataType::Jsonb), Some(DataType::Jsonb))
                    | (Some(DataType::Jsonb), None)
                    | (None, Some(DataType::Jsonb)) => ExprType::JsonbContains,
                    (left, right) => {
                        return Err(ErrorCode::BindError(format!(
                            "operator does not exist: {} @> {}",
                            left.map_or_else(|| String::from("unknown"), |x| x.to_string()),
                            right.map_or_else(|| String::from("unknown"), |x| x.to_string()),
                        ))
                        .into());
                    }
                }
            }
            BinaryOperator::Contained => {
                let left_type = (!bound_left.is_untyped()).then(|| bound_left.return_type());
                let right_type = (!bound_right.is_untyped()).then(|| bound_right.return_type());
                match (left_type, right_type) {
                    (Some(DataType::List { .. }), Some(DataType::List { .. }))
                    | (Some(DataType::List { .. }), None)
                    | (None, Some(DataType::List { .. })) => ExprType::ArrayContained,
                    (Some(DataType::Jsonb), Some(DataType::Jsonb))
                    | (Some(DataType::Jsonb), None)
                    | (None, Some(DataType::Jsonb)) => ExprType::JsonbContained,
                    (left, right) => {
                        return Err(ErrorCode::BindError(format!(
                            "operator does not exist: {} <@ {}",
                            left.map_or_else(|| String::from("unknown"), |x| x.to_string()),
                            right.map_or_else(|| String::from("unknown"), |x| x.to_string()),
                        ))
                        .into());
                    }
                }
            }
            BinaryOperator::Exists => ExprType::JsonbExists,
            BinaryOperator::ExistsAny => ExprType::JsonbExistsAny,
            BinaryOperator::ExistsAll => ExprType::JsonbExistsAll,
            BinaryOperator::Concat => {
                let left_type = (!bound_left.is_untyped()).then(|| bound_left.return_type());
                let right_type = (!bound_right.is_untyped()).then(|| bound_right.return_type());
                match (left_type, right_type) {
                    // array concatenation
                    (Some(DataType::List { .. }), Some(DataType::List { .. }))
                    | (Some(DataType::List { .. }), None)
                    | (None, Some(DataType::List { .. })) => ExprType::ArrayCat,
                    (Some(DataType::List { .. }), Some(_)) => ExprType::ArrayAppend,
                    (Some(_), Some(DataType::List { .. })) => ExprType::ArrayPrepend,

                    // string concatenation
                    (Some(DataType::Varchar), _) | (_, Some(DataType::Varchar)) => {
                        ExprType::ConcatOp
                    }

                    (Some(DataType::Jsonb), Some(DataType::Jsonb))
                    | (Some(DataType::Jsonb), None)
                    | (None, Some(DataType::Jsonb)) => ExprType::JsonbConcat,

                    // bytea (and varbit, tsvector, tsquery)
                    (Some(t @ DataType::Bytea), Some(DataType::Bytea))
                    | (Some(t @ DataType::Bytea), None)
                    | (None, Some(t @ DataType::Bytea)) => {
                        return Err(ErrorCode::BindError(format!(
                            "operator not implemented yet: {t} || {t}"
                        ))
                        .into());
                    }

                    // string concatenation
                    (None, _) | (_, None) => ExprType::ConcatOp,

                    // invalid
                    (Some(left_type), Some(right_type)) => {
                        return Err(ErrorCode::BindError(format!(
                            "operator does not exist: {} || {}",
                            left_type, right_type
                        ))
                        .into());
                    }
                }
            }
            BinaryOperator::PGRegexMatch => ExprType::RegexpEq,
            BinaryOperator::PGRegexNotMatch => {
                func_types.push(ExprType::Not);
                ExprType::RegexpEq
            }
            _ => bail_not_implemented!(issue = 112, "binary op: {:?}", op),
        };
        func_types.push(final_type);
        Ok(func_types)
    }
}

```

## High-Level Overview

This file (`binary_op.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 216
- Total characters: 9805
- Identifiers found: 88

### Extracted Identifiers

The following 88 identifiers were extracted from this file:

- `AllOp`
- `ArrayAppend`
- `ArrayCat`
- `ArrayContained`
- `ArrayContains`
- `ArrayPrepend`
- `BinaryOperator`
- `BindError`
- `BitwiseAnd`
- `BitwiseOr`
- `BitwiseShiftLeft`
- `BitwiseShiftRight`
- `BitwiseXor`
- `ConcatOp`
- `DataType`
- `Err`
- `ErrorCode`
- `ExistsAll`
- `ExistsAny`
- `ExprImpl`
- `ExprType`
- `FunctionCall`
- `GreaterThan`
- `GreaterThanOrEqual`
- `GtEq`
- `HashArrow`
- `HashLongArrow`
- `HashMinus`
- `JsonbAccess`
- `JsonbAccessStr`
- `JsonbConcat`
- `JsonbContained`
- `JsonbContains`
- `JsonbDeletePath`
- `JsonbExists`
- `JsonbExistsAll`
- `JsonbExistsAny`
- `JsonbExtractPathTextVariadic`
- `JsonbExtractPathVariadic`
- `JsonbPathExists`
- `JsonbPathMatch`
- `JsonbVal`
- `LessThan`
- `LessThanOrEqual`
- `LongArrow`
- `LtEq`
- `NotEq`
- `NotEqual`
- `PathExists`
- `PathMatch`

_(... and 38 more)_

## Code Structure

### Functions/Methods (2 found)

- `bind_binary_op()`
- `resolve_binary_operator()`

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

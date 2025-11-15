# Documentation: field.rs

## File Metadata
- **Path:** `src/expr/impl/src/scalar/field.rs`
- **Type:** .rs
- **Size:** 3485 characters, 100 lines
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

use anyhow::anyhow;
use risingwave_common::array::{ArrayImpl, ArrayRef, DataChunk};
use risingwave_common::row::OwnedRow;
use risingwave_common::types::{DataType, Datum, ScalarImpl};
use risingwave_expr::expr::{BoxedExpression, Expression};
use risingwave_expr::{Result, build_function};

/// `FieldExpression` access a field from a struct.
#[derive(Debug)]
pub struct FieldExpression {
    return_type: DataType,
    input: BoxedExpression,
    index: usize,
}

#[async_trait::async_trait]
impl Expression for FieldExpression {
    fn return_type(&self) -> DataType {
        self.return_type.clone()
    }

    async fn eval(&self, input: &DataChunk) -> Result<ArrayRef> {
        let array = self.input.eval(input).await?;
        if let ArrayImpl::Struct(struct_array) = array.as_ref() {
            Ok(struct_array.field_at(self.index).clone())
        } else {
            Err(anyhow!("expects a struct array ref").into())
        }
    }

    async fn eval_row(&self, input: &OwnedRow) -> Result<Datum> {
        let struct_datum = self.input.eval_row(input).await?;
        struct_datum
            .map(|s| match s {
                ScalarImpl::Struct(v) => Ok(v.fields()[self.index].clone()),
                _ => Err(anyhow!("expects a struct array ref").into()),
            })
            .transpose()
            .map(|x| x.flatten())
    }
}

#[build_function("field(struct, int4) -> any", type_infer = "unreachable")]
fn build(return_type: DataType, children: Vec<BoxedExpression>) -> Result<BoxedExpression> {
    // Field `func_call_node` have 2 child nodes, the first is Field `FuncCall` or
    // `InputRef`, the second is i32 `Literal`.
    let [input, index]: [_; 2] = children.try_into().unwrap();
    let index = index.eval_const()?.unwrap().into_int32() as usize;
    Ok(Box::new(FieldExpression {
        return_type,
        input,
        index,
    }))
}

#[cfg(test)]
mod tests {
    use risingwave_common::array::{DataChunk, DataChunkTestExt};
    use risingwave_common::row::Row;
    use risingwave_common::types::ToOwnedDatum;
    use risingwave_common::util::iter_util::ZipEqDebug;
    use risingwave_expr::expr::build_from_pretty;

    #[tokio::test]
    async fn test_field_expr() {
        let expr = build_from_pretty("(field:int4 $0:struct<a_int4,b_float4> 0:int4)");
        let (input, expected) = DataChunk::from_pretty(
            "<i,f>   i
             (1,2.0) 1
             (2,2.0) 2
             (3,2.0) 3",
        )
        .split_column_at(1);

        // test eval
        let output = expr.eval(&input).await.unwrap();
        assert_eq!(&output, expected.column_at(0));

        // test eval_row
        for (row, expected) in input.rows().zip_eq_debug(expected.rows()) {
            let result = expr.eval_row(&row.to_owned_row()).await.unwrap();
            assert_eq!(result, expected.datum_at(0).to_owned_datum());
        }
    }
}

```

## High-Level Overview

This file (`field.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 100
- Total characters: 3485
- Identifiers found: 59

### Extracted Identifiers

The following 59 identifiers were extracted from this file:

- `ArrayImpl`
- `ArrayRef`
- `BoxedExpression`
- `DataChunk`
- `DataChunkTestExt`
- `DataType`
- `Err`
- `FieldExpression`
- `FuncCall`
- `InputRef`
- `OwnedRow`
- `RisingWave`
- `ScalarImpl`
- `Struct`
- `ToOwnedDatum`
- `ZipEqDebug`
- `array`
- `as_ref`
- `assert_eq`
- `async_trait`
- `build`
- `build_from_pretty`
- `build_function`
- `cfg`
- `clone`
- `column_at`
- `datum_at`
- `derive`
- `eval`
- `eval_const`
- `eval_row`
- `field`
- `field_at`
- `fields`
- `flatten`
- `for`
- `from_pretty`
- `func_call_node`
- `into`
- `into_int32`
- `iter_util`
- `let`
- `map`
- `new`
- `return_type`
- `risingwave_common`
- `risingwave_expr`
- `rows`
- `split_column_at`
- `struct_array`

_(... and 9 more)_

## Code Structure

### Functions/Methods (5 found)

- `return_type()`
- `eval()`
- `eval_row()`
- `build()`
- `test_field_expr()`

### Types/Classes (3 found)

- `FieldExpression`
- `array`
- `array`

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

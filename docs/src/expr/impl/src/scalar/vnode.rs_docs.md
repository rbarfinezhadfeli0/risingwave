# Documentation: vnode.rs

## File Metadata
- **Path:** `src/expr/impl/src/scalar/vnode.rs`
- **Type:** .rs
- **Size:** 5586 characters, 162 lines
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

use anyhow::Context;
use itertools::Itertools;
use risingwave_common::array::{ArrayBuilder, ArrayImpl, ArrayRef, DataChunk, I16ArrayBuilder};
use risingwave_common::hash::VirtualNode;
use risingwave_common::row::OwnedRow;
use risingwave_common::types::{DataType, Datum};
use risingwave_expr::expr::{BoxedExpression, Expression};
use risingwave_expr::{Result, build_function, expr_context};

#[derive(Debug)]
struct VnodeExpression {
    /// `Some` if it's from the first argument of user-facing function `VnodeUser` (`rw_vnode`),
    /// `None` if it's from the internal function `Vnode`.
    vnode_count: Option<usize>,

    /// A list of expressions to get the distribution key columns. Typically `InputRef`.
    children: Vec<BoxedExpression>,

    /// Normally, we pass the distribution key indices to `VirtualNode::compute_xx` functions.
    /// But in this case, all children columns are used to compute vnode. So we cache a vector of
    /// all indices here and pass it later to reduce allocation.
    all_indices: Vec<usize>,
}

#[build_function("vnode(...) -> int2")]
fn build(_: DataType, children: Vec<BoxedExpression>) -> Result<BoxedExpression> {
    Ok(Box::new(VnodeExpression {
        vnode_count: None,
        all_indices: (0..children.len()).collect(),
        children,
    }))
}

#[build_function("vnode_user(...) -> int2")]
fn build_user(_: DataType, children: Vec<BoxedExpression>) -> Result<BoxedExpression> {
    let mut children = children.into_iter();

    let vnode_count = children
        .next()
        .unwrap() // always exist, argument number enforced in binder
        .eval_const() // required to be constant
        .context("the first argument (vnode count) must be a constant")?
        .context("the first argument (vnode count) must not be NULL")?
        .into_int32(); // always int32, casted during type inference

    if !(1i32..=VirtualNode::MAX_COUNT as i32).contains(&vnode_count) {
        return Err(anyhow::anyhow!(
            "the first argument (vnode count) must be in range 1..={}",
            VirtualNode::MAX_COUNT
        )
        .into());
    }

    let children = children.collect_vec();

    Ok(Box::new(VnodeExpression {
        vnode_count: Some(vnode_count.try_into().unwrap()),
        all_indices: (0..children.len()).collect(),
        children,
    }))
}

#[async_trait::async_trait]
impl Expression for VnodeExpression {
    fn return_type(&self) -> DataType {
        DataType::Int16
    }

    async fn eval(&self, input: &DataChunk) -> Result<ArrayRef> {
        let mut arrays = Vec::with_capacity(self.children.len());
        for child in &self.children {
            arrays.push(child.eval(input).await?);
        }
        let input = DataChunk::new(arrays, input.visibility().clone());

        let vnodes = VirtualNode::compute_chunk(&input, &self.all_indices, self.vnode_count()?);
        let mut builder = I16ArrayBuilder::new(input.capacity());
        vnodes
            .into_iter()
            .for_each(|vnode| builder.append(Some(vnode.to_scalar())));
        Ok(Arc::new(ArrayImpl::from(builder.finish())))
    }

    async fn eval_row(&self, input: &OwnedRow) -> Result<Datum> {
        let mut datums = Vec::with_capacity(self.children.len());
        for child in &self.children {
            datums.push(child.eval_row(input).await?);
        }
        let input = OwnedRow::new(datums);

        Ok(Some(
            VirtualNode::compute_row(input, &self.all_indices, self.vnode_count()?)
                .to_scalar()
                .into(),
        ))
    }
}

impl VnodeExpression {
    fn vnode_count(&self) -> Result<usize> {
        if let Some(vnode_count) = self.vnode_count {
            Ok(vnode_count)
        } else {
            expr_context::vnode_count()
        }
    }
}

#[cfg(test)]
mod tests {
    use risingwave_common::array::{DataChunk, DataChunkTestExt};
    use risingwave_common::row::Row;
    use risingwave_expr::expr::build_from_pretty;
    use risingwave_expr::expr_context::VNODE_COUNT;

    #[tokio::test]
    async fn test_vnode_expr_eval() {
        let vnode_count = 32;
        let expr = build_from_pretty("(vnode:int2 $0:int4 $0:int8 $0:varchar)");
        let input = DataChunk::from_pretty(
            "i  I  T
             1  10 abc
             2  32 def
             3  88 ghi",
        );

        // test eval
        let output = VNODE_COUNT::scope(vnode_count, expr.eval(&input))
            .await
            .unwrap();
        for vnode in output.iter() {
            let vnode = vnode.unwrap().into_int16();
            assert!((0..vnode_count as i16).contains(&vnode));
        }

        // test eval_row
        for row in input.rows() {
            let result = VNODE_COUNT::scope(vnode_count, expr.eval_row(&row.to_owned_row()))
                .await
                .unwrap();
            let vnode = result.unwrap().into_int16();
            assert!((0..vnode_count as i16).contains(&vnode));
        }
    }
}

```

## High-Level Overview

This file (`vnode.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 162
- Total characters: 5586
- Identifiers found: 68

### Extracted Identifiers

The following 68 identifiers were extracted from this file:

- `ArrayBuilder`
- `ArrayImpl`
- `ArrayRef`
- `BoxedExpression`
- `DataChunk`
- `DataChunkTestExt`
- `DataType`
- `Err`
- `InputRef`
- `OwnedRow`
- `RisingWave`
- `Some`
- `VirtualNode`
- `VnodeExpression`
- `VnodeUser`
- `all_indices`
- `append`
- `argument`
- `async_trait`
- `build`
- `build_from_pretty`
- `build_function`
- `build_user`
- `capacity`
- `cfg`
- `clone`
- `collect`
- `collect_vec`
- `compute_chunk`
- `compute_row`
- `compute_xx`
- `contains`
- `context`
- `derive`
- `eval`
- `eval_const`
- `eval_row`
- `expr_context`
- `finish`
- `for_each`
- `from`
- `from_pretty`
- `inference`
- `into`
- `into_int16`
- `into_int32`
- `into_iter`
- `iter`
- `len`
- `new`

_(... and 18 more)_

## Code Structure

### Functions/Methods (7 found)

- `build()`
- `build_user()`
- `return_type()`
- `eval()`
- `eval_row()`
- `vnode_count()`
- `test_vnode_expr_eval()`

### Types/Classes (1 found)

- `VnodeExpression`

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

# Documentation: value.rs

## File Metadata
- **Path:** `src/expr/core/src/expr/value.rs`
- **Type:** .rs
- **Size:** 3590 characters, 106 lines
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

use either::Either;
use risingwave_common::array::*;
use risingwave_common::for_all_variants;
use risingwave_common::types::{Datum, DatumRef, Scalar, ToDatumRef};

/// The type-erased return value of an expression.
///
/// It can be either an array, or a scalar if all values in the array are the same.
#[derive(Debug, Clone)]
pub enum ValueImpl {
    Array(ArrayRef),
    Scalar { value: Datum, capacity: usize },
}

impl From<ArrayRef> for ValueImpl {
    fn from(value: ArrayRef) -> Self {
        Self::Array(value)
    }
}

impl ValueImpl {
    /// Number of scalars in this value.
    #[inline]
    #[expect(clippy::len_without_is_empty)]
    pub fn len(&self) -> usize {
        self.iter().len()
    }

    /// Iterates over all scalars in this value.
    pub fn iter(&self) -> impl ExactSizeIterator<Item = DatumRef<'_>> + '_ {
        match self {
            Self::Array(array) => Either::Left(array.iter()),
            Self::Scalar { value, capacity } => {
                Either::Right(itertools::repeat_n(value.to_datum_ref(), *capacity))
            }
        }
    }
}

/// The generic reference type of [`ValueImpl`]. Used as the arguments of expressions.
#[derive(Debug, Clone, Copy)]
pub enum ValueRef<'a, A: Array> {
    Array(&'a A),
    Scalar {
        value: Option<<A as Array>::RefItem<'a>>,
        capacity: usize,
    },
}

impl<'a, A: Array> ValueRef<'a, A> {
    /// Number of scalars in this value.
    #[inline]
    #[expect(clippy::len_without_is_empty)]
    pub fn len(self) -> usize {
        self.iter().len()
    }

    /// Iterates over all scalars in this value.
    pub fn iter(self) -> impl ExactSizeIterator<Item = Option<A::RefItem<'a>>> + 'a {
        match self {
            Self::Array(array) => Either::Left(array.iter()),
            Self::Scalar { value, capacity } => Either::Right(itertools::repeat_n(value, capacity)),
        }
    }
}

macro_rules! impl_convert {
    ($( { $data_type:ident, $variant_name:ident, $suffix_name:ident, $scalar:ty, $scalar_ref:ty, $array:ty, $builder:ty } ),*) => {
        $(
            paste::paste! {
                /// Converts a type-erased value to a reference of a specific array type.
                impl<'a> From<&'a ValueImpl> for ValueRef<'a, $array> {
                    fn from(value: &'a ValueImpl) -> Self {
                        match value {
                            ValueImpl::Array(array) => {
                                let array = array.[<as_ $suffix_name>]();
                                ValueRef::Array(array)
                            },
                            ValueImpl::Scalar { value, capacity } => {
                                let value = value.as_ref().map(|v| v.[<as_ $suffix_name>]().as_scalar_ref());
                                ValueRef::Scalar { value, capacity: *capacity }
                            },
                        }
                    }
                }
            }
        )*
    };
}

for_all_variants! { impl_convert }

```

## High-Level Overview

This file (`value.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 106
- Total characters: 3590
- Identifiers found: 30

### Extracted Identifiers

The following 30 identifiers were extracted from this file:

- `Array`
- `ArrayRef`
- `DatumRef`
- `ExactSizeIterator`
- `Left`
- `RefItem`
- `Right`
- `RisingWave`
- `ToDatumRef`
- `ValueImpl`
- `ValueRef`
- `as_ref`
- `as_scalar_ref`
- `data_type`
- `derive`
- `expect`
- `for_all_variants`
- `from`
- `impl_convert`
- `iter`
- `len`
- `len_without_is_empty`
- `macro_rules`
- `map`
- `repeat_n`
- `risingwave_common`
- `scalar_ref`
- `suffix_name`
- `to_datum_ref`
- `variant_name`

## Code Structure

### Functions/Methods (6 found)

- `from()`
- `len()`
- `iter()`
- `len()`
- `iter()`
- `from()`

### Types/Classes (2 found)

- `ValueImpl`
- `ValueRef`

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

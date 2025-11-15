# Documentation: array_concat.rs

## File Metadata
- **Path:** `src/expr/impl/src/scalar/array_concat.rs`
- **Type:** .rs
- **Size:** 4969 characters, 209 lines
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

use risingwave_common::array::{ListRef, ListValue};
use risingwave_common::types::{ScalarRef, ScalarRefImpl};
use risingwave_expr::expr::Context;
use risingwave_expr::function;

/// Concatenates the two arrays.
///
/// Examples:
///
/// ```slt
/// # concat
/// query T
/// select array_cat(array[66], array[123]);
/// ----
/// {66,123}
///
/// query T
/// select array_cat(array[66], null::int[]);
/// ----
/// {66}
///
/// query T
/// select array_cat(null::int[], array[123]);
/// ----
/// {123}
///
/// query T
/// select array_cat(null::int[], null::int[]);
/// ----
/// NULL
///
/// # append
/// query T
/// select array_cat(array[array[66]], array[233]);
/// ----
/// {{66},{233}}
///
/// query T
/// select array_cat(array[array[66]], null::int[]);
/// ----
/// {{66}}
///
/// # different from PG
/// query T
/// select array_cat(null::int[][], array[233]);
/// ----
/// {{233}}
///
/// query T
/// select array_cat(null::int[][], null::int[]);
/// ----
/// NULL
///
/// # prepend
/// query T
/// select array_cat(array[233], array[array[66]]);
/// ----
/// {{233},{66}}
///
/// query T
/// select array_cat(null::int[], array[array[66]]);
/// ----
/// {{66}}
///
/// # different from PG
/// query T
/// select array_cat(array[233], null::int[][]);
/// ----
/// {{233}}
///
/// query T
/// select array_cat(null::int[], null::int[][]);
/// ----
/// NULL
/// ```
#[function("array_cat(anyarray, anyarray) -> anyarray")]
fn array_cat(
    left: Option<ListRef<'_>>,
    right: Option<ListRef<'_>>,
    ctx: &Context,
) -> Option<ListValue> {
    Some(if ctx.arg_types[0] == ctx.arg_types[1] {
        // array || array
        let (Some(left), Some(right)) = (left, right) else {
            return left.or(right).map(|list| list.to_owned_scalar());
        };
        ListValue::from_datum_iter(
            ctx.arg_types[0].as_list_element_type(),
            left.iter().chain(right.iter()),
        )
    } else if ctx.arg_types[0].as_list_element_type() == &ctx.arg_types[1] {
        // array[] || array
        let Some(right) = right else {
            return left.map(|left| left.to_owned_scalar());
        };
        ListValue::from_datum_iter(
            &ctx.arg_types[1],
            left.iter()
                .flat_map(|list| list.iter())
                .chain([Some(right.into())]),
        )
    } else if &ctx.arg_types[0] == ctx.arg_types[1].as_list_element_type() {
        // array || array[]
        let Some(left) = left else {
            return right.map(|right| right.to_owned_scalar());
        };
        ListValue::from_datum_iter(
            &ctx.arg_types[0],
            [Some(left.into())]
                .into_iter()
                .chain(right.iter().flat_map(|list| list.iter())),
        )
    } else {
        unreachable!()
    })
}

/// Appends a value as the back element of an array.
/// The behavior is the same as PG.
///
/// Examples:
///
/// ```slt
/// query T
/// select array_append(array[66], 123);
/// ----
/// {66,123}
///
/// query T
/// select array_append(array[66], null::int);
/// ----
/// {66,NULL}
///
/// query T
/// select array_append(null::int[], 233);
/// ----
/// {233}
///
/// query T
/// select array_append(null::int[], null::int);
/// ----
/// {NULL}
/// ```
#[function("array_append(anyarray, any) -> anyarray")]
fn array_append(
    left: Option<ListRef<'_>>,
    right: Option<ScalarRefImpl<'_>>,
    ctx: &Context,
) -> ListValue {
    ListValue::from_datum_iter(
        &ctx.arg_types[1],
        left.iter()
            .flat_map(|list| list.iter())
            .chain(std::iter::once(right)),
    )
}

/// Prepends a value as the front element of an array.
/// The behavior is the same as PG.
///
/// Examples:
///
/// ```slt
/// query T
/// select array_prepend(123, array[66]);
/// ----
/// {123,66}
///
/// query T
/// select array_prepend(null::int, array[66]);
/// ----
/// {NULL,66}
///
/// query T
/// select array_prepend(233, null::int[]);
/// ----
/// {233}
///
/// query T
/// select array_prepend(null::int, null::int[]);
/// ----
/// {NULL}
/// ```
#[function("array_prepend(any, anyarray) -> anyarray")]
fn array_prepend(
    left: Option<ScalarRefImpl<'_>>,
    right: Option<ListRef<'_>>,
    ctx: &Context,
) -> ListValue {
    ListValue::from_datum_iter(
        &ctx.arg_types[0],
        std::iter::once(left).chain(right.iter().flat_map(|list| list.iter())),
    )
}

```

## High-Level Overview

This file (`array_concat.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 209
- Total characters: 4969
- Identifiers found: 24

### Extracted Identifiers

The following 24 identifiers were extracted from this file:

- `ListRef`
- `ListValue`
- `RisingWave`
- `ScalarRef`
- `ScalarRefImpl`
- `Some`
- `arg_types`
- `array_append`
- `array_cat`
- `array_prepend`
- `as_list_element_type`
- `chain`
- `flat_map`
- `from_datum_iter`
- `function`
- `into`
- `into_iter`
- `iter`
- `let`
- `map`
- `once`
- `risingwave_common`
- `risingwave_expr`
- `to_owned_scalar`

## Code Structure

### Functions/Methods (3 found)

- `array_cat()`
- `array_append()`
- `array_prepend()`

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

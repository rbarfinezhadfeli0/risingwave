# Documentation: generate_subscripts.rs

## File Metadata
- **Path:** `src/expr/impl/src/table_function/generate_subscripts.rs`
- **Type:** .rs
- **Size:** 3567 characters, 139 lines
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

use auto_enums::auto_enum;
use risingwave_common::array::ListRef;
use risingwave_common::types::ScalarRefImpl;
use risingwave_expr::function;

/// ```slt
/// query I
/// SELECT generate_subscripts(ARRAY['foo', 'bar', null], -1, false) AS s;
/// ----
///
/// query I
/// SELECT generate_subscripts(ARRAY['foo', 'bar', null], 0, false) AS s;
/// ----
///
/// query I
/// SELECT generate_subscripts(ARRAY['foo', 'bar', null], 1, true) AS s;
/// ----
/// 3
/// 2
/// 1
///
/// query I
/// SELECT generate_subscripts(ARRAY['foo', 'bar', null], 1, false) AS s;
/// ----
/// 1
/// 2
/// 3
///
/// query I
/// SELECT generate_subscripts(ARRAY[ARRAY['foo'], ARRAY['bar'], ARRAY[null]], 0, false) AS s;
/// ----
///
/// query I
/// SELECT generate_subscripts(ARRAY[ARRAY['foo'], ARRAY['bar'], ARRAY[null]], 1, false) AS s;
/// ----
/// 1
/// 2
/// 3
///
/// query I
/// SELECT generate_subscripts(ARRAY[ARRAY['foo'], ARRAY['bar'], ARRAY[null]], 2, false) AS s;
/// ----
/// 1
/// ```
#[function("generate_subscripts(anyarray, int4, boolean) -> setof int4")]
fn generate_subscripts_reverse(
    array: ListRef<'_>,
    dim: i32,
    reverse: bool,
) -> impl Iterator<Item = i32> {
    generate_subscripts_iterator(array, dim, reverse)
}

/// ```slt
/// query I
/// SELECT generate_subscripts(ARRAY['foo', 'bar', null], -1, false) AS s;
/// ----
///
/// query I
/// SELECT generate_subscripts(ARRAY['foo', 'bar', null], 0, false) AS s;
/// ----
///
/// query I
/// SELECT generate_subscripts(ARRAY['foo', 'bar', null], 1) AS s;
/// ----
/// 1
/// 2
/// 3
///
/// query I
/// SELECT generate_subscripts(ARRAY['foo', 'bar', null], 1) AS s;
/// ----
/// 1
/// 2
/// 3
///
/// query I
/// SELECT generate_subscripts(ARRAY[ARRAY['foo'], ARRAY['bar'], ARRAY[null]], 0) AS s;
/// ----
///
/// query I
/// SELECT generate_subscripts(ARRAY[ARRAY['foo'], ARRAY['bar'], ARRAY[null]], 1) AS s;
/// ----
/// 1
/// 2
/// 3
///
/// query I
/// SELECT generate_subscripts(ARRAY[ARRAY['foo'], ARRAY['bar'], ARRAY[null]], 2) AS s;
/// ----
/// 1
/// ```
#[function("generate_subscripts(anyarray, int4) -> setof int4")]
fn generate_subscripts(array: ListRef<'_>, dim: i32) -> impl Iterator<Item = i32> {
    generate_subscripts_iterator(array, dim, false)
}

#[auto_enum(Iterator)]
fn generate_subscripts_iterator(
    array: ListRef<'_>,
    dim: i32,
    reverse: bool,
) -> impl Iterator<Item = i32> {
    let (cur, end) = generate_subscripts_inner(array, dim);

    if reverse {
        return (cur..end).rev();
    } else {
        return cur..end;
    }
}

fn generate_subscripts_inner(array: ListRef<'_>, dim: i32) -> (i32, i32) {
    let nothing = (0, 0);
    match dim {
        ..=0 => nothing,
        1 => (1, array.len() as i32 + 1),
        // Although RW's array can be zig-zag, we just look at the first element.
        2.. => match array.get(0) {
            Some(Some(ScalarRefImpl::List(list))) => generate_subscripts_inner(list, dim - 1),
            _ => nothing,
        },
    }
}

```

## High-Level Overview

This file (`generate_subscripts.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 139
- Total characters: 3567
- Identifiers found: 19

### Extracted Identifiers

The following 19 identifiers were extracted from this file:

- `List`
- `ListRef`
- `RisingWave`
- `ScalarRefImpl`
- `Some`
- `auto_enum`
- `auto_enums`
- `function`
- `generate_subscripts`
- `generate_subscripts_inner`
- `generate_subscripts_iterator`
- `generate_subscripts_reverse`
- `get`
- `len`
- `let`
- `return`
- `rev`
- `risingwave_common`
- `risingwave_expr`

## Code Structure

### Functions/Methods (4 found)

- `generate_subscripts_reverse()`
- `generate_subscripts()`
- `generate_subscripts_iterator()`
- `generate_subscripts_inner()`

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

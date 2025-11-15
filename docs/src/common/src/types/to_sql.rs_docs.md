# Documentation: to_sql.rs

## File Metadata
- **Path:** `src/common/src/types/to_sql.rs`
- **Type:** .rs
- **Size:** 3820 characters, 102 lines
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

use std::error::Error;

use bytes::BytesMut;
use postgres_types::{IsNull, ToSql, Type, to_sql_checked};
use risingwave_common::types::ScalarRefImpl;

use crate::types::ScalarImpl;

impl ToSql for ScalarImpl {
    to_sql_checked!();

    fn to_sql(&self, ty: &Type, out: &mut BytesMut) -> Result<IsNull, Box<dyn Error + Sync + Send>>
    where
        Self: Sized,
    {
        match self {
            ScalarImpl::Int16(v) => v.to_sql(ty, out),
            ScalarImpl::Int32(v) => v.to_sql(ty, out),
            ScalarImpl::Int64(v) => v.to_sql(ty, out),
            ScalarImpl::Serial(v) => v.to_sql(ty, out),
            ScalarImpl::Float32(v) => v.to_sql(ty, out),
            ScalarImpl::Float64(v) => v.to_sql(ty, out),
            ScalarImpl::Utf8(v) => v.to_sql(ty, out),
            ScalarImpl::Bool(v) => v.to_sql(ty, out),
            ScalarImpl::Decimal(v) => v.to_sql(ty, out),
            ScalarImpl::Interval(v) => v.to_sql(ty, out),
            ScalarImpl::Date(v) => v.to_sql(ty, out),
            ScalarImpl::Timestamp(v) => v.to_sql(ty, out),
            ScalarImpl::Timestamptz(v) => v.to_sql(ty, out),
            ScalarImpl::Time(v) => v.to_sql(ty, out),
            ScalarImpl::Bytea(v) => (&**v).to_sql(ty, out),
            ScalarImpl::Jsonb(v) => v.to_sql(ty, out),
            ScalarImpl::Int256(_) | ScalarImpl::Struct(_) | ScalarImpl::List(_) => {
                bail_not_implemented!("the postgres encoding for {ty} is unsupported")
            }
            ScalarImpl::Map(_) => todo!(),
        }
    }

    // return true to accept all types
    fn accepts(_ty: &Type) -> bool
    where
        Self: Sized,
    {
        true
    }
}

impl ToSql for ScalarRefImpl<'_> {
    to_sql_checked!();

    fn to_sql(&self, ty: &Type, out: &mut BytesMut) -> Result<IsNull, Box<dyn Error + Sync + Send>>
    where
        Self: Sized,
    {
        match self {
            ScalarRefImpl::Int16(v) => v.to_sql(ty, out),
            ScalarRefImpl::Int32(v) => v.to_sql(ty, out),
            ScalarRefImpl::Int64(v) => v.to_sql(ty, out),
            ScalarRefImpl::Serial(v) => v.to_sql(ty, out),
            ScalarRefImpl::Float32(v) => v.to_sql(ty, out),
            ScalarRefImpl::Float64(v) => v.to_sql(ty, out),
            ScalarRefImpl::Utf8(v) => v.to_sql(ty, out),
            ScalarRefImpl::Bool(v) => v.to_sql(ty, out),
            ScalarRefImpl::Decimal(v) => v.to_sql(ty, out),
            ScalarRefImpl::Interval(v) => v.to_sql(ty, out),
            ScalarRefImpl::Date(v) => v.to_sql(ty, out),
            ScalarRefImpl::Timestamp(v) => v.to_sql(ty, out),
            ScalarRefImpl::Timestamptz(v) => v.to_sql(ty, out),
            ScalarRefImpl::Time(v) => v.to_sql(ty, out),
            ScalarRefImpl::Bytea(v) => (&**v).to_sql(ty, out),
            ScalarRefImpl::Jsonb(v) => v.to_sql(ty, out),
            ScalarRefImpl::Int256(_) | ScalarRefImpl::Struct(_) | ScalarRefImpl::List(_) => {
                bail_not_implemented!("the postgres encoding for {ty} is unsupported")
            }
            ScalarRefImpl::Map(_) => todo!(),
        }
    }

    // return true to accept all types
    fn accepts(_ty: &Type) -> bool
    where
        Self: Sized,
    {
        true
    }
}

```

## High-Level Overview

This file (`to_sql.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 102
- Total characters: 3820
- Identifiers found: 32

### Extracted Identifiers

The following 32 identifiers were extracted from this file:

- `Bool`
- `Bytea`
- `BytesMut`
- `Date`
- `Decimal`
- `Float32`
- `Float64`
- `Int16`
- `Int256`
- `Int32`
- `Int64`
- `Interval`
- `IsNull`
- `Jsonb`
- `List`
- `Map`
- `RisingWave`
- `ScalarImpl`
- `ScalarRefImpl`
- `Serial`
- `Struct`
- `Time`
- `Timestamp`
- `Timestamptz`
- `ToSql`
- `Utf8`
- `accepts`
- `bail_not_implemented`
- `postgres_types`
- `risingwave_common`
- `to_sql`
- `to_sql_checked`

## Code Structure

### Functions/Methods (4 found)

- `to_sql()`
- `accepts()`
- `to_sql()`
- `accepts()`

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

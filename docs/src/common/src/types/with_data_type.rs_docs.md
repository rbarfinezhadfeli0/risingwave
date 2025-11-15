# Documentation: with_data_type.rs

## File Metadata
- **Path:** `src/common/src/types/with_data_type.rs`
- **Type:** .rs
- **Size:** 3906 characters, 144 lines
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

use std::rc::Rc;
use std::sync::Arc;

use bytes::Bytes;

use super::{
    DataType, Date, Decimal, F32, F64, Fields, Int256, Interval, JsonbRef, JsonbVal, Serial,
    StructType, Time, Timestamp, Timestamptz,
};

/// A trait for all physical types that can be associated with a [`DataType`].
///
/// This is also a helper for [`Fields`](derive@crate::types::Fields) derive macro.
pub trait WithDataType {
    /// Returns the most obvious [`DataType`] for the rust type.
    fn default_data_type() -> DataType;
}

impl<T> WithDataType for Option<T>
where
    T: WithDataType,
{
    fn default_data_type() -> DataType {
        T::default_data_type()
    }
}

macro_rules! impl_with_data_type {
    ($t:ty, $val:expr) => {
        impl WithDataType for $t {
            fn default_data_type() -> DataType {
                $val
            }
        }

        impl<'a> WithDataType for &'a $t {
            fn default_data_type() -> DataType {
                $val
            }
        }

        impl<'a> WithDataType for &'a mut $t {
            fn default_data_type() -> DataType {
                $val
            }
        }

        impl WithDataType for Box<$t> {
            fn default_data_type() -> DataType {
                $val
            }
        }

        impl WithDataType for Rc<$t> {
            fn default_data_type() -> DataType {
                $val
            }
        }

        impl WithDataType for Arc<$t> {
            fn default_data_type() -> DataType {
                $val
            }
        }
    };
}

impl_with_data_type!(bool, DataType::Boolean);
impl_with_data_type!(i16, DataType::Int16);
impl_with_data_type!(i32, DataType::Int32);
impl_with_data_type!(i64, DataType::Int64);
impl_with_data_type!(Int256, DataType::Int256);
impl_with_data_type!(f32, DataType::Float32);
impl_with_data_type!(F32, DataType::Float32);
impl_with_data_type!(f64, DataType::Float64);
impl_with_data_type!(F64, DataType::Float64);
impl_with_data_type!(rust_decimal::Decimal, DataType::Decimal);
impl_with_data_type!(Decimal, DataType::Decimal);
impl_with_data_type!(Serial, DataType::Serial);

impl WithDataType for &str {
    fn default_data_type() -> DataType {
        DataType::Varchar
    }
}

impl_with_data_type!(char, DataType::Varchar);
impl_with_data_type!(String, DataType::Varchar);
impl_with_data_type!(Date, DataType::Date);
impl_with_data_type!(Time, DataType::Time);
impl_with_data_type!(Timestamp, DataType::Timestamp);
impl_with_data_type!(Timestamptz, DataType::Timestamptz);
impl_with_data_type!(Interval, DataType::Interval);
impl_with_data_type!(Vec<u8>, DataType::Bytea);
impl_with_data_type!(Bytes, DataType::Bytea);
impl_with_data_type!(JsonbVal, DataType::Jsonb);

impl WithDataType for JsonbRef<'_> {
    fn default_data_type() -> DataType {
        DataType::Jsonb
    }
}

impl<T> WithDataType for Vec<T>
where
    T: WithDataType,
{
    fn default_data_type() -> DataType {
        DataType::List(Box::new(T::default_data_type()))
    }
}

impl<T> WithDataType for [T]
where
    T: WithDataType,
{
    fn default_data_type() -> DataType {
        DataType::List(Box::new(T::default_data_type()))
    }
}

impl<T> WithDataType for T
where
    T: Fields,
{
    fn default_data_type() -> DataType {
        DataType::Struct(StructType::new(T::fields()))
    }
}

```

## High-Level Overview

This file (`with_data_type.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 144
- Total characters: 3906
- Identifiers found: 15

### Extracted Identifiers

The following 15 identifiers were extracted from this file:

- `DataType`
- `JsonbRef`
- `JsonbVal`
- `List`
- `RisingWave`
- `Struct`
- `StructType`
- `WithDataType`
- `default_data_type`
- `fields`
- `for`
- `impl_with_data_type`
- `macro_rules`
- `new`
- `rust_decimal`

## Code Structure

### Functions/Methods (13 found)

- `default_data_type()`
- `default_data_type()`
- `default_data_type()`
- `default_data_type()`
- `default_data_type()`
- `default_data_type()`
- `default_data_type()`
- `default_data_type()`
- `default_data_type()`
- `default_data_type()`
- `default_data_type()`
- `default_data_type()`
- `default_data_type()`

### Types/Classes (2 found)

- `for`
- `WithDataType`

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

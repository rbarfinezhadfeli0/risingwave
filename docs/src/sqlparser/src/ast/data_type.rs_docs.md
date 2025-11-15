# Documentation: data_type.rs

## File Metadata
- **Path:** `src/sqlparser/src/ast/data_type.rs`
- **Type:** .rs
- **Size:** 4734 characters, 146 lines
- **Language:** RS

## Original Source

```rs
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

#[cfg(not(feature = "std"))]
use alloc::boxed::Box;
use core::fmt;

#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};

use crate::ast::{Ident, ObjectName, display_comma_separated};

/// SQL data types
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
#[cfg_attr(feature = "serde", derive(Serialize, Deserialize))]
pub enum DataType {
    /// Fixed-length character type e.g. CHAR(10)
    Char(Option<u64>),
    /// Variable-length character type.
    /// We diverge from postgres by disallowing Varchar(n).
    Varchar,
    /// Uuid type
    Uuid,
    /// Decimal type with optional precision and scale e.g. DECIMAL(10,2)
    Decimal(Option<u64>, Option<u64>),
    /// Floating point with optional precision e.g. FLOAT(8)
    Float(Option<u64>),
    /// SMALLINT (int2)
    SmallInt,
    /// INTEGER (int4)
    Int,
    /// BIGINT (int8)
    BigInt,
    /// Floating point e.g. REAL
    Real,
    /// Double e.g. DOUBLE PRECISION
    Double,
    /// Boolean
    Boolean,
    /// Date
    Date,
    /// Time with optional time zone
    Time(bool),
    /// Timestamp with optional time zone
    Timestamp(bool),
    /// Interval
    Interval,
    /// Regclass used in postgresql serial
    Regclass,
    /// Regproc used in postgresql function
    Regproc,
    /// Text
    Text,
    /// Bytea
    Bytea,
    /// JSONB
    Jsonb,
    /// Custom type such as enums
    Custom(ObjectName),
    /// Arrays
    Array(Box<DataType>),
    /// Structs
    Struct(Vec<StructField>),
    /// Map(key_type, value_type)
    Map(Box<(DataType, DataType)>),
}

impl fmt::Display for DataType {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            DataType::Char(size) => format_type_with_optional_length(f, "CHAR", size),
            DataType::Varchar => write!(f, "CHARACTER VARYING"),
            DataType::Uuid => write!(f, "UUID"),
            DataType::Decimal(precision, scale) => {
                if let Some(scale) = scale {
                    write!(f, "NUMERIC({},{})", precision.unwrap(), scale)
                } else {
                    format_type_with_optional_length(f, "NUMERIC", precision)
                }
            }
            DataType::Float(size) => format_type_with_optional_length(f, "FLOAT", size),
            DataType::SmallInt => {
                write!(f, "SMALLINT")
            }
            DataType::Int => write!(f, "INT"),
            DataType::BigInt => write!(f, "BIGINT"),
            DataType::Real => write!(f, "REAL"),
            DataType::Double => write!(f, "DOUBLE"),
            DataType::Boolean => write!(f, "BOOLEAN"),
            DataType::Date => write!(f, "DATE"),
            DataType::Time(tz) => write!(f, "TIME{}", if *tz { " WITH TIME ZONE" } else { "" }),
            DataType::Timestamp(tz) => {
                write!(f, "TIMESTAMP{}", if *tz { " WITH TIME ZONE" } else { "" })
            }
            DataType::Interval => write!(f, "INTERVAL"),
            DataType::Regclass => write!(f, "REGCLASS"),
            DataType::Regproc => write!(f, "REGPROC"),
            DataType::Text => write!(f, "TEXT"),
            DataType::Bytea => write!(f, "BYTEA"),
            DataType::Jsonb => write!(f, "JSONB"),
            DataType::Array(ty) => write!(f, "{}[]", ty),
            DataType::Custom(ty) => write!(f, "{}", ty),
            DataType::Struct(defs) => {
                write!(f, "STRUCT<{}>", display_comma_separated(defs))
            }
            DataType::Map(kv) => {
                write!(f, "MAP({},{})", kv.0, kv.1)
            }
        }
    }
}

fn format_type_with_optional_length(
    f: &mut fmt::Formatter<'_>,
    sql_type: &'static str,
    len: &Option<u64>,
) -> fmt::Result {
    write!(f, "{}", sql_type)?;
    if let Some(len) = len {
        write!(f, "({})", len)?;
    }
    Ok(())
}

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
#[cfg_attr(feature = "serde", derive(Serialize, Deserialize))]
pub struct StructField {
    pub name: Ident,
    pub data_type: DataType,
}

impl fmt::Display for StructField {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{} {}", self.name, self.data_type)
    }
}

```

## High-Level Overview

This file (`data_type.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 146
- Total characters: 4734
- Identifiers found: 41

### Extracted Identifiers

The following 41 identifiers were extracted from this file:

- `Array`
- `BIGINT`
- `BigInt`
- `CHAR`
- `Char`
- `Custom`
- `DECIMAL`
- `DataType`
- `Decimal`
- `FLOAT`
- `Float`
- `INTEGER`
- `MAP`
- `Map`
- `NUMERIC`
- `ObjectName`
- `PartialEq`
- `Regproc`
- `SMALLINT`
- `SmallInt`
- `Some`
- `Struct`
- `StructField`
- `Time`
- `Timestamp`
- `Uuid`
- `Varchar`
- `cfg`
- `cfg_attr`
- `data_type`
- `derive`
- `display_comma_separated`
- `fmt`
- `format_type_with_optional_length`
- `key_type`
- `not`
- `sql_type`
- `such`
- `unwrap`
- `value_type`
- `with`

## Code Structure

### Functions/Methods (3 found)

- `fmt()`
- `format_type_with_optional_length()`
- `fmt()`

### Types/Classes (2 found)

- `DataType`
- `StructField`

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

# Documentation: utils.rs

## File Metadata
- **Path:** `src/connector/codec/tests/integration_tests/utils.rs`
- **Type:** .rs
- **Size:** 6155 characters, 175 lines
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

pub use expect_test::{Expect, expect};
pub use itertools::Itertools;
pub use risingwave_common::catalog::Field;
use risingwave_common::types::{
    DataType, Datum, DatumCow, DatumRef, ScalarImpl, ScalarRefImpl, ToDatumRef,
};

/// More concise display for `DataType`, to use in tests.
pub struct DataTypeTestDisplay<'a>(pub &'a DataType);

impl std::fmt::Debug for DataTypeTestDisplay<'_> {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self.0 {
            DataType::Struct(s) => {
                if s.len() == 1 {
                    // avoid multiline display for single field struct
                    let (name, ty) = s.iter().next().unwrap();
                    return write!(f, "Struct {{ {}: {:?} }}", name, &DataTypeTestDisplay(ty));
                }

                let mut f = f.debug_struct("Struct");
                for (name, ty) in s.iter() {
                    f.field(name, &DataTypeTestDisplay(ty));
                }
                f.finish()?;
                Ok(())
            }
            DataType::List(t) => {
                if t.is_struct() {
                    f.debug_tuple("List")
                        .field(&DataTypeTestDisplay(t))
                        .finish()
                } else {
                    write!(f, "List({:?})", &DataTypeTestDisplay(t))
                }
            }
            DataType::Map(m) => {
                write!(
                    f,
                    "Map({:?},{:?})",
                    &DataTypeTestDisplay(m.key()),
                    &DataTypeTestDisplay(m.value())
                )
            }
            _ => {
                // do not use alternative display for simple types
                write!(f, "{:?}", self.0)
            }
        }
    }
}

/// More concise display for `ScalarRefImpl`, to use in tests.
pub struct ScalarRefImplTestDisplay<'a>(pub ScalarRefImpl<'a>);

impl std::fmt::Debug for ScalarRefImplTestDisplay<'_> {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self.0 {
            ScalarRefImpl::Struct(s) => {
                if s.iter_fields_ref().len() == 1 {
                    // avoid multiline display for single field struct
                    let field = s.iter_fields_ref().next().unwrap();
                    return write!(f, "StructValue({:#?})", &DatumRefTestDisplay(field));
                }

                let mut f = f.debug_tuple("StructValue");
                for field in s.iter_fields_ref() {
                    f.field(&DatumRefTestDisplay(field));
                }
                f.finish()?;
                Ok(())
            }
            ScalarRefImpl::List(l) => f
                .debug_list()
                .entries(l.iter().map(DatumRefTestDisplay))
                .finish(),
            ScalarRefImpl::Map(m) => f
                .debug_list()
                .entries(m.inner().iter().map(DatumRefTestDisplay))
                .finish(),
            ScalarRefImpl::Jsonb(j) => {
                let compact_str = format!("{}", j);
                if compact_str.len() > 50 {
                    write!(f, "Jsonb({:#?})", jsonbb::ValueRef::from(j))
                } else {
                    write!(f, "Jsonb({:#})", j)
                }
            }
            _ => {
                // do not use alternative display for simple types
                write!(f, "{:?}", self.0)
            }
        }
    }
}

/// More concise display for `ScalarImpl`, to use in tests.
pub struct ScalarImplTestDisplay<'a>(pub &'a ScalarImpl);

impl std::fmt::Debug for ScalarImplTestDisplay<'_> {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        ScalarRefImplTestDisplay(self.0.as_scalar_ref_impl()).fmt(f)
    }
}

/// More concise display for `DatumRef`, to use in tests.
pub struct DatumRefTestDisplay<'a>(pub DatumRef<'a>);

impl std::fmt::Debug for DatumRefTestDisplay<'_> {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self.0 {
            Some(scalar) => ScalarRefImplTestDisplay(scalar).fmt(f),
            None => write!(f, "null"),
        }
    }
}

/// More concise display for `Datum`, to use in tests.
pub struct DatumTestDisplay<'a>(pub &'a Datum);

impl std::fmt::Debug for DatumTestDisplay<'_> {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        DatumRefTestDisplay(self.0.to_datum_ref()).fmt(f)
    }
}

/// More concise display for `DatumCow`, to use in tests.
pub struct DatumCowTestDisplay<'a>(pub &'a DatumCow<'a>);

impl std::fmt::Debug for DatumCowTestDisplay<'_> {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self.0 {
            DatumCow::Borrowed(datum_ref) => {
                // don't use debug_tuple to avoid extra newline
                write!(f, "Borrowed(")?;
                DatumRefTestDisplay(*datum_ref).fmt(f)?;
                write!(f, ")")?;
            }
            DatumCow::Owned(datum) => {
                write!(f, "Owned(")?;
                DatumTestDisplay(datum).fmt(f)?;
                write!(f, ")")?;
            }
        }
        Ok(())
    }
}

/// More concise display for `Field`, to use in tests.
pub struct FieldTestDisplay<'a>(pub &'a Field);

impl std::fmt::Debug for FieldTestDisplay<'_> {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        let Field { data_type, name } = &self.0;

        write!(f, "{name}: {:#?}", DataTypeTestDisplay(data_type))?;

        Ok(())
    }
}

```

## High-Level Overview

This file (`utils.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 175
- Total characters: 6155
- Identifiers found: 50

### Extracted Identifiers

The following 50 identifiers were extracted from this file:

- `Borrowed`
- `DataType`
- `DataTypeTestDisplay`
- `DatumCow`
- `DatumCowTestDisplay`
- `DatumRef`
- `DatumRefTestDisplay`
- `DatumTestDisplay`
- `FieldTestDisplay`
- `Jsonb`
- `List`
- `Map`
- `Owned`
- `RisingWave`
- `ScalarImpl`
- `ScalarImplTestDisplay`
- `ScalarRefImpl`
- `ScalarRefImplTestDisplay`
- `Some`
- `Struct`
- `StructValue`
- `ToDatumRef`
- `ValueRef`
- `as_scalar_ref_impl`
- `compact_str`
- `data_type`
- `datum_ref`
- `debug_list`
- `debug_struct`
- `debug_tuple`
- `entries`
- `expect_test`
- `field`
- `finish`
- `fmt`
- `for`
- `from`
- `inner`
- `is_struct`
- `iter`
- `iter_fields_ref`
- `key`
- `len`
- `let`
- `map`
- `next`
- `risingwave_common`
- `to_datum_ref`
- `unwrap`
- `value`

## Code Structure

### Functions/Methods (7 found)

- `fmt()`
- `fmt()`
- `fmt()`
- `fmt()`
- `fmt()`
- `fmt()`
- `fmt()`

### Types/Classes (9 found)

- `DataTypeTestDisplay`
- `let`
- `ScalarRefImplTestDisplay`
- `let`
- `ScalarImplTestDisplay`
- `DatumRefTestDisplay`
- `DatumTestDisplay`
- `DatumCowTestDisplay`
- `FieldTestDisplay`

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

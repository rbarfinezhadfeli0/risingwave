# Documentation: to_jsonb.rs

## File Metadata
- **Path:** `src/expr/impl/src/scalar/to_jsonb.rs`
- **Type:** .rs
- **Size:** 7946 characters, 268 lines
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

use std::fmt::Debug;

use jsonbb::Builder;
use risingwave_common::types::{
    DataType, Date, Decimal, F32, F64, Int256Ref, Interval, JsonbRef, JsonbVal, ListRef, MapRef,
    ScalarRefImpl, Serial, StructRef, Time, Timestamp, Timestamptz, ToText,
};
use risingwave_common::util::iter_util::ZipEqDebug;
use risingwave_expr::expr::Context;
use risingwave_expr::{ExprError, Result, function};

#[function("to_jsonb(*) -> jsonb")]
fn to_jsonb(input: Option<impl ToJsonb>, ctx: &Context) -> Result<JsonbVal> {
    let mut builder = Builder::default();
    input.add_to(&ctx.arg_types[0], &mut builder)?;
    Ok(builder.finish().into())
}

/// Values that can be converted to JSONB.
///
/// This trait is implemented for all scalar reference types.
pub trait ToJsonb {
    fn add_to(self, data_type: &DataType, builder: &mut Builder) -> Result<()>;
}

impl<T: ToJsonb> ToJsonb for Option<T> {
    fn add_to(self, data_type: &DataType, builder: &mut Builder) -> Result<()> {
        match self {
            Some(inner) => inner.add_to(data_type, builder),
            None => {
                builder.add_null();
                Ok(())
            }
        }
    }
}

impl ToJsonb for ScalarRefImpl<'_> {
    fn add_to(self, ty: &DataType, builder: &mut Builder) -> Result<()> {
        use ScalarRefImpl::*;
        match self {
            Int16(v) => v.add_to(ty, builder),
            Int32(v) => v.add_to(ty, builder),
            Int64(v) => v.add_to(ty, builder),
            Int256(v) => v.add_to(ty, builder),
            Float32(v) => v.add_to(ty, builder),
            Float64(v) => v.add_to(ty, builder),
            Utf8(v) => v.add_to(ty, builder),
            Bool(v) => v.add_to(ty, builder),
            Decimal(v) => v.add_to(ty, builder),
            Interval(v) => v.add_to(ty, builder),
            Date(v) => v.add_to(ty, builder),
            Time(v) => v.add_to(ty, builder),
            Timestamp(v) => v.add_to(ty, builder),
            Jsonb(v) => v.add_to(ty, builder),
            Serial(v) => v.add_to(ty, builder),
            Bytea(v) => v.add_to(ty, builder),
            Timestamptz(v) => v.add_to(ty, builder),
            Struct(v) => v.add_to(ty, builder),
            List(v) => v.add_to(ty, builder),
            Map(v) => v.add_to(ty, builder),
        }
    }
}

impl ToJsonb for bool {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        builder.add_bool(self);
        Ok(())
    }
}

impl ToJsonb for i16 {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        builder.add_i64(self as _);
        Ok(())
    }
}

impl ToJsonb for i32 {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        builder.add_i64(self as _);
        Ok(())
    }
}

impl ToJsonb for i64 {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        builder.add_i64(self as _);
        Ok(())
    }
}

impl ToJsonb for F32 {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        if self.0 == f32::INFINITY {
            builder.add_string("Infinity");
        } else if self.0 == f32::NEG_INFINITY {
            builder.add_string("-Infinity");
        } else if self.0.is_nan() {
            builder.add_string("NaN");
        } else {
            builder.add_f64(self.0 as f64);
        }
        Ok(())
    }
}

impl ToJsonb for F64 {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        if self.0 == f64::INFINITY {
            builder.add_string("Infinity");
        } else if self.0 == f64::NEG_INFINITY {
            builder.add_string("-Infinity");
        } else if self.0.is_nan() {
            builder.add_string("NaN");
        } else {
            builder.add_f64(self.0);
        }
        Ok(())
    }
}

impl ToJsonb for Decimal {
    fn add_to(self, t: &DataType, builder: &mut Builder) -> Result<()> {
        let res: F64 = self
            .try_into()
            .map_err(|_| ExprError::CastOutOfRange("IEEE 754 double"))?;
        res.add_to(t, builder)?;
        Ok(())
    }
}

impl ToJsonb for Int256Ref<'_> {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        builder.display(ToTextDisplay(self));
        Ok(())
    }
}

impl ToJsonb for &str {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        builder.add_string(self);
        Ok(())
    }
}

impl ToJsonb for &[u8] {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        builder.display(ToTextDisplay(self));
        Ok(())
    }
}

impl ToJsonb for Date {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        builder.display(ToTextDisplay(self));
        Ok(())
    }
}

impl ToJsonb for Time {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        builder.display(ToTextDisplay(self));
        Ok(())
    }
}

impl ToJsonb for Interval {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        builder.display(ToTextDisplay(self));
        Ok(())
    }
}

impl ToJsonb for Timestamp {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        builder.display(format_args!("{}T{}", self.0.date(), self.0.time()));
        Ok(())
    }
}

impl ToJsonb for Timestamptz {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        let instant_local = self.to_datetime_utc();
        builder.display(instant_local.to_rfc3339().as_str());
        Ok(())
    }
}

impl ToJsonb for Serial {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        builder.display(ToTextDisplay(self));
        Ok(())
    }
}

impl ToJsonb for JsonbRef<'_> {
    fn add_to(self, _: &DataType, builder: &mut Builder) -> Result<()> {
        builder.add_value(self.into());
        Ok(())
    }
}

impl ToJsonb for ListRef<'_> {
    fn add_to(self, data_type: &DataType, builder: &mut Builder) -> Result<()> {
        let elem_type = data_type.as_list_element_type();
        builder.begin_array();
        for value in self.iter() {
            value.add_to(elem_type, builder)?;
        }
        builder.end_array();
        Ok(())
    }
}

impl ToJsonb for MapRef<'_> {
    fn add_to(self, data_type: &DataType, builder: &mut Builder) -> Result<()> {
        let value_type = data_type.as_map().value();
        builder.begin_object();
        for (k, v) in self.iter() {
            // XXX: is to_text here reasonable?
            builder.add_string(&k.to_text());
            v.add_to(value_type, builder)?;
        }
        builder.end_object();
        Ok(())
    }
}

impl ToJsonb for StructRef<'_> {
    fn add_to(self, data_type: &DataType, builder: &mut Builder) -> Result<()> {
        builder.begin_object();
        for (value, (field_name, field_type)) in self
            .iter_fields_ref()
            .zip_eq_debug(data_type.as_struct().iter())
        {
            builder.add_string(field_name);
            value.add_to(field_type, builder)?;
        }
        builder.end_object();
        Ok(())
    }
}

/// A wrapper type to implement `Display` for `ToText`.
pub struct ToTextDisplay<T>(pub T);

impl<T: ToText> std::fmt::Display for ToTextDisplay<T> {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        self.0.write(f)
    }
}

```

## High-Level Overview

This file (`to_jsonb.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 268
- Total characters: 7946
- Identifiers found: 82

### Extracted Identifiers

The following 82 identifiers were extracted from this file:

- `Bool`
- `Bytea`
- `CastOutOfRange`
- `DataType`
- `Date`
- `Decimal`
- `ExprError`
- `Float32`
- `Float64`
- `Int16`
- `Int256`
- `Int32`
- `Int64`
- `Interval`
- `Jsonb`
- `JsonbRef`
- `JsonbVal`
- `List`
- `ListRef`
- `Map`
- `MapRef`
- `RisingWave`
- `ScalarRefImpl`
- `Serial`
- `Some`
- `Struct`
- `StructRef`
- `Time`
- `Timestamp`
- `Timestamptz`
- `ToJsonb`
- `ToText`
- `ToTextDisplay`
- `Utf8`
- `ZipEqDebug`
- `add_bool`
- `add_f64`
- `add_i64`
- `add_null`
- `add_string`
- `add_to`
- `add_value`
- `arg_types`
- `as_list_element_type`
- `as_map`
- `as_str`
- `as_struct`
- `begin_array`
- `begin_object`
- `data_type`

_(... and 32 more)_

## Code Structure

### Functions/Methods (25 found)

- `to_jsonb()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `add_to()`
- `fmt()`

### Types/Classes (3 found)

- `is`
- `ToJsonb`
- `ToTextDisplay`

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

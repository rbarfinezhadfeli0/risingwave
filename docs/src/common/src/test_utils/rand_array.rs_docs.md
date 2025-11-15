# Documentation: rand_array.rs

## File Metadata
- **Path:** `src/common/src/test_utils/rand_array.rs`
- **Type:** .rs
- **Size:** 6048 characters, 222 lines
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

//! Contains helper methods for generating random arrays in tests.
//!
//! Use [`seed_rand_array`] to generate an random array.

use std::sync::Arc;

use chrono::Datelike;
use rand::distr::StandardUniform;
use rand::prelude::Distribution;
use rand::rngs::SmallRng;
use rand::{Rng, SeedableRng};

use crate::array::{Array, ArrayBuilder, ArrayRef, ListValue, MapValue, StructValue};
use crate::types::{
    DataType, Date, Decimal, Int256, Interval, JsonbVal, MapType, NativeType, Scalar, Serial, Time,
    Timestamp, Timestamptz,
};

pub trait RandValue {
    fn rand_value<R: Rng>(rand: &mut R) -> Self;
}

impl<T> RandValue for T
where
    T: NativeType,
    StandardUniform: Distribution<T>,
{
    fn rand_value<R: Rng>(rand: &mut R) -> Self {
        rand.random()
    }
}

impl RandValue for Box<str> {
    fn rand_value<R: Rng>(rand: &mut R) -> Self {
        let len = rand.random_range(1..=10);
        // `rand.random:::<char>` create a random Unicode scalar value.
        (0..len)
            .map(|_| rand.random::<char>())
            .collect::<String>()
            .into_boxed_str()
    }
}

impl RandValue for Box<[u8]> {
    fn rand_value<R: Rng>(rand: &mut R) -> Self {
        let len = rand.random_range(1..=10);
        (0..len)
            .map(|_| rand.random::<char>())
            .collect::<String>()
            .into_bytes()
            .into()
    }
}

impl RandValue for Decimal {
    fn rand_value<R: Rng>(rand: &mut R) -> Self {
        Decimal::try_from((rand.random::<u32>() as f64) + 0.1f64).unwrap()
    }
}

impl RandValue for Interval {
    fn rand_value<R: Rng>(rand: &mut R) -> Self {
        let months = rand.random_range(0..100);
        let days = rand.random_range(0..200);
        let usecs = rand.random_range(0..100_000);
        Interval::from_month_day_usec(months, days, usecs)
    }
}

impl RandValue for Date {
    fn rand_value<R: Rng>(rand: &mut R) -> Self {
        let max_day = chrono::NaiveDate::MAX.num_days_from_ce();
        let min_day = chrono::NaiveDate::MIN.num_days_from_ce();
        let days = rand.random_range(min_day..=max_day);
        Date::with_days_since_ce(days).unwrap()
    }
}

impl RandValue for Time {
    fn rand_value<R: Rng>(rand: &mut R) -> Self {
        let hour = rand.random_range(0..24);
        let min = rand.random_range(0..60);
        let sec = rand.random_range(0..60);
        let nano = rand.random_range(0..1_000_000_000);
        Time::from_hms_nano_uncheck(hour, min, sec, nano)
    }
}

impl RandValue for Timestamp {
    fn rand_value<R: Rng>(rand: &mut R) -> Self {
        Timestamp::new(Date::rand_value(rand).0.and_time(Time::rand_value(rand).0))
    }
}

impl RandValue for Timestamptz {
    fn rand_value<R: Rng>(rand: &mut R) -> Self {
        Timestamptz::from_micros(rand.random())
    }
}

impl RandValue for bool {
    fn rand_value<R: Rng>(rand: &mut R) -> Self {
        rand.random::<bool>()
    }
}

impl RandValue for Serial {
    fn rand_value<R: Rng>(rand: &mut R) -> Self {
        // TODO(peng), serial should be in format of RowId
        i64::rand_value(rand).into()
    }
}

impl RandValue for Int256 {
    fn rand_value<R: Rng>(rand: &mut R) -> Self {
        let mut bytes = [0u8; 32];
        rand.fill_bytes(&mut bytes);
        Int256::from_ne_bytes(bytes)
    }
}

impl RandValue for JsonbVal {
    fn rand_value<R: rand::Rng>(_rand: &mut R) -> Self {
        JsonbVal::null()
    }
}

impl RandValue for StructValue {
    fn rand_value<R: rand::Rng>(_rand: &mut R) -> Self {
        StructValue::new(vec![])
    }
}

impl RandValue for ListValue {
    fn rand_value<R: rand::Rng>(rand: &mut R) -> Self {
        ListValue::from_iter([rand.random::<i16>()])
    }
}

impl RandValue for MapValue {
    fn rand_value<R: Rng>(_rand: &mut R) -> Self {
        // dummy value
        MapValue::from_entries(ListValue::empty(&DataType::Struct(
            MapType::struct_type_for_map(DataType::Varchar, DataType::Varchar),
        )))
    }
}

pub fn rand_array<A, R>(rand: &mut R, size: usize, null_ratio: f64) -> A
where
    A: Array,
    R: Rng,
    A::OwnedItem: RandValue,
{
    let mut builder = A::Builder::new(size);
    for _ in 0..size {
        let is_null = rand.random_bool(null_ratio);
        if is_null {
            builder.append_null();
        } else {
            let value = A::OwnedItem::rand_value(rand);
            builder.append(Some(value.as_scalar_ref()));
        }
    }

    builder.finish()
}

pub fn seed_rand_array<A>(size: usize, seed: u64, null_ratio: f64) -> A
where
    A: Array,
    A::OwnedItem: RandValue,
{
    let mut rand = SmallRng::seed_from_u64(seed);
    rand_array(&mut rand, size, null_ratio)
}

pub fn seed_rand_array_ref<A>(size: usize, seed: u64, null_ratio: f64) -> ArrayRef
where
    A: Array,
    A::OwnedItem: RandValue,
{
    let array: A = seed_rand_array(size, seed, null_ratio);
    Arc::new(array.into())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::for_all_variants;

    #[test]
    fn test_create_array() {
        macro_rules! gen_rand_array {
            ($( { $data_type:ident, $variant_name:ident, $suffix_name:ident, $scalar:ty, $scalar_ref:ty, $array:ty, $builder:ty } ),*) => {
            $(
                {
                    let array = seed_rand_array::<$array>(10, 1024, 0.5);
                    assert_eq!(10, array.len());
                }
            )*
        };
    }

        for_all_variants! { gen_rand_array }
    }
}

```

## High-Level Overview

This file (`rand_array.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 222
- Total characters: 6048
- Identifiers found: 67

### Extracted Identifiers

The following 67 identifiers were extracted from this file:

- `ArrayBuilder`
- `ArrayRef`
- `DataType`
- `JsonbVal`
- `ListValue`
- `MapType`
- `MapValue`
- `NaiveDate`
- `NativeType`
- `OwnedItem`
- `RandValue`
- `RisingWave`
- `RowId`
- `SeedableRng`
- `SmallRng`
- `Some`
- `StandardUniform`
- `Struct`
- `StructValue`
- `TODO`
- `and_time`
- `append`
- `append_null`
- `as_scalar_ref`
- `assert_eq`
- `cfg`
- `data_type`
- `empty`
- `fill_bytes`
- `finish`
- `for_all_variants`
- `from_entries`
- `from_hms_nano_uncheck`
- `from_iter`
- `from_micros`
- `from_month_day_usec`
- `from_ne_bytes`
- `gen_rand_array`
- `into`
- `into_boxed_str`
- `into_bytes`
- `is_null`
- `len`
- `macro_rules`
- `map`
- `max_day`
- `min_day`
- `new`
- `null`
- `null_ratio`

_(... and 17 more)_

## Code Structure

### Functions/Methods (21 found)

- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_value()`
- `rand_array()`
- `seed_rand_array()`
- `seed_rand_array_ref()`
- `test_create_array()`

### Types/Classes (1 found)

- `RandValue`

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

# Documentation: decimal_array.rs

## File Metadata
- **Path:** `src/common/src/array/decimal_array.rs`
- **Type:** .rs
- **Size:** 4435 characters, 137 lines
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

use super::{PrimitiveArray, PrimitiveArrayBuilder};
use crate::types::Decimal;

pub type DecimalArray = PrimitiveArray<Decimal>;
pub type DecimalArrayBuilder = PrimitiveArrayBuilder<Decimal>;

#[cfg(test)]
mod tests {
    use std::hash::Hash;
    use std::str::FromStr;

    use itertools::Itertools;

    use super::*;
    use crate::array::{Array, ArrayBuilder, ArrayImpl, NULL_VAL_FOR_HASH};
    use crate::util::iter_util::ZipEqFast;

    #[test]
    fn test_decimal_builder() {
        let v = (0..1000).map(Decimal::from).collect_vec();
        let mut builder = DecimalArrayBuilder::new(0);
        for i in &v {
            builder.append(Some(*i));
        }
        let a = builder.finish();
        let res = v.iter().zip_eq_fast(a.iter()).all(|(a, b)| Some(*a) == b);
        assert!(res);
    }

    #[test]
    fn test_decimal_array_to_protobuf() {
        let input = vec![
            Some(Decimal::from_str("1.01").unwrap()),
            Some(Decimal::from_str("2.02").unwrap()),
            None,
            Some(Decimal::from_str("4.04").unwrap()),
            None,
            Some(Decimal::NegativeInf),
            Some(Decimal::PositiveInf),
            Some(Decimal::NaN),
        ];

        let array = DecimalArray::from_iter(&input);
        let prost_array = array.to_protobuf();

        assert_eq!(prost_array.values.len(), 1);

        let decoded_array = ArrayImpl::from_protobuf(&prost_array, 8)
            .unwrap()
            .into_decimal();

        assert!(array.iter().eq(decoded_array.iter()));
    }

    #[test]
    fn test_decimal_array_hash() {
        use std::hash::BuildHasher;

        use super::super::test_util::{hash_finish, test_hash};

        const ARR_NUM: usize = 3;
        const ARR_LEN: usize = 270;
        let vecs: [Vec<Option<Decimal>>; ARR_NUM] = [
            (0..ARR_LEN)
                .map(|x| match x % 2 {
                    0 => Some(Decimal::from(0)),
                    1 => None,
                    _ => unreachable!(),
                })
                .collect_vec(),
            (0..ARR_LEN)
                .map(|x| match x % 3 {
                    0 => Some(Decimal::from(0)),
                    #[expect(clippy::approx_constant)]
                    1 => Decimal::try_from(3.14).ok(),
                    2 => None,
                    _ => unreachable!(),
                })
                .collect_vec(),
            (0..ARR_LEN)
                .map(|x| match x % 5 {
                    0 => Some(Decimal::from(0)),
                    1 => Some(Decimal::from(123)),
                    #[expect(clippy::approx_constant)]
                    2 => Decimal::try_from(3.1415926).ok(),
                    #[expect(clippy::approx_constant)]
                    3 => Decimal::try_from(3.14).ok(),
                    4 => None,
                    _ => unreachable!(),
                })
                .collect_vec(),
        ];

        let arrs = vecs
            .iter()
            .map(|v| {
                let mut builder = DecimalArrayBuilder::new(0);
                for i in v {
                    builder.append(*i);
                }
                builder.finish()
            })
            .collect_vec();

        let hasher_builder = twox_hash::xxhash64::RandomState::default();
        let mut states = vec![hasher_builder.build_hasher(); ARR_LEN];
        vecs.iter().for_each(|v| {
            v.iter()
                .zip_eq_fast(&mut states)
                .for_each(|(x, state)| match x {
                    Some(inner) => inner.hash(state),
                    None => NULL_VAL_FOR_HASH.hash(state),
                })
        });
        let hashes = hash_finish(&states[..]);

        let count = hashes.iter().counts().len();
        assert_eq!(count, 30);

        test_hash(arrs, hashes, hasher_builder);
    }
}

```

## High-Level Overview

This file (`decimal_array.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 137
- Total characters: 4435
- Identifiers found: 51

### Extracted Identifiers

The following 51 identifiers were extracted from this file:

- `ArrayBuilder`
- `ArrayImpl`
- `BuildHasher`
- `DecimalArray`
- `DecimalArrayBuilder`
- `FromStr`
- `NegativeInf`
- `PositiveInf`
- `PrimitiveArray`
- `PrimitiveArrayBuilder`
- `RandomState`
- `RisingWave`
- `Some`
- `ZipEqFast`
- `all`
- `append`
- `approx_constant`
- `assert_eq`
- `build_hasher`
- `cfg`
- `collect_vec`
- `counts`
- `decoded_array`
- `default`
- `expect`
- `finish`
- `for_each`
- `from`
- `from_iter`
- `from_protobuf`
- `from_str`
- `hash`
- `hash_finish`
- `hasher_builder`
- `into_decimal`
- `iter`
- `iter_util`
- `len`
- `map`
- `new`
- `prost_array`
- `test_decimal_array_hash`
- `test_decimal_array_to_protobuf`
- `test_decimal_builder`
- `test_hash`
- `test_util`
- `to_protobuf`
- `try_from`
- `twox_hash`
- `unwrap`

_(... and 1 more)_

## Code Structure

### Functions/Methods (3 found)

- `test_decimal_builder()`
- `test_decimal_array_to_protobuf()`
- `test_decimal_array_hash()`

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

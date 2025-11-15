# Documentation: utils.rs

## File Metadata
- **Path:** `src/connector/codec/src/decoder/utils.rs`
- **Type:** .rs
- **Size:** 3292 characters, 99 lines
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

use num_bigint::{BigInt, Sign};

use super::{AccessResult, bail_uncategorized};

pub fn scaled_bigint_to_rust_decimal(
    value: BigInt,
    scale: usize,
) -> AccessResult<rust_decimal::Decimal> {
    let (sign, bytes) = value.to_bytes_be();
    let negative = sign == Sign::Minus;
    let (lo, mid, hi) = extract_decimal(bytes)?;

    Ok(rust_decimal::Decimal::from_parts(
        lo,
        mid,
        hi,
        negative,
        scale as u32,
    ))
}

/// Converts a Rust Decimal back to a `BigInt` with scale for Avro encoding
pub fn rust_decimal_to_scaled_bigint(
    decimal: rust_decimal::Decimal,
    expect_scale: usize,
) -> Result<Vec<u8>, String> {
    let mantissa = decimal.mantissa();
    let scale = decimal.scale();
    let big_decimal = bigdecimal::BigDecimal::from((mantissa, scale as i64));
    let scaled_big_decimal = big_decimal.with_scale(expect_scale as i64);
    let (scaled_big_int, _) = scaled_big_decimal.as_bigint_and_scale();

    Ok(scaled_big_int.to_signed_bytes_be())
}

fn extract_decimal(bytes: Vec<u8>) -> AccessResult<(u32, u32, u32)> {
    match bytes.len() {
        len @ 0..=4 => {
            let mut pad = vec![0; 4 - len];
            pad.extend_from_slice(&bytes);
            let lo = u32::from_be_bytes(pad.try_into().unwrap());
            Ok((lo, 0, 0))
        }
        len @ 5..=8 => {
            let zero_len = 8 - len;
            let mid_end = 4 - zero_len;

            let mut pad = vec![0; zero_len];
            pad.extend_from_slice(&bytes[..mid_end]);
            let mid = u32::from_be_bytes(pad.try_into().unwrap());

            let lo = u32::from_be_bytes(bytes[mid_end..].to_owned().try_into().unwrap());
            Ok((lo, mid, 0))
        }
        len @ 9..=12 => {
            let zero_len = 12 - len;
            let hi_end = 4 - zero_len;
            let mid_end = hi_end + 4;

            let mut pad = vec![0; zero_len];
            pad.extend_from_slice(&bytes[..hi_end]);
            let hi = u32::from_be_bytes(pad.try_into().unwrap());

            let mid = u32::from_be_bytes(bytes[hi_end..mid_end].to_owned().try_into().unwrap());

            let lo = u32::from_be_bytes(bytes[mid_end..].to_owned().try_into().unwrap());
            Ok((lo, mid, hi))
        }
        _ => bail_uncategorized!("invalid decimal bytes length {}", bytes.len()),
    }
}

#[cfg(test)]
mod tests {

    #[test]
    fn test_extract_decimal() {
        let decimal_max = rust_decimal::Decimal::MAX; // 79228162514264337593543950335
        let decimal_min = rust_decimal::Decimal::MIN; // -79228162514264337593543950335

        println!("decimal_max: {}", decimal_max);
        println!("decimal_min: {}", decimal_min);
    }
}

```

## High-Level Overview

This file (`utils.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 99
- Total characters: 3292
- Identifiers found: 36

### Extracted Identifiers

The following 36 identifiers were extracted from this file:

- `AccessResult`
- `BigDecimal`
- `BigInt`
- `RisingWave`
- `as_bigint_and_scale`
- `bail_uncategorized`
- `big_decimal`
- `cfg`
- `decimal_max`
- `decimal_min`
- `expect_scale`
- `extend_from_slice`
- `extract_decimal`
- `from`
- `from_be_bytes`
- `from_parts`
- `hi_end`
- `len`
- `let`
- `mantissa`
- `mid_end`
- `num_bigint`
- `rust_decimal`
- `rust_decimal_to_scaled_bigint`
- `scale`
- `scaled_big_decimal`
- `scaled_big_int`
- `scaled_bigint_to_rust_decimal`
- `test_extract_decimal`
- `to_bytes_be`
- `to_owned`
- `to_signed_bytes_be`
- `try_into`
- `unwrap`
- `with_scale`
- `zero_len`

## Code Structure

### Functions/Methods (4 found)

- `scaled_bigint_to_rust_decimal()`
- `rust_decimal_to_scaled_bigint()`
- `extract_decimal()`
- `test_extract_decimal()`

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

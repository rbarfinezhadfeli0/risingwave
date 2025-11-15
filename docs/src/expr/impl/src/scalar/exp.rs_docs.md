# Documentation: exp.rs

## File Metadata
- **Path:** `src/expr/impl/src/scalar/exp.rs`
- **Type:** .rs
- **Size:** 3831 characters, 134 lines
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

use num_traits::Zero;
use risingwave_common::types::{Decimal, F64, FloatExt};
use risingwave_expr::{ExprError, Result, function};

fn err_logarithm_input() -> ExprError {
    ExprError::InvalidParam {
        name: "input",
        reason: "cannot take logarithm of zero or a negative number".into(),
    }
}

#[function("exp(float8) -> float8")]
pub fn exp_f64(input: F64) -> Result<F64> {
    // The cases where the exponent value is Inf or NaN can be handled explicitly and without
    // evaluating the `exp` operation.
    if input.is_nan() {
        Ok(input)
    } else if input.is_infinite() {
        if input.is_sign_negative() {
            Ok(0.into())
        } else {
            Ok(input)
        }
    } else {
        let res = input.exp();

        // If the argument passed to `exp` is not `inf` or `-inf` then a result that is `inf` or `0`
        // means that the operation had an overflow or an underflow, and the appropriate
        // error should be returned.
        if res.is_infinite() {
            Err(ExprError::NumericOverflow)
        } else if res.is_zero() {
            Err(ExprError::NumericUnderflow)
        } else {
            Ok(res)
        }
    }
}

#[function("ln(float8) -> float8")]
pub fn ln_f64(input: F64) -> Result<F64> {
    if input.0 <= 0.0 {
        return Err(err_logarithm_input());
    }
    Ok(input.ln())
}

#[function("log10(float8) -> float8")]
pub fn log10_f64(input: F64) -> Result<F64> {
    if input.0 <= 0.0 {
        return Err(err_logarithm_input());
    }
    Ok(input.log10())
}

#[function("exp(decimal) -> decimal")]
pub fn exp_decimal(input: Decimal) -> Result<Decimal> {
    input.checked_exp().ok_or(ExprError::NumericOverflow)
}

#[function("ln(decimal) -> decimal")]
pub fn ln_decimal(input: Decimal) -> Result<Decimal> {
    input.checked_ln().ok_or_else(err_logarithm_input)
}

#[function("log10(decimal) -> decimal")]
pub fn log10_decimal(input: Decimal) -> Result<Decimal> {
    input.checked_log10().ok_or_else(err_logarithm_input)
}

#[cfg(test)]
mod tests {
    use risingwave_common::types::F64;
    use risingwave_expr::ExprError;

    use super::exp_f64;

    #[test]
    fn legal_input() {
        let res = exp_f64(0.0.into()).unwrap();
        assert_eq!(res, F64::from(1.0));
    }

    #[test]
    fn underflow() {
        let res = exp_f64((-1000.0).into()).unwrap_err();
        match res {
            ExprError::NumericUnderflow => (),
            _ => panic!("Expected ExprError::FloatUnderflow"),
        }
    }

    #[test]
    fn overflow() {
        let res = exp_f64(1000.0.into()).unwrap_err();
        match res {
            ExprError::NumericOverflow => (),
            _ => panic!("Expected ExprError::FloatUnderflow"),
        }
    }

    #[test]
    fn nan() {
        let res = exp_f64(f64::NAN.into()).unwrap();
        assert_eq!(res, F64::from(f64::NAN));

        let res = exp_f64((-f64::NAN).into()).unwrap();
        assert_eq!(res, F64::from(-f64::NAN));
    }

    #[test]
    fn infinity() {
        let res = exp_f64(f64::INFINITY.into()).unwrap();
        assert_eq!(res, F64::from(f64::INFINITY));

        let res = exp_f64(f64::NEG_INFINITY.into()).unwrap();
        assert_eq!(res, F64::from(0.0));
    }
}

```

## High-Level Overview

This file (`exp.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 134
- Total characters: 3831
- Identifiers found: 41

### Extracted Identifiers

The following 41 identifiers were extracted from this file:

- `Err`
- `ExprError`
- `FloatExt`
- `FloatUnderflow`
- `InvalidParam`
- `NumericOverflow`
- `NumericUnderflow`
- `RisingWave`
- `assert_eq`
- `cfg`
- `checked_exp`
- `checked_ln`
- `checked_log10`
- `err_logarithm_input`
- `exp`
- `exp_decimal`
- `exp_f64`
- `from`
- `function`
- `infinity`
- `into`
- `is_infinite`
- `is_nan`
- `is_sign_negative`
- `is_zero`
- `legal_input`
- `ln_decimal`
- `ln_f64`
- `log10`
- `log10_decimal`
- `log10_f64`
- `nan`
- `num_traits`
- `ok_or`
- `ok_or_else`
- `overflow`
- `risingwave_common`
- `risingwave_expr`
- `underflow`
- `unwrap`
- `unwrap_err`

## Code Structure

### Functions/Methods (12 found)

- `err_logarithm_input()`
- `exp_f64()`
- `ln_f64()`
- `log10_f64()`
- `exp_decimal()`
- `ln_decimal()`
- `log10_decimal()`
- `legal_input()`
- `underflow()`
- `overflow()`
- `nan()`
- `infinity()`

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

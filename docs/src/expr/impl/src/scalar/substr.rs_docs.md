# Documentation: substr.rs

## File Metadata
- **Path:** `src/expr/impl/src/scalar/substr.rs`
- **Type:** .rs
- **Size:** 3760 characters, 124 lines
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

use std::fmt::Write;

use risingwave_expr::{ExprError, Result, function};

#[function("substr(varchar, int4) -> varchar")]
pub fn substr_start(s: &str, start: i32, writer: &mut impl Write) -> Result<()> {
    let skip = start.saturating_sub(1).max(0) as usize;

    let substr = s.chars().skip(skip);
    for char in substr {
        writer.write_char(char).unwrap();
    }

    Ok(())
}

#[function("substr(bytea, int4) -> bytea")]
pub fn substr_start_bytea(s: &[u8], start: i32) -> Box<[u8]> {
    let skip = start.saturating_sub(1).max(0) as usize;

    s.iter().copied().skip(skip).collect()
}

fn convert_args(start: i32, count: i32) -> Result<(usize, usize)> {
    if count < 0 {
        return Err(ExprError::InvalidParam {
            name: "length",
            reason: "negative substring length not allowed".into(),
        });
    }

    let skip = start.saturating_sub(1).max(0) as usize;
    let take = if start >= 1 {
        count as usize
    } else {
        count.saturating_add(start.saturating_sub(1)).max(0) as usize
    };

    // The returned args may still go out of bounds.
    // So `skip` and `take` on iterator is safer than `[skip..(skip+take)]`
    Ok((skip, take))
}

#[function("substr(varchar, int4, int4) -> varchar")]
pub fn substr_start_for(s: &str, start: i32, count: i32, writer: &mut impl Write) -> Result<()> {
    let (skip, take) = convert_args(start, count)?;

    let substr = s.chars().skip(skip).take(take);
    for char in substr {
        writer.write_char(char).unwrap();
    }

    Ok(())
}

#[function("substr(bytea, int4, int4) -> bytea")]
pub fn substr_start_for_bytea(s: &[u8], start: i32, count: i32) -> Result<Box<[u8]>> {
    let (skip, take) = convert_args(start, count)?;

    Ok(s.iter().copied().skip(skip).take(take).collect())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_substr() -> Result<()> {
        let s = "cxscgccdd";
        let us = "上海自来水来自海上";

        let cases = [
            (s, 4, None, "cgccdd"),
            (s, 4, Some(-2), "[unused result]"),
            (s, 4, Some(2), "cg"),
            (s, -1, Some(-5), "[unused result]"),
            (s, -1, Some(0), ""),
            (s, -1, Some(1), ""),
            (s, -1, Some(2), ""),
            (s, -1, Some(3), "c"),
            (s, -1, Some(5), "cxs"),
            // Unicode test
            (us, 1, Some(3), "上海自"),
            (us, 3, Some(3), "自来水"),
            (us, 6, Some(2), "来自"),
            (us, 6, Some(100), "来自海上"),
            (us, 6, None, "来自海上"),
            ("Mér", 1, Some(2), "Mé"),
        ];

        for (s, off, len, expected) in cases {
            let mut writer = String::new();
            match len {
                Some(len) => {
                    let result = substr_start_for(s, off, len, &mut writer);
                    if len < 0 {
                        assert!(result.is_err());
                        continue;
                    } else {
                        result?
                    }
                }
                None => substr_start(s, off, &mut writer)?,
            }
            assert_eq!(writer, expected);
        }
        Ok(())
    }
}

```

## High-Level Overview

This file (`substr.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 124
- Total characters: 3760
- Identifiers found: 33

### Extracted Identifiers

The following 33 identifiers were extracted from this file:

- `Err`
- `ExprError`
- `InvalidParam`
- `RisingWave`
- `Some`
- `assert_eq`
- `cfg`
- `chars`
- `collect`
- `convert_args`
- `copied`
- `for`
- `function`
- `into`
- `is_err`
- `iter`
- `let`
- `max`
- `new`
- `risingwave_expr`
- `saturating_add`
- `saturating_sub`
- `skip`
- `substr`
- `substr_start`
- `substr_start_bytea`
- `substr_start_for`
- `substr_start_for_bytea`
- `take`
- `test`
- `test_substr`
- `unwrap`
- `write_char`

## Code Structure

### Functions/Methods (6 found)

- `substr_start()`
- `substr_start_bytea()`
- `convert_args()`
- `substr_start_for()`
- `substr_start_for_bytea()`
- `test_substr()`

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

# Documentation: trim.rs

## File Metadata
- **Path:** `src/expr/impl/src/scalar/trim.rs`
- **Type:** .rs
- **Size:** 4894 characters, 152 lines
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

use risingwave_expr::function;

#[function("trim(varchar) -> varchar")]
pub fn trim(s: &str, writer: &mut impl Write) {
    writer.write_str(s.trim()).unwrap();
}

/// Note: the behavior of `ltrim` in `PostgreSQL` and `trim_start` (or `trim_left`) in Rust
/// are actually different when the string is in right-to-left languages like Arabic or Hebrew.
/// Since we would like to simplify the implementation, currently we omit this case.
#[function("ltrim(varchar) -> varchar")]
pub fn ltrim(s: &str, writer: &mut impl Write) {
    writer.write_str(s.trim_start()).unwrap();
}

/// Note: the behavior of `rtrim` in `PostgreSQL` and `trim_end` (or `trim_right`) in Rust
/// are actually different when the string is in right-to-left languages like Arabic or Hebrew.
/// Since we would like to simplify the implementation, currently we omit this case.
#[function("rtrim(varchar) -> varchar")]
pub fn rtrim(s: &str, writer: &mut impl Write) {
    writer.write_str(s.trim_end()).unwrap();
}

#[function("trim(varchar, varchar) -> varchar")]
pub fn trim_characters(s: &str, characters: &str, writer: &mut impl Write) {
    let pattern = |c| characters.chars().any(|ch| ch == c);
    // We remark that feeding a &str and a slice of chars into trim_left/right_matches
    // means different, one is matching with the entire string and the other one is matching
    // with any char in the slice.
    writer.write_str(s.trim_matches(pattern)).unwrap();
}

#[function("ltrim(varchar, varchar) -> varchar")]
pub fn ltrim_characters(s: &str, characters: &str, writer: &mut impl Write) {
    let pattern = |c| characters.chars().any(|ch| ch == c);
    writer.write_str(s.trim_start_matches(pattern)).unwrap();
}

#[function("rtrim(varchar, varchar) -> varchar")]
pub fn rtrim_characters(s: &str, characters: &str, writer: &mut impl Write) {
    let pattern = |c| characters.chars().any(|ch| ch == c);
    writer.write_str(s.trim_end_matches(pattern)).unwrap();
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_trim() {
        let cases = [
            (" Hello\tworld\t", "Hello\tworld"),
            (" 空I ❤️ databases空 ", "空I ❤️ databases空"),
        ];

        for (s, expected) in cases {
            let mut writer = String::new();
            trim(s, &mut writer);
            assert_eq!(writer, expected);
        }
    }

    #[test]
    fn test_ltrim() {
        let cases = [
            (" \tHello\tworld\t", "Hello\tworld\t"),
            (" \t空I ❤️ databases空 ", "空I ❤️ databases空 "),
        ];

        for (s, expected) in cases {
            let mut writer = String::new();
            ltrim(s, &mut writer);
            assert_eq!(writer, expected);
        }
    }

    #[test]
    fn test_rtrim() {
        let cases = [
            (" \tHello\tworld\t ", " \tHello\tworld"),
            (" \t空I ❤️ databases空\t ", " \t空I ❤️ databases空"),
        ];

        for (s, expected) in cases {
            let mut writer = String::new();
            rtrim(s, &mut writer);
            assert_eq!(writer, expected);
        }
    }

    #[test]
    fn test_trim_characters() {
        let cases = [
            ("Hello world", "Hdl", "ello wor"),
            ("abcde", "aae", "bcd"),
            ("zxy", "yxz", ""),
        ];

        for (s, characters, expected) in cases {
            let mut writer = String::new();
            trim_characters(s, characters, &mut writer);
            assert_eq!(writer, expected);
        }
    }

    #[test]
    fn test_ltrim_characters() {
        let cases = [
            ("Hello world", "Hdl", "ello world"),
            ("abcde", "aae", "bcde"),
            ("zxy", "yxz", ""),
        ];

        for (s, characters, expected) in cases {
            let mut writer = String::new();
            ltrim_characters(s, characters, &mut writer);
            assert_eq!(writer, expected);
        }
    }

    #[test]
    fn test_rtrim_characters() {
        let cases = [
            ("Hello world", "Hdl", "Hello wor"),
            ("abcde", "aae", "abcd"),
            ("zxy", "yxz", ""),
        ];

        for (s, characters, expected) in cases {
            let mut writer = String::new();
            rtrim_characters(s, characters, &mut writer);
            assert_eq!(writer, expected);
        }
    }
}

```

## High-Level Overview

This file (`trim.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 152
- Total characters: 4894
- Identifiers found: 31

### Extracted Identifiers

The following 31 identifiers were extracted from this file:

- `RisingWave`
- `any`
- `assert_eq`
- `cfg`
- `chars`
- `for`
- `function`
- `ltrim`
- `ltrim_characters`
- `new`
- `right_matches`
- `risingwave_expr`
- `rtrim`
- `rtrim_characters`
- `test_ltrim`
- `test_ltrim_characters`
- `test_rtrim`
- `test_rtrim_characters`
- `test_trim`
- `test_trim_characters`
- `trim`
- `trim_characters`
- `trim_end`
- `trim_end_matches`
- `trim_left`
- `trim_matches`
- `trim_right`
- `trim_start`
- `trim_start_matches`
- `unwrap`
- `write_str`

## Code Structure

### Functions/Methods (12 found)

- `trim()`
- `ltrim()`
- `rtrim()`
- `trim_characters()`
- `ltrim_characters()`
- `rtrim_characters()`
- `test_trim()`
- `test_ltrim()`
- `test_rtrim()`
- `test_trim_characters()`
- `test_ltrim_characters()`
- `test_rtrim_characters()`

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

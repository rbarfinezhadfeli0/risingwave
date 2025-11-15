# Documentation: utils.rs

## File Metadata
- **Path:** `src/expr/macro/src/utils.rs`
- **Type:** .rs
- **Size:** 3244 characters, 100 lines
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

use proc_macro2::Ident;
use syn::spanned::Spanned;
use syn::{Token, VisRestricted, Visibility};

/// Convert a string from `snake_case` to `CamelCase`.
pub fn to_camel_case(input: &str) -> String {
    input
        .split('_')
        .map(|word| {
            let mut chars = word.chars();
            match chars.next() {
                None => String::new(),
                Some(first_char) => {
                    format!("{}{}", first_char.to_uppercase(), chars.as_str())
                }
            }
        })
        .collect()
}

pub(crate) fn extend_vis_with_super(vis: Visibility) -> Visibility {
    let Visibility::Restricted(vis) = vis else {
        return vis;
    };
    let VisRestricted {
        pub_token,
        paren_token,
        mut in_token,
        mut path,
    } = vis;
    let first_segment = path.segments.first_mut().unwrap();
    if first_segment.ident == "self" {
        *first_segment = Ident::new("super", first_segment.span()).into();
    } else if first_segment.ident == "super" {
        let span = first_segment.span();
        path.segments.insert(0, Ident::new("super", span).into());
        in_token.get_or_insert(Token![in](in_token.span()));
    }
    Visibility::Restricted(VisRestricted {
        pub_token,
        paren_token,
        in_token,
        path,
    })
}

#[cfg(test)]
mod tests {
    use quote::ToTokens;
    use syn::Visibility;

    use crate::utils::extend_vis_with_super;

    #[test]
    fn test_extend_vis_with_super() {
        let cases = [
            ("pub", "pub"),
            ("pub(crate)", "pub(crate)"),
            ("pub(self)", "pub(super)"),
            ("pub(super)", "pub(in super::super)"),
            ("pub(in self)", "pub(in super)"),
            (
                "pub(in self::context::data)",
                "pub(in super::context::data)",
            ),
            (
                "pub(in super::context::data)",
                "pub(in super::super::context::data)",
            ),
            ("pub(in crate::func::impl_)", "pub(in crate::func::impl_)"),
            (
                "pub(in ::risingwave_expr::func::impl_)",
                "pub(in ::risingwave_expr::func::impl_)",
            ),
        ];
        for (input, expected) in cases {
            let input: Visibility = syn::parse_str(input).unwrap();
            let expected: Visibility = syn::parse_str(expected).unwrap();
            let output = extend_vis_with_super(input);
            let expected = expected.into_token_stream().to_string();
            let output = output.into_token_stream().to_string();
            assert_eq!(expected, output);
        }
    }
}

```

## High-Level Overview

This file (`utils.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 100
- Total characters: 3244
- Identifiers found: 37

### Extracted Identifiers

The following 37 identifiers were extracted from this file:

- `CamelCase`
- `Restricted`
- `RisingWave`
- `Some`
- `ToTokens`
- `VisRestricted`
- `as_str`
- `assert_eq`
- `cfg`
- `chars`
- `collect`
- `extend_vis_with_super`
- `first_char`
- `first_mut`
- `first_segment`
- `for`
- `get_or_insert`
- `in_token`
- `insert`
- `into`
- `into_token_stream`
- `map`
- `new`
- `next`
- `paren_token`
- `parse_str`
- `pub`
- `pub_token`
- `risingwave_expr`
- `snake_case`
- `span`
- `split`
- `test_extend_vis_with_super`
- `to_camel_case`
- `to_string`
- `to_uppercase`
- `unwrap`

## Code Structure

### Functions/Methods (3 found)

- `to_camel_case()`
- `extend_vis_with_super()`
- `test_extend_vis_with_super()`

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

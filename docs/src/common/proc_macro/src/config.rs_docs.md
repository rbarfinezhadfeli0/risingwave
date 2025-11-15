# Documentation: config.rs

## File Metadata
- **Path:** `src/common/proc_macro/src/config.rs`
- **Type:** .rs
- **Size:** 3233 characters, 100 lines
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

use bae::FromAttributes;
use proc_macro_error::{ResultExt, abort};
use proc_macro2::TokenStream;
use quote::quote;
use syn::DeriveInput;

#[derive(FromAttributes)]
pub struct OverrideOpts {
    /// The path to the field to override.
    pub path: syn::Expr,

    /// Whether to override the field only if it is absent in the config.
    ///
    /// This requires the field to be an `Option`.
    pub if_absent: Option<()>,
}

// TODO(bugen): the implementation is not robust but it works for now.
fn type_is_option(ty: &syn::Type) -> bool {
    if let syn::Type::Path(syn::TypePath { path, .. }) = ty {
        if let Some(segment) = path.segments.last() {
            if segment.ident == "Option" {
                return true;
            }
        }
    }
    false
}

#[cfg_attr(coverage, coverage(off))]
pub fn produce_override_config(input: DeriveInput) -> TokenStream {
    let syn::Data::Struct(syn::DataStruct { fields, .. }) = input.data else {
        abort!(input, "Only struct is supported");
    };

    let mut override_stmts = Vec::new();

    for field in fields {
        let field_type_is_option = type_is_option(&field.ty);
        let field_ident = field.ident;

        // Allow multiple `override_opts` attributes on a field.
        for attr in &field.attrs {
            let attributes = OverrideOpts::try_from_attributes(std::slice::from_ref(attr))
                .expect_or_abort("Failed to parse attribute");
            let Some(OverrideOpts { path, if_absent }) = attributes else {
                // Ignore attributes that are not `override_opts`.
                continue;
            };

            // Use `into` to support `Option` target fields.
            let mut override_stmt = if field_type_is_option {
                quote! {
                    if let Some(v) = self.#field_ident.clone() {
                        config.#path = v.into();
                    }
                }
            } else {
                quote! {
                    config.#path = self.#field_ident.clone().into();
                }
            };

            if if_absent.is_some() {
                override_stmt = quote! {
                    if config.#path.is_none() {
                        #override_stmt
                    }
                }
            }

            override_stmts.push(override_stmt);
        }
    }

    let struct_ident = input.ident;

    quote! {
        impl ::risingwave_common::config::OverrideConfig for #struct_ident {
            fn r#override(&self, config: &mut ::risingwave_common::config::RwConfig) {
                #(#override_stmts)*
            }
        }
    }
}

```

## High-Level Overview

This file (`config.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 100
- Total characters: 3233
- Identifiers found: 39

### Extracted Identifiers

The following 39 identifiers were extracted from this file:

- `DataStruct`
- `DeriveInput`
- `FromAttributes`
- `OverrideConfig`
- `OverrideOpts`
- `Path`
- `ResultExt`
- `RisingWave`
- `RwConfig`
- `Some`
- `Struct`
- `TODO`
- `TokenStream`
- `TypePath`
- `cfg_attr`
- `clone`
- `coverage`
- `derive`
- `expect_or_abort`
- `field_ident`
- `field_type_is_option`
- `from_ref`
- `if_absent`
- `into`
- `is_none`
- `is_some`
- `last`
- `new`
- `override`
- `override_opts`
- `override_stmt`
- `override_stmts`
- `proc_macro_error`
- `produce_override_config`
- `push`
- `risingwave_common`
- `struct_ident`
- `try_from_attributes`
- `type_is_option`

## Code Structure

### Functions/Methods (3 found)

- `type_is_option()`
- `produce_override_config()`
- `r()`

### Types/Classes (2 found)

- `OverrideOpts`
- `is`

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

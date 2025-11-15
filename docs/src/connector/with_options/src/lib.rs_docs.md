# Documentation: lib.rs

## File Metadata
- **Path:** `src/connector/with_options/src/lib.rs`
- **Type:** .rs
- **Size:** 3419 characters, 88 lines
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

use proc_macro::TokenStream;
use quote::quote;
use syn::{DeriveInput, parse_macro_input};

/// Annotates that the struct represents the `WITH` properties for a connector.
/// This implements a marker trait `WithOptions`.
/// It's also used to generate the `with_option_*.yaml` files.
///
/// ## Notes about how to define property structs
///
/// ### Prefer strongly-typed fields
///
/// Avoid using `HashMap` with `#[serde(flatten)]` to include all unknown fields.
/// Declare all fields explicitly instead.
///
/// The only exception now is CDC, which needs to pass a lot of options as-is to Debezium.
///
/// ### Common struct
///
/// When there are some fields can be grouped together, and/or can be shared by source and sink,
/// or by multiple connectors, define a struct for them and use the common struct as a
/// `#[serde(flatten)]` field.
///
/// Add `#[derive(WithOptions)]` to both the outer and the inner struct.
///
/// Avoid using nested `#[serde(flatten)]` field in the common struct,
/// because this will lead to unexpected serde behaviors.
/// Put all flatten fields in the top-level struct instead.
#[proc_macro_derive(WithOptions, attributes(with_option))]
pub fn derive_helper_attr(input: TokenStream) -> TokenStream {
    let input = parse_macro_input!(input as DeriveInput);

    let fields = match input.data {
        syn::Data::Struct(ref data) => match data.fields {
            syn::Fields::Named(ref fields) => &fields.named,
            _ => return quote! { compile_error!("WithOptions can only be derived for structs with named fields"); }.into(),
        },
        _ => return quote! { compile_error!("WithOptions can only be derived for structs"); }.into(),
    };

    let mut assert_impls = vec![];

    for field in fields {
        let field_name = field.ident.as_ref().unwrap();

        assert_impls.push(quote!(
            crate::with_options::WithOptions::assert_receiver_is_with_options(&self.#field_name);
        ))
    }

    let struct_name = input.ident;
    // This macro is only be expected to used in risingwave_connector. This trait is also defined there.
    if input.generics.params.is_empty() {
        quote! {
            impl crate::with_options::WithOptions for #struct_name {
                fn assert_receiver_is_with_options(&self) {
                    #(#assert_impls)*
                }
            }
        }
        .into()
    } else {
        // Note: CDC properties have generics.
        let (impl_generics, ty_generics, where_clause) = input.generics.split_for_impl();
        quote! {
            impl #impl_generics crate::with_options::WithOptions for #struct_name #ty_generics #where_clause {
                fn assert_receiver_is_with_options(&self) {
                    #(#assert_impls)*
                }
            }
        }.into()
    }
}

```

## High-Level Overview

This file (`lib.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 88
- Total characters: 3419
- Identifiers found: 35

### Extracted Identifiers

The following 35 identifiers were extracted from this file:

- `DeriveInput`
- `HashMap`
- `Named`
- `RisingWave`
- `Struct`
- `TokenStream`
- `WithOptions`
- `as_ref`
- `assert_impls`
- `assert_receiver_is_with_options`
- `attributes`
- `compile_error`
- `derive`
- `derive_helper_attr`
- `field_name`
- `for`
- `impl_generics`
- `instead`
- `into`
- `is_empty`
- `let`
- `parse_macro_input`
- `proc_macro`
- `proc_macro_derive`
- `push`
- `represents`
- `risingwave_connector`
- `serde`
- `split_for_impl`
- `struct_name`
- `ty_generics`
- `unwrap`
- `where_clause`
- `with_option`
- `with_options`

## Code Structure

### Functions/Methods (3 found)

- `derive_helper_attr()`
- `assert_receiver_is_with_options()`
- `assert_receiver_is_with_options()`

### Types/Classes (5 found)

- `represents`
- `for`
- `as`
- `instead`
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

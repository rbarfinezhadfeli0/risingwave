# Documentation: config_doc.rs

## File Metadata
- **Path:** `src/common/proc_macro/src/config_doc.rs`
- **Type:** .rs
- **Size:** 5130 characters, 166 lines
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

use itertools::Itertools;
use quote::quote;
use syn::{Attribute, Data, DataStruct, DeriveInput, Field, Fields};

pub fn generate_config_doc_fn(input: DeriveInput) -> proc_macro2::TokenStream {
    let mut doc = StructFieldDocs::new();

    let struct_name = input.ident;
    match input.data {
        Data::Struct(ref data) => doc.extract_field_docs(data),
        _ => panic!("This macro only supports structs"),
    };

    let vec_fields = doc.token_vec_fields();
    let call_nested_fields = doc.token_call_nested_fields();
    quote! {
        impl #struct_name {
            pub fn config_docs(name: String, docs: &mut std::collections::BTreeMap<String, Vec<(String, String)>>) {
                docs.insert(name.clone(), #vec_fields);
                #call_nested_fields;
            }
        }
    }
}

fn extract_comment(attrs: &Vec<Attribute>) -> String {
    attrs
        .iter()
        .filter_map(|attr| {
            if let Ok(meta) = attr.parse_meta() {
                if meta.path().is_ident("doc") {
                    if let syn::Meta::NameValue(syn::MetaNameValue {
                        lit: syn::Lit::Str(comment),
                        ..
                    }) = meta
                    {
                        return Some(comment.value());
                    }
                }
            }
            None
        })
        .filter_map(|comment| {
            let trimmed = comment.trim();
            if trimmed.is_empty() {
                None
            } else {
                Some(trimmed.to_owned())
            }
        })
        .join(" ")
}

fn is_nested_config_field(field: &Field) -> bool {
    field.attrs.iter().any(|attr| {
        if let Some(attr_name) = attr.path.get_ident() {
            attr_name == "config_doc" && attr.tokens.to_string() == "(nested)"
        } else {
            false
        }
    })
}

fn is_omitted_config_field(field: &Field) -> bool {
    field.attrs.iter().any(|attr| {
        if let Some(attr_name) = attr.path.get_ident() {
            attr_name == "config_doc" && attr.tokens.to_string() == "(omitted)"
        } else {
            false
        }
    })
}

fn field_name(f: &Field) -> String {
    f.ident
        .as_ref()
        .expect("field name should not be empty")
        .to_string()
}

struct StructFieldDocs {
    // Fields that require recursively retrieving their field docs.
    nested_fields: Vec<(String, syn::Type)>,

    fields: Vec<(String, String)>,
}

impl StructFieldDocs {
    fn new() -> Self {
        Self {
            nested_fields: vec![],
            fields: vec![],
        }
    }

    fn extract_field_docs(&mut self, data: &DataStruct) {
        match &data.fields {
            Fields::Named(fields) => {
                self.fields = fields
                    .named
                    .iter()
                    .filter_map(|field| {
                        if is_omitted_config_field(field) {
                            return None;
                        }
                        if is_nested_config_field(field) {
                            self.nested_fields
                                .push((field_name(field), field.ty.clone()));
                            return None;
                        }
                        let field_name = field.ident.as_ref()?.to_string();
                        let rustdoc = extract_comment(&field.attrs);
                        Some((field_name, rustdoc))
                    })
                    .collect_vec();
            }
            _ => unreachable!("field should be named"),
        }
    }

    fn token_vec_fields(&self) -> proc_macro2::TokenStream {
        let token_fields: Vec<proc_macro2::TokenStream> = self
            .fields
            .iter()
            .map(|(name, doc)| {
                quote! { (#name.to_string(), #doc.to_string()) }
            })
            .collect();

        quote! {
            vec![#(#token_fields),*]
        }
    }

    fn token_call_nested_fields(&self) -> proc_macro2::TokenStream {
        let tokens: Vec<proc_macro2::TokenStream> = self
            .nested_fields
            .iter()
            .map(|(ident, ty)| {
                quote! {
                    if name.is_empty() {
                        #ty::config_docs(#ident.to_string(), docs);
                    } else {
                        #ty::config_docs(format!("{}.{}", name, #ident), docs);
                    }
                }
            })
            .collect();
        quote! { #(#tokens)* }
    }
}

```

## High-Level Overview

This file (`config_doc.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 166
- Total characters: 5130
- Identifiers found: 49

### Extracted Identifiers

The following 49 identifiers were extracted from this file:

- `DataStruct`
- `DeriveInput`
- `MetaNameValue`
- `NameValue`
- `Named`
- `RisingWave`
- `Some`
- `Str`
- `Struct`
- `StructFieldDocs`
- `TokenStream`
- `any`
- `as_ref`
- `attr_name`
- `call_nested_fields`
- `clone`
- `collect`
- `collect_vec`
- `config_doc`
- `config_docs`
- `expect`
- `extract_comment`
- `extract_field_docs`
- `field_name`
- `filter_map`
- `generate_config_doc_fn`
- `get_ident`
- `insert`
- `is_empty`
- `is_ident`
- `is_nested_config_field`
- `is_omitted_config_field`
- `iter`
- `join`
- `map`
- `nested_fields`
- `new`
- `parse_meta`
- `path`
- `push`
- `struct_name`
- `to_owned`
- `to_string`
- `token_call_nested_fields`
- `token_fields`
- `token_vec_fields`
- `trim`
- `value`
- `vec_fields`

## Code Structure

### Functions/Methods (10 found)

- `generate_config_doc_fn()`
- `config_docs()`
- `extract_comment()`
- `is_nested_config_field()`
- `is_omitted_config_field()`
- `field_name()`
- `new()`
- `extract_field_docs()`
- `token_vec_fields()`
- `token_call_nested_fields()`

### Types/Classes (1 found)

- `StructFieldDocs`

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

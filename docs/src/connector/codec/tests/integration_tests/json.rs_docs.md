# Documentation: json.rs

## File Metadata
- **Path:** `src/connector/codec/tests/integration_tests/json.rs`
- **Type:** .rs
- **Size:** 6602 characters, 231 lines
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

use std::fs;

use risingwave_connector_codec::JsonSchema;
use url::Url;

use crate::utils::{FieldTestDisplay, *};

#[tokio::test]
async fn test_json_schema_parse() {
    let test_id_type_file_path = fs::canonicalize("tests/test_data/id_type.json")
        .unwrap()
        .to_string_lossy()
        .to_string();
    let test_id_type_http_url = "https://gist.githubusercontent.com/yuhao-su/a1b23e4073b4f1ca4e614c89a785575d/raw/ec8ccd6b3bcf6fafe5c57173a4fdf4129c63625d/idType.txt";

    let schema = format!(
        r##" {{
          "$schema": "http://json-schema.org/draft-07/schema#",
          "type": "object",
          "definitions": {{
            "stringType": {{
              "type": "string"
            }},
            "marketObj": {{
              "type": "object",
              "additionalProperties": {{
                "$ref": "{test_id_type_http_url}#/definitions/idType"
              }}
            }},
            "marketArray": {{
              "type": "object",
              "additionalProperties": {{
                "type": "array",
                "items": {{
                  "type": "string"
                }}
              }}
            }},
            "recurrentType": {{
              "type": "object",
              "properties": {{
                "id": {{
                  "$ref": "file://{test_id_type_file_path}#/definitions/idType"
                }},
                "next": {{
                  "$ref": "file://{test_id_type_file_path}#/definitions/recurrentType"
                }}
              }}
            }}
          }},
          "properties": {{
            "id": {{
              "$ref": "file://{test_id_type_file_path}#/definitions/idType"
            }},
            "name": {{
              "$ref": "#/definitions/marketObj",
              "description": "Name of the market subject"
            }},
            "cats": {{
              "$ref": "#/definitions/marketArray"
            }},
            "meta": {{
              "type": "object",
              "properties": {{
                "active": {{
                  "$ref": "#/definitions/marketObj"
                }},
                "tags": {{
                  "$ref": "#/definitions/marketArray"
                }}
              }}
            }},
            "recurrent": {{
              "$ref": "#/definitions/recurrentType"
            }}
          }},
          "required": [
            "id",
            "name"
          ]
        }}"##
    );

    let mut json_schema = JsonSchema::parse_str(&schema).unwrap();

    let columns = json_schema
        .json_schema_to_columns(Url::parse("http://test_schema_uri.test").unwrap())
        .await
        .unwrap();
    let column_display = columns.iter().map(FieldTestDisplay).collect_vec();

    expect![[r#"
        {
          "$schema": "http://json-schema.org/draft-07/schema#",
          "definitions": {
            "marketArray": {
              "additionalProperties": {
                "items": {
                  "type": "string"
                },
                "type": "array"
              },
              "type": "object"
            },
            "marketObj": {
              "additionalProperties": {
                "type": "string"
              },
              "type": "object"
            },
            "recurrentType": {
              "properties": {
                "id": {
                  "type": "string"
                },
                "next": {
                  "properties": {
                    "id": {
                      "type": "string"
                    },
                    "next": {}
                  },
                  "type": "object"
                }
              },
              "type": "object"
            },
            "stringType": {
              "type": "string"
            }
          },
          "properties": {
            "cats": {
              "additionalProperties": {
                "items": {
                  "type": "string"
                },
                "type": "array"
              },
              "type": "object"
            },
            "id": {
              "type": "string"
            },
            "meta": {
              "properties": {
                "active": {
                  "additionalProperties": {
                    "type": "string"
                  },
                  "type": "object"
                },
                "tags": {
                  "additionalProperties": {
                    "items": {
                      "type": "string"
                    },
                    "type": "array"
                  },
                  "type": "object"
                }
              },
              "type": "object"
            },
            "name": {
              "additionalProperties": {
                "type": "string"
              },
              "type": "object"
            },
            "recurrent": {
              "properties": {
                "id": {
                  "type": "string"
                },
                "next": {
                  "properties": {
                    "id": {
                      "type": "string"
                    },
                    "next": {}
                  },
                  "type": "object"
                }
              },
              "type": "object"
            }
          },
          "required": [
            "id",
            "name"
          ],
          "type": "object"
        }"#]]
    .assert_eq(&serde_json::to_string_pretty(&json_schema.0).unwrap());

    expect![[r#"
        [
            cats: Jsonb,
            id: Varchar,
            meta: Struct {
                active: Jsonb,
                tags: Jsonb,
            },
            name: Jsonb,
            recurrent: Struct {
                id: Varchar,
                next: Struct {
                    id: Varchar,
                    next: Varchar,
                },
            },
        ]
    "#]]
    .assert_debug_eq(&column_display);
}

```

## High-Level Overview

This file (`json.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 231
- Total characters: 6602
- Identifiers found: 26

### Extracted Identifiers

The following 26 identifiers were extracted from this file:

- `FieldTestDisplay`
- `JsonSchema`
- `RisingWave`
- `assert_debug_eq`
- `assert_eq`
- `canonicalize`
- `collect_vec`
- `column_display`
- `id_type`
- `iter`
- `json_schema`
- `json_schema_to_columns`
- `map`
- `parse`
- `parse_str`
- `risingwave_connector_codec`
- `serde_json`
- `test_data`
- `test_id_type_file_path`
- `test_id_type_http_url`
- `test_json_schema_parse`
- `test_schema_uri`
- `to_string`
- `to_string_lossy`
- `to_string_pretty`
- `unwrap`

## Code Structure

### Functions/Methods (1 found)

- `test_json_schema_parse()`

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

# Documentation: utils.rs

## File Metadata
- **Path:** `src/frontend/src/webhook/utils.rs`
- **Type:** .rs
- **Size:** 2961 characters, 106 lines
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

use std::collections::HashMap;

use anyhow::anyhow;
use axum::Json;
use axum::http::{HeaderMap, StatusCode};
use axum::response::IntoResponse;
use risingwave_common::row::OwnedRow;
use risingwave_common::types::JsonbVal;
use risingwave_pb::expr::ExprNode;
use serde_json::json;
use thiserror_ext::AsReport;

use crate::expr::ExprImpl;

pub struct WebhookError {
    err: anyhow::Error,
    code: StatusCode,
}

pub(crate) type Result<T> = std::result::Result<T, WebhookError>;

pub(crate) fn err(err: impl Into<anyhow::Error>, code: StatusCode) -> WebhookError {
    WebhookError {
        err: err.into(),
        code,
    }
}

impl From<anyhow::Error> for WebhookError {
    fn from(value: anyhow::Error) -> Self {
        WebhookError {
            err: value,
            code: StatusCode::INTERNAL_SERVER_ERROR,
        }
    }
}

impl IntoResponse for WebhookError {
    fn into_response(self) -> axum::response::Response {
        let mut resp = Json(json!({
            "error": self.err.to_report_string(),
        }))
        .into_response();
        *resp.status_mut() = self.code;
        resp
    }
}

pub(crate) fn header_map_to_json(headers: &HeaderMap) -> JsonbVal {
    let mut header_map = HashMap::new();

    for (key, value) in headers {
        let key = key.as_str().to_owned();
        let value = value.to_str().unwrap_or("").to_owned();
        header_map.insert(key, value);
    }

    let json_value = json!(header_map);
    JsonbVal::from(json_value)
}

pub(crate) async fn verify_signature(
    headers_jsonb: JsonbVal,
    secret: &str,
    payload: &[u8],
    signature_expr: ExprNode,
) -> Result<bool> {
    let row = OwnedRow::new(vec![
        Some(headers_jsonb.into()),
        Some(secret.into()),
        Some(payload.into()),
    ]);

    let signature_expr_impl = ExprImpl::from_expr_proto(&signature_expr)
        .map_err(|e| err(e, StatusCode::INTERNAL_SERVER_ERROR))?;

    let result = signature_expr_impl
        .eval_row(&row)
        .await
        .map_err(|e| {
            tracing::error!(error = %e.as_report(), "Fail to validate for webhook events.");
            err(e, StatusCode::INTERNAL_SERVER_ERROR)
        })?
        .ok_or_else(|| {
            err(
                anyhow!("`SECURE_COMPARE()` failed"),
                StatusCode::BAD_REQUEST,
            )
        })?;
    Ok(*result.as_bool())
}

```

## High-Level Overview

This file (`utils.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 106
- Total characters: 2961
- Identifiers found: 46

### Extracted Identifiers

The following 46 identifiers were extracted from this file:

- `AsReport`
- `ExprImpl`
- `ExprNode`
- `HashMap`
- `HeaderMap`
- `IntoResponse`
- `Json`
- `JsonbVal`
- `OwnedRow`
- `Result`
- `RisingWave`
- `SECURE_COMPARE`
- `Some`
- `StatusCode`
- `WebhookError`
- `as_bool`
- `as_report`
- `as_str`
- `err`
- `eval_row`
- `for`
- `from`
- `from_expr_proto`
- `header_map`
- `header_map_to_json`
- `headers_jsonb`
- `insert`
- `into`
- `into_response`
- `json_value`
- `map_err`
- `new`
- `ok_or_else`
- `pub`
- `risingwave_common`
- `risingwave_pb`
- `serde_json`
- `signature_expr`
- `signature_expr_impl`
- `status_mut`
- `thiserror_ext`
- `to_owned`
- `to_report_string`
- `to_str`
- `unwrap_or`
- `verify_signature`

## Code Structure

### Functions/Methods (5 found)

- `err()`
- `from()`
- `into_response()`
- `header_map_to_json()`
- `verify_signature()`

### Types/Classes (1 found)

- `WebhookError`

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

# Documentation: proxy.rs

## File Metadata
- **Path:** `src/meta/dashboard/src/proxy.rs`
- **Type:** .rs
- **Size:** 3561 characters, 115 lines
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
use std::sync::{Arc, Mutex};

use anyhow::anyhow;
use axum::Router;
use axum::http::{HeaderMap, StatusCode, Uri, header};
use axum::response::{IntoResponse, Response};
use bytes::Bytes;
use thiserror_ext::AsReport as _;
use url::Url;

#[derive(Clone)]
pub struct CachedResponse {
    code: StatusCode,
    body: Bytes,
    headers: HeaderMap,
    uri: Url,
}

impl IntoResponse for CachedResponse {
    fn into_response(self) -> Response {
        let guess = mime_guess::from_path(self.uri.path());
        let mut headers = HeaderMap::new();
        if let Some(x) = self.headers.get(header::ETAG) {
            headers.insert(header::ETAG, x.clone());
        }
        if let Some(x) = self.headers.get(header::CACHE_CONTROL) {
            headers.insert(header::CACHE_CONTROL, x.clone());
        }
        if let Some(x) = self.headers.get(header::EXPIRES) {
            headers.insert(header::EXPIRES, x.clone());
        }
        if let Some(x) = guess.first() {
            if x.type_() == "image" && x.subtype() == "svg" {
                headers.insert(header::CONTENT_TYPE, "image/svg+xml".parse().unwrap());
            } else {
                headers.insert(
                    header::CONTENT_TYPE,
                    format!("{}/{}", x.type_(), x.subtype()).parse().unwrap(),
                );
            }
        }
        (self.code, headers, self.body).into_response()
    }
}

async fn proxy(
    uri: Uri,
    cache: Arc<Mutex<HashMap<String, CachedResponse>>>,
) -> anyhow::Result<Response> {
    let mut path = uri.path().to_owned();
    if path.ends_with('/') {
        path += "index.html";
    }

    if let Some(resp) = cache.lock().unwrap().get(&path) {
        return Ok(resp.clone().into_response());
    }

    let url_str = format!(
        "https://raw.githubusercontent.com/risingwavelabs/risingwave/dashboard-artifact{}",
        path
    );
    let url = Url::parse(&url_str)?;
    if url.to_string() != url_str {
        return Err(anyhow!("normalized URL isn't the same as the original one"));
    }

    tracing::info!("dashboard service: proxying {}", url);

    let content = reqwest::get(url.clone()).await?;

    let resp = CachedResponse {
        code: content.status(),
        headers: content.headers().clone(),
        body: content.bytes().await?,
        uri: url,
    };

    cache.lock().unwrap().insert(path, resp.clone());

    Ok(resp.into_response())
}

/// Router for proxying requests to GitHub static files, requiring internet access.
pub(crate) fn router() -> Router {
    let cache = Arc::new(Mutex::new(HashMap::new()));

    let handler = |uri| async move {
        proxy(uri, cache.clone()).await.unwrap_or_else(|err| {
            (
                StatusCode::INTERNAL_SERVER_ERROR,
                err.context("Unhandled internal error").to_report_string(),
            )
                .into_response()
        })
    };

    Router::new().fallback(handler)
}

```

## High-Level Overview

This file (`proxy.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 115
- Total characters: 3561
- Identifiers found: 40

### Extracted Identifiers

The following 40 identifiers were extracted from this file:

- `AsReport`
- `CachedResponse`
- `Err`
- `GitHub`
- `HashMap`
- `HeaderMap`
- `IntoResponse`
- `RisingWave`
- `Some`
- `StatusCode`
- `bytes`
- `clone`
- `context`
- `derive`
- `ends_with`
- `fallback`
- `first`
- `from_path`
- `get`
- `headers`
- `insert`
- `into_response`
- `lock`
- `mime_guess`
- `new`
- `parse`
- `path`
- `proxy`
- `pub`
- `router`
- `status`
- `subtype`
- `thiserror_ext`
- `to_owned`
- `to_report_string`
- `to_string`
- `type_`
- `unwrap`
- `unwrap_or_else`
- `url_str`

## Code Structure

### Functions/Methods (3 found)

- `into_response()`
- `proxy()`
- `router()`

### Types/Classes (1 found)

- `CachedResponse`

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

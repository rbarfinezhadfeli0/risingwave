# Documentation: cloud_service.rs

## File Metadata
- **Path:** `src/meta/service/src/cloud_service.rs`
- **Type:** .rs
- **Size:** 4086 characters, 115 lines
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

use std::collections::BTreeMap;
use std::sync::LazyLock;

use async_trait::async_trait;
use regex::Regex;
use risingwave_connector::WithOptionsSecResolved;
use risingwave_connector::source::{ConnectorProperties, SourceEnumeratorContext};
use risingwave_pb::cloud_service::cloud_service_server::CloudService;
use risingwave_pb::cloud_service::rw_cloud_validate_source_response::{Error, ErrorType};
use risingwave_pb::cloud_service::{
    RwCloudValidateSourceRequest, RwCloudValidateSourceResponse, SourceType,
};
use thiserror_ext::AsReport;
use tonic::{Request, Response, Status};
pub struct CloudServiceImpl {}

impl CloudServiceImpl {
    pub fn new() -> Self {
        Self {}
    }
}

#[inline(always)]
fn new_rwc_validate_fail_response(
    error_type: ErrorType,
    error_message: String,
) -> Response<RwCloudValidateSourceResponse> {
    Response::new(RwCloudValidateSourceResponse {
        ok: false,
        error: Some(Error {
            error_type: error_type.into(),
            error_message,
        }),
    })
}

#[async_trait]
impl CloudService for CloudServiceImpl {
    async fn rw_cloud_validate_source(
        &self,
        request: Request<RwCloudValidateSourceRequest>,
    ) -> Result<Response<RwCloudValidateSourceResponse>, Status> {
        let req = request.into_inner();
        if req.source_type() != SourceType::Kafka {
            return Err(Status::invalid_argument(
                "unexpected source type, only kafka source is supported",
            ));
        }
        let source_cfg: BTreeMap<String, String> = req.source_config.into_iter().collect();

        // XXX: We can't use secret in cloud validate source.
        let source_cfg = WithOptionsSecResolved::without_secrets(source_cfg);

        // try fetch kafka metadata, return error message on failure
        let props = ConnectorProperties::extract(source_cfg, false);
        if let Err(e) = props {
            return Ok(new_rwc_validate_fail_response(
                ErrorType::KafkaInvalidProperties,
                e.to_report_string(),
            ));
        };
        let props = props.unwrap();

        let enumerator = props
            .create_split_enumerator(SourceEnumeratorContext::dummy().into())
            .await;
        if let Err(e) = enumerator {
            return Ok(new_rwc_validate_fail_response(
                ErrorType::KafkaInvalidProperties,
                e.to_report_string(),
            ));
        }
        if let Err(e) = enumerator.unwrap().list_splits().await {
            let error_message = e.to_report_string();
            if error_message.contains("BrokerTransportFailure") {
                return Ok(new_rwc_validate_fail_response(
                    ErrorType::KafkaBrokerUnreachable,
                    e.to_report_string(),
                ));
            }
            static TOPIC_NOT_FOUND: LazyLock<Regex> =
                LazyLock::new(|| Regex::new(r"topic .* not found").unwrap());
            if TOPIC_NOT_FOUND.is_match(error_message.as_str()) {
                return Ok(new_rwc_validate_fail_response(
                    ErrorType::KafkaTopicNotFound,
                    e.to_report_string(),
                ));
            }
            return Ok(new_rwc_validate_fail_response(
                ErrorType::KafkaOther,
                e.to_report_string(),
            ));
        }

        Ok(Response::new(RwCloudValidateSourceResponse {
            ok: true,
            error: None,
        }))
    }
}

```

## High-Level Overview

This file (`cloud_service.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 115
- Total characters: 4086
- Identifiers found: 50

### Extracted Identifiers

The following 50 identifiers were extracted from this file:

- `AsReport`
- `BrokerTransportFailure`
- `CloudService`
- `CloudServiceImpl`
- `ConnectorProperties`
- `Err`
- `ErrorType`
- `KafkaBrokerUnreachable`
- `KafkaInvalidProperties`
- `KafkaOther`
- `KafkaTopicNotFound`
- `LazyLock`
- `RisingWave`
- `RwCloudValidateSourceRequest`
- `RwCloudValidateSourceResponse`
- `Some`
- `SourceEnumeratorContext`
- `SourceType`
- `WithOptionsSecResolved`
- `as_str`
- `async_trait`
- `cloud_service`
- `cloud_service_server`
- `collect`
- `contains`
- `create_split_enumerator`
- `dummy`
- `error_message`
- `error_type`
- `extract`
- `inline`
- `into`
- `into_inner`
- `into_iter`
- `invalid_argument`
- `is_match`
- `list_splits`
- `new`
- `new_rwc_validate_fail_response`
- `risingwave_connector`
- `risingwave_pb`
- `rw_cloud_validate_source`
- `rw_cloud_validate_source_response`
- `source_cfg`
- `source_config`
- `source_type`
- `thiserror_ext`
- `to_report_string`
- `unwrap`
- `without_secrets`

## Code Structure

### Functions/Methods (3 found)

- `new()`
- `new_rwc_validate_fail_response()`
- `rw_cloud_validate_source()`

### Types/Classes (1 found)

- `CloudServiceImpl`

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

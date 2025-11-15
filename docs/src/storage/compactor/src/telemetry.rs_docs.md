# Documentation: telemetry.rs

## File Metadata
- **Path:** `src/storage/compactor/src/telemetry.rs`
- **Type:** .rs
- **Size:** 3135 characters, 107 lines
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

use prost::Message;
use risingwave_common::telemetry::pb_compatible::TelemetryToProtobuf;
use risingwave_common::telemetry::report::TelemetryReportCreator;
use risingwave_common::telemetry::{
    SystemData, TelemetryNodeType, TelemetryReportBase, TelemetryResult, current_timestamp,
    report_event_common,
};
use risingwave_pb::telemetry::{PbTelemetryDatabaseObject, PbTelemetryEventStage};
use serde::{Deserialize, Serialize};

const TELEMETRY_COMPACTOR_REPORT_TYPE: &str = "compactor";

#[allow(dead_code)] // please remove when used
pub(crate) fn report_event(
    event_stage: PbTelemetryEventStage,
    event_name: &str,
    catalog_id: i64,
    connector_name: Option<String>,
    object: Option<PbTelemetryDatabaseObject>,
    attributes: Option<jsonbb::Value>, // json object
) {
    report_event_common(
        event_stage,
        event_name,
        catalog_id,
        connector_name,
        object,
        attributes,
        TELEMETRY_COMPACTOR_REPORT_TYPE.to_owned(),
    );
}

#[derive(Clone, Copy)]
pub(crate) struct CompactorTelemetryCreator {}

impl CompactorTelemetryCreator {
    pub(crate) fn new() -> Self {
        Self {}
    }
}

#[async_trait::async_trait]
impl TelemetryReportCreator for CompactorTelemetryCreator {
    #[allow(refining_impl_trait)]
    async fn create_report(
        &self,
        tracking_id: String,
        session_id: String,
        up_time: u64,
    ) -> TelemetryResult<CompactorTelemetryReport> {
        Ok(CompactorTelemetryReport::new(
            tracking_id,
            session_id,
            up_time,
        ))
    }

    fn report_type(&self) -> &str {
        TELEMETRY_COMPACTOR_REPORT_TYPE
    }
}

impl TelemetryToProtobuf for CompactorTelemetryReport {
    fn to_pb_bytes(self) -> Vec<u8> {
        let pb_report = risingwave_pb::telemetry::CompactorReport {
            base: Some(self.base.into()),
        };
        pb_report.encode_to_vec()
    }
}

#[derive(Serialize, Deserialize)]
pub(crate) struct CompactorTelemetryReport {
    #[serde(flatten)]
    base: TelemetryReportBase,
}

impl CompactorTelemetryReport {
    pub(crate) fn new(tracking_id: String, session_id: String, up_time: u64) -> Self {
        Self {
            base: TelemetryReportBase {
                tracking_id,
                session_id,
                system_data: SystemData::new(),
                up_time,
                time_stamp: current_timestamp(),
                node_type: TelemetryNodeType::Compactor,
                is_test: false,
            },
        }
    }
}

```

## High-Level Overview

This file (`telemetry.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 107
- Total characters: 3135
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `CompactorReport`
- `CompactorTelemetryCreator`
- `CompactorTelemetryReport`
- `PbTelemetryDatabaseObject`
- `PbTelemetryEventStage`
- `RisingWave`
- `Some`
- `SystemData`
- `TelemetryNodeType`
- `TelemetryReportBase`
- `TelemetryReportCreator`
- `TelemetryResult`
- `TelemetryToProtobuf`
- `allow`
- `async_trait`
- `catalog_id`
- `connector_name`
- `create_report`
- `current_timestamp`
- `dead_code`
- `derive`
- `encode_to_vec`
- `event_name`
- `event_stage`
- `into`
- `is_test`
- `new`
- `node_type`
- `pb_compatible`
- `pb_report`
- `pub`
- `refining_impl_trait`
- `report_event`
- `report_event_common`
- `report_type`
- `risingwave_common`
- `risingwave_pb`
- `serde`
- `session_id`
- `system_data`
- `time_stamp`
- `to_owned`
- `to_pb_bytes`
- `tracking_id`
- `up_time`

## Code Structure

### Functions/Methods (6 found)

- `report_event()`
- `new()`
- `create_report()`
- `report_type()`
- `to_pb_bytes()`
- `new()`

### Types/Classes (2 found)

- `CompactorTelemetryCreator`
- `CompactorTelemetryReport`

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

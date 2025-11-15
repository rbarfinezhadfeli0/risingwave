# Documentation: report.rs

## File Metadata
- **Path:** `src/common/src/telemetry/report.rs`
- **Type:** .rs
- **Size:** 6570 characters, 171 lines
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

use std::sync::Arc;

use risingwave_pb::telemetry::PbEventMessage;
pub use risingwave_telemetry_event::{
    TELEMETRY_EVENT_REPORT_INTERVAL, TELEMETRY_REPORT_URL, TELEMETRY_TRACKING_ID,
    current_timestamp, do_telemetry_event_report, post_telemetry_report_pb,
};
use risingwave_telemetry_event::{
    TELEMETRY_EVENT_REPORT_STASH_SIZE, TELEMETRY_EVENT_REPORT_TX,
    get_telemetry_risingwave_cloud_uuid,
};
use tokio::sync::oneshot::Sender;
use tokio::task::JoinHandle;
use tokio::time::{Duration, interval as tokio_interval_fn};
use uuid::Uuid;

use super::{Result, TELEMETRY_REPORT_INTERVAL};
use crate::telemetry::pb_compatible::TelemetryToProtobuf;

#[async_trait::async_trait]
pub trait TelemetryInfoFetcher {
    /// Fetches telemetry info from meta. Currently it's only `tracking_id` (`cluster_id`).
    async fn fetch_telemetry_info(&self) -> Result<Option<String>>;
}

#[async_trait::async_trait]
pub trait TelemetryReportCreator {
    // inject dependencies to impl structs if more metrics needed
    async fn create_report(
        &self,
        tracking_id: String,
        session_id: String,
        up_time: u64,
    ) -> Result<impl TelemetryToProtobuf>;

    fn report_type(&self) -> &str;
}

pub async fn start_telemetry_reporting<F, I>(
    info_fetcher: Arc<I>,
    report_creator: Arc<F>,
) -> (JoinHandle<()>, Sender<()>)
where
    F: TelemetryReportCreator + Send + Sync + 'static,
    I: TelemetryInfoFetcher + Send + Sync + 'static,
{
    let (shutdown_tx, mut shutdown_rx) = tokio::sync::oneshot::channel();

    let join_handle = tokio::spawn(async move {
        tracing::info!("start telemetry reporting");

        let begin_time = std::time::Instant::now();
        let session_id = Uuid::new_v4().to_string();
        let mut interval = tokio_interval_fn(Duration::from_secs(TELEMETRY_REPORT_INTERVAL));
        interval.set_missed_tick_behavior(tokio::time::MissedTickBehavior::Skip);

        let mut event_interval =
            tokio_interval_fn(Duration::from_secs(TELEMETRY_EVENT_REPORT_INTERVAL));
        event_interval.set_missed_tick_behavior(tokio::time::MissedTickBehavior::Skip);

        // fetch telemetry tracking_id from the meta node only at the beginning
        // There is only one case tracking_id updated at the runtime ---- metastore data has been
        // cleaned. There is no way that metastore has been cleaned but nodes are still running
        let tracking_id = {
            match (
                info_fetcher.fetch_telemetry_info().await,
                get_telemetry_risingwave_cloud_uuid(),
            ) {
                (Ok(None), _) => {
                    tracing::info!("Telemetry is disabled");
                    return;
                }
                (Err(err), _) => {
                    tracing::error!("Telemetry failed to get tracking_id, err {}", err);
                    return;
                }
                (Ok(Some(_)), Some(cloud_uuid)) => cloud_uuid,
                (Ok(Some(id)), None) => id,
            }
        };

        TELEMETRY_TRACKING_ID
            .set(tracking_id.clone())
            .unwrap_or_else(|_| {
                tracing::warn!(
                    "Telemetry failed to set tracking_id, event reporting will be disabled"
                )
            });

        let (tx, mut event_rx) = tokio::sync::mpsc::unbounded_channel::<PbEventMessage>();

        let mut enable_event_report = true;
        TELEMETRY_EVENT_REPORT_TX.set(tx).unwrap_or_else(|_| {
            tracing::warn!(
                "Telemetry failed to set event reporting tx, event reporting will be disabled"
            );
            // possible failure:
            // When running in standalone mode, the static TELEMETRY_EVENT_REPORT_TX is shared
            // and can be set by meta/compute nodes.
            // In such case, the one first set the static will do the event reporting and others'
            // event report is disabled.
            enable_event_report = false;
        });
        let mut event_stash = Vec::new();

        loop {
            tokio::select! {
                _ = interval.tick() => {},
                event = event_rx.recv(), if enable_event_report => {
                    if let Some(event) = event {
                        // handle None event in case of the close channel
                        event_stash.push(event);
                    }
                    if event_stash.len() >= TELEMETRY_EVENT_REPORT_STASH_SIZE {
                        do_telemetry_event_report(&mut event_stash).await;
                    }
                    continue;
                }
                _ = event_interval.tick(), if enable_event_report => {
                    do_telemetry_event_report(&mut event_stash).await;
                    continue;
                },
                _ = &mut shutdown_rx => {
                    tracing::info!("Telemetry exit");
                    return;
                }
            }

            // create a report and serialize to json
            let bin_report = match report_creator
                .create_report(
                    tracking_id.clone(),
                    session_id.clone(),
                    begin_time.elapsed().as_secs(),
                )
                .await
                .map(TelemetryToProtobuf::to_pb_bytes)
            {
                Ok(bin_report) => bin_report,
                Err(e) => {
                    tracing::error!("Telemetry failed to create report {}", e);
                    continue;
                }
            };

            let url =
                (TELEMETRY_REPORT_URL.to_owned() + "/" + report_creator.report_type()).to_owned();

            match post_telemetry_report_pb(&url, bin_report).await {
                Ok(_) => tracing::info!("Telemetry post success, id {}", tracking_id),
                Err(e) => tracing::error!("Telemetry post error, {}", e),
            }
        }
    });
    (join_handle, shutdown_tx)
}

```

## High-Level Overview

This file (`report.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 171
- Total characters: 6570
- Identifiers found: 61

### Extracted Identifiers

The following 61 identifiers were extracted from this file:

- `Err`
- `JoinHandle`
- `MissedTickBehavior`
- `PbEventMessage`
- `RisingWave`
- `Some`
- `TelemetryInfoFetcher`
- `TelemetryReportCreator`
- `TelemetryToProtobuf`
- `as_secs`
- `async_trait`
- `begin_time`
- `bin_report`
- `channel`
- `clone`
- `cloud_uuid`
- `cluster_id`
- `create_report`
- `current_timestamp`
- `do_telemetry_event_report`
- `elapsed`
- `enable_event_report`
- `event_interval`
- `event_rx`
- `event_stash`
- `fetch_telemetry_info`
- `from_secs`
- `get_telemetry_risingwave_cloud_uuid`
- `info_fetcher`
- `join_handle`
- `len`
- `let`
- `map`
- `match`
- `new`
- `new_v4`
- `now`
- `pb_compatible`
- `post_telemetry_report_pb`
- `push`
- `recv`
- `report_creator`
- `report_type`
- `risingwave_pb`
- `risingwave_telemetry_event`
- `session_id`
- `set`
- `set_missed_tick_behavior`
- `shutdown_rx`
- `shutdown_tx`

_(... and 11 more)_

## Code Structure

### Functions/Methods (4 found)

- `fetch_telemetry_info()`
- `create_report()`
- `report_type()`
- `start_telemetry_reporting()`

### Types/Classes (2 found)

- `TelemetryInfoFetcher`
- `TelemetryReportCreator`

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

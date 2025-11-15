# Documentation: now.rs

## File Metadata
- **Path:** `src/stream/src/from_proto/now.rs`
- **Type:** .rs
- **Size:** 3186 characters, 85 lines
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

use anyhow::Context;
use risingwave_common::types::{DataType, Datum};
use risingwave_common::util::value_encoding::DatumFromProtoExt;
use risingwave_pb::stream_plan::now_node::PbMode as PbNowMode;
use risingwave_pb::stream_plan::{NowNode, PbNowModeGenerateSeries};
use risingwave_storage::StateStore;

use super::ExecutorBuilder;
use crate::common::table::state_table::StateTable;
use crate::error::StreamResult;
use crate::executor::{Executor, NowExecutor, NowMode};
use crate::task::ExecutorParams;

pub struct NowExecutorBuilder;

impl ExecutorBuilder for NowExecutorBuilder {
    type Node = NowNode;

    async fn new_boxed_executor(
        params: ExecutorParams,
        node: &NowNode,
        store: impl StateStore,
    ) -> StreamResult<Executor> {
        let barrier_receiver = params
            .local_barrier_manager
            .subscribe_barrier(params.actor_context.id);

        let mode = if let Ok(pb_mode) = node.get_mode() {
            match pb_mode {
                PbNowMode::UpdateCurrent(_) => NowMode::UpdateCurrent,
                PbNowMode::GenerateSeries(PbNowModeGenerateSeries {
                    start_timestamp,
                    interval,
                }) => {
                    let start_timestamp = Datum::from_protobuf(
                        start_timestamp.as_ref().unwrap(),
                        &DataType::Timestamptz,
                    )
                    .context("`start_timestamp` field is not decodable")?
                    .context("`start_timestamp` field should not be NULL")?
                    .into_timestamptz();
                    let interval =
                        Datum::from_protobuf(interval.as_ref().unwrap(), &DataType::Interval)
                            .context("`interval` field is not decodable")?
                            .context("`interval` field should not be NULL")?
                            .into_interval();
                    NowMode::GenerateSeries {
                        start_timestamp,
                        interval,
                    }
                }
            }
        } else {
            // default to `UpdateCurrent` for backward-compatibility
            NowMode::UpdateCurrent
        };

        let state_table =
            StateTable::from_table_catalog(node.get_state_table()?, store, None).await;

        let exec = NowExecutor::new(
            params.info.schema.data_types(),
            mode,
            params.eval_error_report,
            barrier_receiver,
            state_table,
        );
        Ok((params.info, exec).into())
    }
}

```

## High-Level Overview

This file (`now.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 85
- Total characters: 3186
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `DataType`
- `DatumFromProtoExt`
- `ExecutorBuilder`
- `ExecutorParams`
- `GenerateSeries`
- `Node`
- `NowExecutor`
- `NowExecutorBuilder`
- `NowMode`
- `NowNode`
- `PbMode`
- `PbNowMode`
- `PbNowModeGenerateSeries`
- `RisingWave`
- `StateStore`
- `StateTable`
- `StreamResult`
- `UpdateCurrent`
- `actor_context`
- `as_ref`
- `barrier_receiver`
- `context`
- `data_types`
- `eval_error_report`
- `from_protobuf`
- `from_table_catalog`
- `get_mode`
- `get_state_table`
- `into`
- `into_interval`
- `into_timestamptz`
- `local_barrier_manager`
- `new`
- `new_boxed_executor`
- `now_node`
- `pb_mode`
- `risingwave_common`
- `risingwave_pb`
- `risingwave_storage`
- `start_timestamp`
- `state_table`
- `stream_plan`
- `subscribe_barrier`
- `unwrap`
- `value_encoding`

## Code Structure

### Functions/Methods (1 found)

- `new_boxed_executor()`

### Types/Classes (1 found)

- `NowExecutorBuilder`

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

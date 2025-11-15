# Documentation: to_prost.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/to_prost.rs`
- **Type:** .rs
- **Size:** 3355 characters, 107 lines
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

use anyhow::anyhow;
use paste::paste;
use risingwave_pb::batch_plan::plan_node as pb_batch_node;
use risingwave_pb::stream_plan::stream_node as pb_stream_node;

use super::*;
use crate::{
    for_all_plan_nodes, for_batch_plan_nodes, for_logical_plan_nodes, for_stream_plan_nodes,
};

pub trait ToPb: TryToBatchPb + TryToStreamPb {}

pub trait TryToBatchPb {
    fn try_to_batch_prost_body(&self) -> SchedulerResult<pb_batch_node::NodeBody> {
        // Originally we panic in the following way
        // panic!("convert into distributed is only allowed on batch plan")
        Err(anyhow!(
            "Node {} cannot be convert to batch node",
            std::any::type_name::<Self>()
        )
        .into())
    }
}

pub trait ToBatchPb {
    fn to_batch_prost_body(&self) -> pb_batch_node::NodeBody;
}

impl<T: ToBatchPb> TryToBatchPb for T {
    fn try_to_batch_prost_body(&self) -> SchedulerResult<pb_batch_node::NodeBody> {
        Ok(self.to_batch_prost_body())
    }
}

pub trait TryToStreamPb {
    fn try_to_stream_prost_body(
        &self,
        _state: &mut BuildFragmentGraphState,
    ) -> SchedulerResult<pb_stream_node::NodeBody> {
        // Originally we panic in the following way
        // panic!("convert into distributed is only allowed on stream plan")
        Err(anyhow!(
            "Node {} cannot be convert to stream node",
            std::any::type_name::<Self>()
        )
        .into())
    }
}

impl<T: StreamNode> TryToStreamPb for T {
    fn try_to_stream_prost_body(
        &self,
        state: &mut BuildFragmentGraphState,
    ) -> SchedulerResult<pb_stream_node::NodeBody> {
        Ok(self.to_stream_prost_body(state))
    }
}

pub trait StreamNode {
    fn to_stream_prost_body(&self, state: &mut BuildFragmentGraphState)
    -> pb_stream_node::NodeBody;
}

/// impl `ToPb` nodes which have impl `ToBatchPb` and `ToStreamPb`.
macro_rules! impl_to_prost {
    ($( { $convention:ident, $name:ident }),*) => {
        paste!{
            $(impl ToPb for [<$convention $name>] { })*
        }
    }
}
for_all_plan_nodes! { impl_to_prost }
/// impl a panic `ToBatchPb` for logical and stream node.
macro_rules! ban_to_batch_prost {
    ($( { $convention:ident, $name:ident }),*) => {
        paste!{
            $(impl TryToBatchPb for [<$convention $name>] {})*
        }
    }
}
for_logical_plan_nodes! { ban_to_batch_prost }
for_stream_plan_nodes! { ban_to_batch_prost }
/// impl a panic `ToStreamPb` for logical and batch node.
macro_rules! ban_to_stream_prost {
    ($( { $convention:ident, $name:ident }),*) => {
        paste!{
            $(impl TryToStreamPb for [<$convention $name>] {})*
        }
    }
}
for_logical_plan_nodes! { ban_to_stream_prost }
for_batch_plan_nodes! { ban_to_stream_prost }

```

## High-Level Overview

This file (`to_prost.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 107
- Total characters: 3355
- Identifiers found: 32

### Extracted Identifiers

The following 32 identifiers were extracted from this file:

- `BuildFragmentGraphState`
- `Err`
- `NodeBody`
- `RisingWave`
- `SchedulerResult`
- `StreamNode`
- `ToBatchPb`
- `ToPb`
- `ToStreamPb`
- `TryToBatchPb`
- `TryToStreamPb`
- `ban_to_batch_prost`
- `ban_to_stream_prost`
- `batch_plan`
- `for_all_plan_nodes`
- `for_batch_plan_nodes`
- `for_logical_plan_nodes`
- `for_stream_plan_nodes`
- `impl_to_prost`
- `into`
- `macro_rules`
- `pb_batch_node`
- `pb_stream_node`
- `plan_node`
- `risingwave_pb`
- `stream_node`
- `stream_plan`
- `to_batch_prost_body`
- `to_stream_prost_body`
- `try_to_batch_prost_body`
- `try_to_stream_prost_body`
- `type_name`

## Code Structure

### Functions/Methods (6 found)

- `try_to_batch_prost_body()`
- `to_batch_prost_body()`
- `try_to_batch_prost_body()`
- `try_to_stream_prost_body()`
- `try_to_stream_prost_body()`
- `to_stream_prost_body()`

### Types/Classes (5 found)

- `ToPb`
- `TryToBatchPb`
- `ToBatchPb`
- `TryToStreamPb`
- `StreamNode`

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

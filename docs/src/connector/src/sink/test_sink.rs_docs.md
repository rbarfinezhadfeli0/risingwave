# Documentation: test_sink.rs

## File Metadata
- **Path:** `src/connector/src/sink/test_sink.rs`
- **Type:** .rs
- **Size:** 4971 characters, 174 lines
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

use std::sync::{Arc, OnceLock};

use anyhow::anyhow;
use futures::future::BoxFuture;
use parking_lot::Mutex;
use sea_orm::DatabaseConnection;
use tokio::sync::mpsc::UnboundedSender;

use crate::connector_common::IcebergSinkCompactionUpdate;
use crate::enforce_secret::EnforceSecret;
use crate::sink::boxed::{BoxCoordinator, BoxLogSinker};
use crate::sink::{Sink, SinkError, SinkParam, SinkWriterParam};

pub trait BuildBoxLogSinkerTrait = FnMut(SinkParam, SinkWriterParam) -> BoxFuture<'static, crate::sink::Result<BoxLogSinker>>
    + Send
    + 'static;
pub trait BuildBoxCoordinatorTrait = FnMut(
        DatabaseConnection,
        SinkParam,
        Option<UnboundedSender<IcebergSinkCompactionUpdate>>,
    ) -> BoxCoordinator
    + Send
    + 'static;

type BuildBoxLogSinker = Box<dyn BuildBoxLogSinkerTrait>;
type BuildBoxCoordinator = Box<dyn BuildBoxCoordinatorTrait>;
pub const TEST_SINK_NAME: &str = "test";

#[derive(Debug)]
pub struct TestSink {
    param: SinkParam,
}

impl EnforceSecret for TestSink {}

impl TryFrom<SinkParam> for TestSink {
    type Error = SinkError;

    fn try_from(param: SinkParam) -> Result<Self, Self::Error> {
        if cfg!(any(madsim, test)) {
            Ok(TestSink { param })
        } else {
            Err(SinkError::Config(anyhow!("test sink only support in test")))
        }
    }
}

impl Sink for TestSink {
    type Coordinator = BoxCoordinator;
    type LogSinker = BoxLogSinker;

    const SINK_NAME: &'static str = "test";

    async fn validate(&self) -> crate::sink::Result<()> {
        Ok(())
    }

    async fn new_log_sinker(
        &self,
        writer_param: SinkWriterParam,
    ) -> crate::sink::Result<Self::LogSinker> {
        build_box_log_sinker(self.param.clone(), writer_param).await
    }

    async fn new_coordinator(
        &self,
        db: DatabaseConnection,
        iceberg_compact_stat_sender: Option<UnboundedSender<IcebergSinkCompactionUpdate>>,
    ) -> crate::sink::Result<Self::Coordinator> {
        Ok(build_box_coordinator(
            db,
            self.param.clone(),
            iceberg_compact_stat_sender,
        ))
    }
}

struct TestSinkRegistry {
    build_box_sink: Arc<Mutex<Option<(BuildBoxLogSinker, BuildBoxCoordinator)>>>,
}

impl TestSinkRegistry {
    fn new() -> Self {
        TestSinkRegistry {
            build_box_sink: Arc::new(Mutex::new(None)),
        }
    }
}

fn get_registry() -> &'static TestSinkRegistry {
    static GLOBAL_REGISTRY: OnceLock<TestSinkRegistry> = OnceLock::new();
    GLOBAL_REGISTRY.get_or_init(TestSinkRegistry::new)
}

pub struct TestSinkRegistryGuard;

impl Drop for TestSinkRegistryGuard {
    fn drop(&mut self) {
        assert!(get_registry().build_box_sink.lock().take().is_some());
    }
}

fn register_build_sink_inner(
    build_box_log_sinker: impl BuildBoxLogSinkerTrait,
    build_box_coordinator: impl BuildBoxCoordinatorTrait,
) -> TestSinkRegistryGuard {
    assert!(
        get_registry()
            .build_box_sink
            .lock()
            .replace((
                Box::new(build_box_log_sinker),
                Box::new(build_box_coordinator)
            ))
            .is_none()
    );
    TestSinkRegistryGuard
}

pub fn register_build_coordinated_sink(
    build_box_log_sinker: impl BuildBoxLogSinkerTrait,
    build_box_coordinator: impl BuildBoxCoordinatorTrait,
) -> TestSinkRegistryGuard {
    register_build_sink_inner(build_box_log_sinker, build_box_coordinator)
}

pub fn register_build_sink(
    build_box_log_sinker: impl BuildBoxLogSinkerTrait,
) -> TestSinkRegistryGuard {
    register_build_sink_inner(build_box_log_sinker, |_, _, _| {
        unreachable!("no coordinator registered")
    })
}

fn build_box_coordinator(
    db: DatabaseConnection,
    sink_param: SinkParam,
    iceberg_compact_stat_sender: Option<UnboundedSender<IcebergSinkCompactionUpdate>>,
) -> BoxCoordinator {
    (get_registry()
        .build_box_sink
        .lock()
        .as_mut()
        .expect("should not be empty")
        .1)(db, sink_param, iceberg_compact_stat_sender)
}

async fn build_box_log_sinker(
    param: SinkParam,
    writer_param: SinkWriterParam,
) -> crate::sink::Result<BoxLogSinker> {
    let future = (get_registry()
        .build_box_sink
        .lock()
        .as_mut()
        .expect("should not be empty")
        .0)(param, writer_param);
    future.await
}

```

## High-Level Overview

This file (`test_sink.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 174
- Total characters: 4971
- Identifiers found: 57

### Extracted Identifiers

The following 57 identifiers were extracted from this file:

- `BoxCoordinator`
- `BoxFuture`
- `BoxLogSinker`
- `BuildBoxCoordinator`
- `BuildBoxCoordinatorTrait`
- `BuildBoxLogSinker`
- `BuildBoxLogSinkerTrait`
- `Config`
- `Coordinator`
- `DatabaseConnection`
- `EnforceSecret`
- `Err`
- `Error`
- `FnMut`
- `IcebergSinkCompactionUpdate`
- `LogSinker`
- `OnceLock`
- `RisingWave`
- `SinkError`
- `SinkParam`
- `SinkWriterParam`
- `TestSink`
- `TestSinkRegistry`
- `TestSinkRegistryGuard`
- `TryFrom`
- `UnboundedSender`
- `any`
- `as_mut`
- `build_box_coordinator`
- `build_box_log_sinker`
- `build_box_sink`
- `clone`
- `connector_common`
- `derive`
- `drop`
- `enforce_secret`
- `expect`
- `get_or_init`
- `get_registry`
- `iceberg_compact_stat_sender`
- `is_none`
- `is_some`
- `lock`
- `new`
- `new_coordinator`
- `new_log_sinker`
- `parking_lot`
- `register_build_coordinated_sink`
- `register_build_sink`
- `register_build_sink_inner`

_(... and 7 more)_

## Code Structure

### Functions/Methods (12 found)

- `try_from()`
- `validate()`
- `new_log_sinker()`
- `new_coordinator()`
- `new()`
- `get_registry()`
- `drop()`
- `register_build_sink_inner()`
- `register_build_coordinated_sink()`
- `register_build_sink()`
- `build_box_coordinator()`
- `build_box_log_sinker()`

### Types/Classes (5 found)

- `BuildBoxLogSinkerTrait`
- `BuildBoxCoordinatorTrait`
- `TestSink`
- `TestSinkRegistry`
- `TestSinkRegistryGuard`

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

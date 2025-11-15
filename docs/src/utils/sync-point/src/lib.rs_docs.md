# Documentation: lib.rs

## File Metadata
- **Path:** `src/utils/sync-point/src/lib.rs`
- **Type:** .rs
- **Size:** 4151 characters, 149 lines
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
use std::future::Future;
use std::sync::Arc;
use std::time::Duration;

use futures_util::future::{BoxFuture, FutureExt};

#[derive(thiserror::Error, Debug)]
pub enum Error {
    #[error("Wait for signal {0} timeout")]
    WaitTimeout(&'static str),
}

pub type SyncPoint = &'static str;
type Action = Arc<dyn Fn() -> BoxFuture<'static, ()> + Send + Sync>;

static SYNC_FACILITY: spin::Once<SyncFacility> = spin::Once::new();

struct SyncFacility {
    /// `Notify` for each sync point.
    notifies: spin::Mutex<HashMap<SyncPoint, Arc<tokio::sync::Notify>>>,
    /// Actions for each sync point.
    actions: spin::Mutex<HashMap<SyncPoint, Action>>,
}

impl SyncFacility {
    fn new() -> Self {
        Self {
            notifies: Default::default(),
            actions: Default::default(),
        }
    }

    fn get() -> &'static Self {
        SYNC_FACILITY.get().expect("sync point not enabled")
    }

    async fn wait(
        &self,
        sync_point: SyncPoint,
        timeout: Duration,
        relay: bool,
    ) -> Result<(), Error> {
        let entry = self.notifies.lock().entry(sync_point).or_default().clone();
        match tokio::time::timeout(timeout, entry.notified()).await {
            Ok(_) if relay => entry.notify_one(),
            Ok(_) => {}
            Err(_) => return Err(Error::WaitTimeout(sync_point)),
        }
        Ok(())
    }

    fn emit(&self, sync_point: SyncPoint) {
        self.notifies
            .lock()
            .entry(sync_point)
            .or_default()
            .notify_one();
    }

    fn hook(&self, sync_point: SyncPoint, action: Action) {
        self.actions.lock().insert(sync_point, action);
    }

    fn reset(&self) {
        self.actions.lock().clear();
        self.notifies.lock().clear();
    }

    fn remove_action(&self, sync_point: SyncPoint) {
        self.actions.lock().remove(&sync_point);
    }

    async fn on(&self, sync_point: SyncPoint) {
        let action = self.actions.lock().get(sync_point).map(|action| action());
        if let Some(action) = action {
            action.await;
        }
        self.emit(sync_point);
    }
}

/// Enable or reset the global sync facility.
pub fn reset() {
    SYNC_FACILITY.call_once(SyncFacility::new).reset();
}

/// Remove a sync point's action.
pub fn remove_action(sync_point: SyncPoint) {
    SYNC_FACILITY
        .call_once(SyncFacility::new)
        .remove_action(sync_point);
}

/// Mark a sync point.
pub async fn on(sync_point: SyncPoint) {
    if let Some(sync_facility) = SYNC_FACILITY.get() {
        sync_facility.on(sync_point).await;
    }
}

/// Hook a sync point with action.
///
/// The action will be executed before reaching the sync point.
pub fn hook<F, Fut>(sync_point: SyncPoint, action: F)
where
    F: Fn() -> Fut + Send + Sync + 'static,
    Fut: Future<Output = ()> + Send + 'static,
{
    let action = Arc::new(move || action().boxed());
    SyncFacility::get().hook(sync_point, action);
}

/// Wait for a sync point to be reached with timeout.
///
/// If the sync point is reached before this call, it will consume this event and return
/// immediately.
pub async fn wait_timeout(sync_point: SyncPoint, dur: Duration) -> Result<(), Error> {
    SyncFacility::get().wait(sync_point, dur, false).await
}

#[macro_export]
#[cfg(feature = "sync_point")]
macro_rules! sync_point {
    ($name:expr) => {{
        sync_point::on($name).await;
    }};
}

#[macro_export]
#[cfg(not(feature = "sync_point"))]
macro_rules! sync_point {
    ($name:expr) => {{}};
}

```

## High-Level Overview

This file (`lib.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 149
- Total characters: 4151
- Identifiers found: 44

### Extracted Identifiers

The following 44 identifiers were extracted from this file:

- `Action`
- `BoxFuture`
- `Err`
- `Error`
- `FutureExt`
- `HashMap`
- `RisingWave`
- `Some`
- `SyncFacility`
- `SyncPoint`
- `WaitTimeout`
- `action`
- `boxed`
- `call_once`
- `cfg`
- `clear`
- `clone`
- `default`
- `derive`
- `emit`
- `entry`
- `error`
- `expect`
- `futures_util`
- `get`
- `hook`
- `insert`
- `lock`
- `macro_export`
- `macro_rules`
- `map`
- `new`
- `not`
- `notified`
- `notify_one`
- `or_default`
- `remove`
- `remove_action`
- `reset`
- `sync_facility`
- `sync_point`
- `timeout`
- `wait`
- `wait_timeout`

## Code Structure

### Functions/Methods (13 found)

- `new()`
- `get()`
- `wait()`
- `emit()`
- `hook()`
- `reset()`
- `remove_action()`
- `on()`
- `reset()`
- `remove_action()`
- `on()`
- `hook()`
- `wait_timeout()`

### Types/Classes (2 found)

- `Error`
- `SyncFacility`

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

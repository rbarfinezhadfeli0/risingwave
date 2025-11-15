# Documentation: idle.rs

## File Metadata
- **Path:** `src/meta/src/manager/idle.rs`
- **Type:** .rs
- **Size:** 4419 characters, 136 lines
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
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::{Duration, Instant};

use risingwave_common::util::tokio_util::sync::CancellationToken;
use tokio::task::JoinHandle;

/// `IdleManager` keeps track of latest activity and report whether the meta service has been
/// idle for long time.
pub struct IdleManager {
    config_max_idle_ms: u64, // Idle manager will not work if set to 0
    instant_base: Instant,   // An arbitrary base, used to convert new instants into u64 secs.
    last_active_offset_ms: AtomicU64,
}

pub type IdleManagerRef = Arc<IdleManager>;

impl IdleManager {
    pub fn disabled() -> Self {
        Self::new(0)
    }

    pub fn new(config_max_idle_ms: u64) -> Self {
        IdleManager {
            config_max_idle_ms,
            instant_base: Instant::now(),
            last_active_offset_ms: AtomicU64::new(0),
        }
    }

    pub fn get_config_max_idle(&self) -> Duration {
        Duration::from_millis(self.config_max_idle_ms)
    }

    fn offset_ms_now(&self) -> u64 {
        let now = Instant::now();
        if now <= self.instant_base {
            return 0;
        }
        ((now - self.instant_base).as_secs_f64() * 1000.0) as u64
    }

    pub fn record_activity(&self) {
        self.last_active_offset_ms
            .store(self.offset_ms_now(), Ordering::Release);
    }

    pub fn is_exceeding_max_idle(&self) -> bool {
        if self.config_max_idle_ms == 0 {
            return false;
        }
        let new_offset_ms = self.offset_ms_now();
        let last_offset_ms = self.last_active_offset_ms.load(Ordering::Acquire);
        if new_offset_ms < last_offset_ms {
            // Should never happen normally, but in some arch it may happen.
            // In this case, let's do nothing..
            return false;
        }
        (new_offset_ms - last_offset_ms) > self.config_max_idle_ms
    }

    /// Idle checker send signal when the meta does not receive requests for long time.
    pub fn start_idle_checker(
        idle_manager: IdleManagerRef,
        check_interval: Duration,
        shutdown: CancellationToken,
    ) -> JoinHandle<()> {
        let dur = idle_manager.get_config_max_idle();
        if !dur.is_zero() {
            tracing::warn!(
                "--dangerous-max-idle-secs is set. The meta server will be automatically stopped after idle for {:?}.",
                dur
            )
        }

        tokio::spawn(async move {
            let mut min_interval = tokio::time::interval(check_interval);
            loop {
                min_interval.tick().await;
                if idle_manager.is_exceeding_max_idle() {
                    break;
                }
            }
            tracing::warn!(
                "Idle checker found the server is already idle for {:?}",
                idle_manager.get_config_max_idle()
            );
            tracing::warn!("Idle checker is shutting down the server");

            shutdown.cancel();
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[tokio::test]
    async fn test_idle_manager() {
        let im = IdleManager::new(400);
        assert!(!im.is_exceeding_max_idle());
        im.record_activity();
        assert!(!im.is_exceeding_max_idle());

        tokio::time::sleep(std::time::Duration::from_millis(800)).await;
        assert!(im.is_exceeding_max_idle());
        im.record_activity();
        assert!(!im.is_exceeding_max_idle());

        tokio::time::sleep(std::time::Duration::from_millis(800)).await;
        assert!(im.is_exceeding_max_idle());
        im.record_activity();
        assert!(!im.is_exceeding_max_idle());

        let im = IdleManager::disabled();
        assert!(!im.is_exceeding_max_idle());
        im.record_activity();
        assert!(!im.is_exceeding_max_idle());
    }
}

```

## High-Level Overview

This file (`idle.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 136
- Total characters: 4419
- Identifiers found: 35

### Extracted Identifiers

The following 35 identifiers were extracted from this file:

- `CancellationToken`
- `IdleManager`
- `IdleManagerRef`
- `JoinHandle`
- `RisingWave`
- `as_secs_f64`
- `cancel`
- `cfg`
- `check_interval`
- `config_max_idle_ms`
- `disabled`
- `from_millis`
- `get_config_max_idle`
- `idle_manager`
- `instant_base`
- `interval`
- `is_exceeding_max_idle`
- `is_zero`
- `last_active_offset_ms`
- `last_offset_ms`
- `load`
- `min_interval`
- `new`
- `new_offset_ms`
- `now`
- `offset_ms_now`
- `record_activity`
- `risingwave_common`
- `sleep`
- `spawn`
- `start_idle_checker`
- `store`
- `test_idle_manager`
- `tick`
- `tokio_util`

## Code Structure

### Functions/Methods (8 found)

- `disabled()`
- `new()`
- `get_config_max_idle()`
- `offset_ms_now()`
- `record_activity()`
- `is_exceeding_max_idle()`
- `start_idle_checker()`
- `test_idle_manager()`

### Types/Classes (1 found)

- `IdleManager`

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

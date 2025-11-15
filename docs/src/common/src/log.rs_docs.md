# Documentation: log.rs

## File Metadata
- **Path:** `src/common/src/log.rs`
- **Type:** .rs
- **Size:** 3656 characters, 119 lines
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

use std::num::{NonZeroU32, NonZeroUsize};
use std::sync::atomic::{AtomicUsize, Ordering};

use governor::Quota;

type RateLimiter = governor::RateLimiter<
    governor::state::NotKeyed,
    governor::state::InMemoryState,
    governor::clock::MonotonicClock,
>;

/// `LogSuppresser` is a helper to suppress log spamming.
pub struct LogSuppresser {
    /// The number of times the log has been suppressed. Will be returned and cleared when the
    /// rate limiter allows next log to be printed.
    suppressed_count: AtomicUsize,

    /// Inner rate limiter.
    rate_limiter: RateLimiter,
}

#[derive(Debug)]
pub struct LogSuppressed;

impl LogSuppresser {
    pub fn new(rate_limiter: RateLimiter) -> Self {
        Self {
            suppressed_count: AtomicUsize::new(0),
            rate_limiter,
        }
    }

    /// Check if the log should be suppressed.
    /// If the log should be suppressed, return `Err(LogSuppressed)`.
    /// Otherwise, return `Ok(Some(..))` with count of suppressed messages since last check,
    /// or `Ok(None)` if there's none.
    pub fn check(&self) -> core::result::Result<Option<NonZeroUsize>, LogSuppressed> {
        match self.rate_limiter.check() {
            Ok(()) => Ok(NonZeroUsize::new(
                self.suppressed_count.swap(0, Ordering::Relaxed),
            )),
            Err(_) => {
                self.suppressed_count.fetch_add(1, Ordering::Relaxed);
                Err(LogSuppressed)
            }
        }
    }
}

impl Default for LogSuppresser {
    /// Default rate limiter allows 1 log per second.
    fn default() -> Self {
        Self::new(RateLimiter::direct(Quota::per_second(
            NonZeroU32::new(1).unwrap(),
        )))
    }
}

#[cfg(test)]
mod tests {
    use std::sync::LazyLock;
    use std::time::{Duration, Instant};

    use tracing_subscriber::util::SubscriberInitExt;

    use super::*;

    #[tokio::test]
    async fn demo() {
        let _logger = tracing_subscriber::fmt::Subscriber::builder()
            .with_max_level(tracing::Level::ERROR)
            .set_default();

        let mut interval = tokio::time::interval(Duration::from_millis(10));

        let mut allowed = 0;
        let mut suppressed = 0;

        let start = Instant::now();

        for _ in 0..1000 {
            interval.tick().await;
            static RATE_LIMITER: LazyLock<LogSuppresser> = LazyLock::new(|| {
                LogSuppresser::new(RateLimiter::direct(Quota::per_second(
                    NonZeroU32::new(5).unwrap(),
                )))
            });

            if let Ok(suppressed_count) = RATE_LIMITER.check() {
                suppressed += suppressed_count.map(|v| v.get()).unwrap_or_default();
                allowed += 1;
                tracing::error!(suppressed_count, "failed to foo bar");
            }
        }
        let duration = Instant::now().duration_since(start);

        tracing::error!(
            allowed,
            suppressed,
            ?duration,
            rate = allowed as f64 / duration.as_secs_f64()
        );
    }
}

```

## High-Level Overview

This file (`log.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 119
- Total characters: 3656
- Identifiers found: 39

### Extracted Identifiers

The following 39 identifiers were extracted from this file:

- `AtomicUsize`
- `Err`
- `InMemoryState`
- `LazyLock`
- `LogSuppressed`
- `LogSuppresser`
- `MonotonicClock`
- `NonZeroUsize`
- `NotKeyed`
- `RateLimiter`
- `RisingWave`
- `Some`
- `SubscriberInitExt`
- `as_secs_f64`
- `builder`
- `cfg`
- `check`
- `default`
- `demo`
- `derive`
- `direct`
- `duration_since`
- `fetch_add`
- `from_millis`
- `get`
- `interval`
- `map`
- `new`
- `now`
- `per_second`
- `rate_limiter`
- `set_default`
- `suppressed_count`
- `swap`
- `tick`
- `tracing_subscriber`
- `unwrap`
- `unwrap_or_default`
- `with_max_level`

## Code Structure

### Functions/Methods (4 found)

- `new()`
- `check()`
- `default()`
- `demo()`

### Types/Classes (2 found)

- `LogSuppresser`
- `LogSuppressed`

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

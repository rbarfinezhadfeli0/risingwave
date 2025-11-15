# Documentation: timestamp.rs

## File Metadata
- **Path:** `src/common/src/field_generator/timestamp.rs`
- **Type:** .rs
- **Size:** 3847 characters, 131 lines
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

use anyhow::Result;
use chrono::prelude::*;
use chrono::{Duration, DurationRound};
use humantime::parse_duration;
use rand::rngs::StdRng;
use rand::{Rng, SeedableRng};
use serde_json::Value;
use tracing::debug;

use super::DEFAULT_MAX_PAST;
use crate::types::{Datum, Scalar, Timestamp, Timestamptz};

pub struct ChronoField<T: ChronoFieldInner> {
    max_past: Duration,
    absolute_base: Option<T>,
    seed: u64,
}

impl<T: ChronoFieldInner> ChronoField<T> {
    pub fn new(
        base: Option<DateTime<FixedOffset>>,
        max_past_option: Option<String>,
        max_past_mode: Option<String>,
        seed: u64,
    ) -> Result<Self> {
        let local_now = match max_past_mode.as_deref() {
            Some("relative") => None,
            _ => Some(T::from_now()),
        };

        let max_past = if let Some(max_past_option) = max_past_option {
            parse_duration(&max_past_option)?
        } else {
            // default max_past = 1 day
            DEFAULT_MAX_PAST
        };
        debug!(?local_now, ?max_past, "parse timestamp field option");
        Ok(Self {
            // convert to chrono::Duration
            max_past: chrono::Duration::from_std(max_past)?,
            absolute_base: base.map(T::from_base).or(local_now),
            seed,
        })
    }

    fn generate_data(&mut self, offset: u64) -> T {
        let milliseconds = self.max_past.num_milliseconds();
        let mut rng = StdRng::seed_from_u64(offset ^ self.seed);
        let max_milliseconds = rng.random_range(0..=milliseconds);
        let base = match self.absolute_base {
            Some(base) => base,
            None => T::from_now(),
        };
        base.minus(Duration::milliseconds(max_milliseconds))
    }

    pub fn generate(&mut self, offset: u64) -> Value {
        self.generate_data(offset).to_json()
    }

    pub fn generate_datum(&mut self, offset: u64) -> Datum {
        Some(self.generate_data(offset).to_scalar_value())
    }
}

pub trait ChronoFieldInner: std::fmt::Debug + Copy + Scalar {
    fn from_now() -> Self;
    fn from_base(base: DateTime<FixedOffset>) -> Self;
    fn minus(&self, duration: Duration) -> Self;
    fn to_json(&self) -> Value;
}

impl ChronoFieldInner for Timestamp {
    fn from_now() -> Self {
        Timestamp::new(
            Local::now()
                .naive_local()
                .duration_round(Duration::microseconds(1))
                .unwrap(),
        )
    }

    fn from_base(base: DateTime<FixedOffset>) -> Self {
        Timestamp::new(base.naive_local())
    }

    fn minus(&self, duration: Duration) -> Self {
        Timestamp::new(self.0 - duration)
    }

    fn to_json(&self) -> Value {
        Value::String(self.0.to_string())
    }
}

impl ChronoFieldInner for Timestamptz {
    fn from_now() -> Self {
        Timestamptz::from(
            Utc::now()
                .duration_round(Duration::microseconds(1))
                .unwrap(),
        )
    }

    fn from_base(base: DateTime<FixedOffset>) -> Self {
        Timestamptz::from(base)
    }

    fn minus(&self, duration: Duration) -> Self {
        Timestamptz::from(self.to_datetime_utc() - duration)
    }

    fn to_json(&self) -> Value {
        Value::String(self.to_string())
    }
}

```

## High-Level Overview

This file (`timestamp.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 131
- Total characters: 3847
- Identifiers found: 42

### Extracted Identifiers

The following 42 identifiers were extracted from this file:

- `ChronoField`
- `ChronoFieldInner`
- `DateTime`
- `DurationRound`
- `FixedOffset`
- `RisingWave`
- `SeedableRng`
- `Some`
- `StdRng`
- `String`
- `absolute_base`
- `as_deref`
- `duration_round`
- `from`
- `from_base`
- `from_now`
- `from_std`
- `generate`
- `generate_data`
- `generate_datum`
- `local_now`
- `map`
- `max_milliseconds`
- `max_past`
- `max_past_mode`
- `max_past_option`
- `microseconds`
- `milliseconds`
- `minus`
- `naive_local`
- `new`
- `now`
- `num_milliseconds`
- `parse_duration`
- `random_range`
- `seed_from_u64`
- `serde_json`
- `to_datetime_utc`
- `to_json`
- `to_scalar_value`
- `to_string`
- `unwrap`

## Code Structure

### Functions/Methods (16 found)

- `new()`
- `generate_data()`
- `generate()`
- `generate_datum()`
- `from_now()`
- `from_base()`
- `minus()`
- `to_json()`
- `from_now()`
- `from_base()`
- `minus()`
- `to_json()`
- `from_now()`
- `from_base()`
- `minus()`
- `to_json()`

### Types/Classes (2 found)

- `ChronoField`
- `ChronoFieldInner`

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

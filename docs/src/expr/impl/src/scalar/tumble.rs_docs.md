# Documentation: tumble.rs

## File Metadata
- **Path:** `src/expr/impl/src/scalar/tumble.rs`
- **Type:** .rs
- **Size:** 7569 characters, 206 lines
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

use num_traits::Zero;
use risingwave_common::types::{Date, Interval, Timestamp, Timestamptz};
use risingwave_expr::{ExprError, Result, function};

#[inline(always)]
fn interval_to_micro_second(t: Interval) -> Result<i64> {
    let checked_interval_to_micro_second = || {
        (t.months() as i64)
            .checked_mul(Interval::USECS_PER_MONTH)?
            .checked_add(
                (t.days() as i64)
                    .checked_mul(Interval::USECS_PER_DAY)?
                    .checked_add(t.usecs())?,
            )
    };

    checked_interval_to_micro_second().ok_or(ExprError::NumericOutOfRange)
}

#[function("tumble_start(date, interval) -> timestamp")]
pub fn tumble_start_date(timestamp: Date, window_size: Interval) -> Result<Timestamp> {
    tumble_start_date_time(timestamp.into(), window_size)
}

#[function("tumble_start(timestamp, interval) -> timestamp")]
pub fn tumble_start_date_time(timestamp: Timestamp, window_size: Interval) -> Result<Timestamp> {
    let timestamp_micro_second = timestamp.0.and_utc().timestamp_micros();
    let window_start_micro_second = get_window_start(timestamp_micro_second, window_size)?;
    Ok(Timestamp::from_timestamp_uncheck(
        window_start_micro_second / 1_000_000,
        (window_start_micro_second % 1_000_000 * 1000) as u32,
    ))
}

#[function("tumble_start(timestamptz, interval) -> timestamptz")]
pub fn tumble_start_timestamptz(tz: Timestamptz, window_size: Interval) -> Result<Timestamptz> {
    get_window_start(tz.timestamp_micros(), window_size).map(Timestamptz::from_micros)
}

/// The common part of PostgreSQL function `timestamp_bin` and `timestamptz_bin`.
#[inline(always)]
fn get_window_start(timestamp_micro_second: i64, window_size: Interval) -> Result<i64> {
    get_window_start_with_offset(timestamp_micro_second, window_size, Interval::zero())
}

#[function("tumble_start(date, interval, interval) -> timestamp")]
pub fn tumble_start_offset_date(
    timestamp_date: Date,
    window_size: Interval,
    offset: Interval,
) -> Result<Timestamp> {
    tumble_start_offset_date_time(timestamp_date.into(), window_size, offset)
}

#[function("tumble_start(timestamp, interval, interval) -> timestamp")]
pub fn tumble_start_offset_date_time(
    time: Timestamp,
    window_size: Interval,
    offset: Interval,
) -> Result<Timestamp> {
    let timestamp_micro_second = time.0.and_utc().timestamp_micros();
    let window_start_micro_second =
        get_window_start_with_offset(timestamp_micro_second, window_size, offset)?;

    Ok(Timestamp::from_timestamp_uncheck(
        window_start_micro_second / 1_000_000,
        (window_start_micro_second % 1_000_000 * 1000) as u32,
    ))
}

#[inline(always)]
fn get_window_start_with_offset(
    timestamp_micro_second: i64,
    window_size: Interval,
    offset: Interval,
) -> Result<i64> {
    let window_size_micro_second = interval_to_micro_second(window_size)?;
    let offset_micro_second = interval_to_micro_second(offset)?;

    // Inspired by https://issues.apache.org/jira/browse/FLINK-26334
    let remainder = timestamp_micro_second
        .checked_sub(offset_micro_second)
        .ok_or(ExprError::NumericOutOfRange)?
        .checked_rem(window_size_micro_second)
        .ok_or(ExprError::DivisionByZero)?;
    if remainder < 0 {
        timestamp_micro_second
            .checked_sub(remainder + window_size_micro_second)
            .ok_or(ExprError::NumericOutOfRange)
    } else {
        timestamp_micro_second
            .checked_sub(remainder)
            .ok_or(ExprError::NumericOutOfRange)
    }
}

#[function("tumble_start(timestamptz, interval, interval) -> timestamptz")]
pub fn tumble_start_offset_timestamptz(
    tz: Timestamptz,
    window_size: Interval,
    offset: Interval,
) -> Result<Timestamptz> {
    get_window_start_with_offset(tz.timestamp_micros(), window_size, offset)
        .map(Timestamptz::from_micros)
}

#[cfg(test)]
mod tests {
    use chrono::{Datelike, Timelike};
    use risingwave_common::types::test_utils::IntervalTestExt;
    use risingwave_common::types::{Date, Interval};

    use super::tumble_start_offset_date_time;
    use crate::scalar::tumble::{
        get_window_start, interval_to_micro_second, tumble_start_date_time,
    };

    #[test]
    fn test_tumble_start_date_time() {
        let dt = Date::from_ymd_uncheck(2022, 2, 22).and_hms_uncheck(22, 22, 22);
        let interval = Interval::from_minutes(30);
        let w = tumble_start_date_time(dt, interval).unwrap().0;
        assert_eq!(w.year(), 2022);
        assert_eq!(w.month(), 2);
        assert_eq!(w.day(), 22);
        assert_eq!(w.hour(), 22);
        assert_eq!(w.minute(), 0);
        assert_eq!(w.second(), 0);
    }

    #[test]
    fn test_tumble_start_offset_date_time() {
        let dt = Date::from_ymd_uncheck(2022, 2, 22).and_hms_uncheck(22, 22, 22);
        let window_size = 30;
        for offset in 0..window_size {
            for coefficient in 0..5 {
                let w = tumble_start_date_time(dt, Interval::from_minutes(window_size))
                    .unwrap()
                    .0;
                println!("{}", w);
                let w = tumble_start_offset_date_time(
                    dt,
                    Interval::from_minutes(window_size),
                    Interval::from_minutes(coefficient * window_size + offset),
                )
                .unwrap()
                .0;
                assert_eq!(w.year(), 2022);
                assert_eq!(w.month(), 2);
                assert_eq!(w.day(), 22);
                if offset > 22 {
                    assert_eq!(w.hour(), 21);
                    assert_eq!(w.minute(), 30 + offset as u32);
                } else {
                    assert_eq!(w.hour(), 22);
                    assert_eq!(w.minute(), offset as u32);
                }

                assert_eq!(w.second(), 0);
            }
        }
    }

    #[test]
    fn test_remainder_necessary() {
        let mut wrong_cnt = 0;
        for i in -30..30 {
            let timestamp_micro_second = Interval::from_minutes(i).usecs();
            let window_size = Interval::from_minutes(5);
            let window_start = get_window_start(timestamp_micro_second, window_size).unwrap();

            let window_size_micro_second = interval_to_micro_second(window_size).unwrap();
            let default_window_start = timestamp_micro_second
                - (timestamp_micro_second + window_size_micro_second) % window_size_micro_second;

            if timestamp_micro_second < default_window_start {
                // which is wrong
                wrong_cnt += 1;
            }

            assert!(timestamp_micro_second >= window_start)
        }
        assert_ne!(wrong_cnt, 0);
    }

    #[test]
    fn test_window_start_overflow() {
        get_window_start(i64::MIN, Interval::from_millis(20)).unwrap_err();
        interval_to_micro_second(Interval::from_month_day_usec(1, 1, i64::MAX)).unwrap_err();
    }
}

```

## High-Level Overview

This file (`tumble.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 206
- Total characters: 7569
- Identifiers found: 68

### Extracted Identifiers

The following 68 identifiers were extracted from this file:

- `DivisionByZero`
- `ExprError`
- `IntervalTestExt`
- `NumericOutOfRange`
- `RisingWave`
- `and_hms_uncheck`
- `and_utc`
- `assert_eq`
- `assert_ne`
- `cfg`
- `checked_add`
- `checked_interval_to_micro_second`
- `checked_mul`
- `checked_rem`
- `checked_sub`
- `day`
- `days`
- `default_window_start`
- `from_micros`
- `from_millis`
- `from_minutes`
- `from_month_day_usec`
- `from_timestamp_uncheck`
- `from_ymd_uncheck`
- `function`
- `get_window_start`
- `get_window_start_with_offset`
- `hour`
- `inline`
- `interval_to_micro_second`
- `into`
- `map`
- `minute`
- `month`
- `months`
- `num_traits`
- `offset_micro_second`
- `ok_or`
- `risingwave_common`
- `risingwave_expr`
- `second`
- `test_remainder_necessary`
- `test_tumble_start_date_time`
- `test_tumble_start_offset_date_time`
- `test_utils`
- `test_window_start_overflow`
- `timestamp_bin`
- `timestamp_date`
- `timestamp_micro_second`
- `timestamp_micros`

_(... and 18 more)_

## Code Structure

### Functions/Methods (13 found)

- `interval_to_micro_second()`
- `tumble_start_date()`
- `tumble_start_date_time()`
- `tumble_start_timestamptz()`
- `get_window_start()`
- `tumble_start_offset_date()`
- `tumble_start_offset_date_time()`
- `get_window_start_with_offset()`
- `tumble_start_offset_timestamptz()`
- `test_tumble_start_date_time()`
- `test_tumble_start_offset_date_time()`
- `test_remainder_necessary()`
- `test_window_start_overflow()`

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

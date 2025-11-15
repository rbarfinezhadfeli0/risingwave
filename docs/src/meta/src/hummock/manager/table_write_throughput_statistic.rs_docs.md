# Documentation: table_write_throughput_statistic.rs

## File Metadata
- **Path:** `src/meta/src/hummock/manager/table_write_throughput_statistic.rs`
- **Type:** .rs
- **Size:** 3822 characters, 116 lines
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

use std::collections::{HashMap, VecDeque};

#[derive(Debug, Clone)]
pub struct TableWriteThroughputStatistic {
    pub throughput: u64,
    pub timestamp_secs: i64,
}

impl AsRef<TableWriteThroughputStatistic> for TableWriteThroughputStatistic {
    fn as_ref(&self) -> &TableWriteThroughputStatistic {
        self
    }
}

impl TableWriteThroughputStatistic {
    pub fn is_expired(&self, max_statistic_expired_secs: i64, timestamp_secs: i64) -> bool {
        // max(0) is used to avoid overflow
        (timestamp_secs - self.timestamp_secs).max(0) > max_statistic_expired_secs
    }
}

#[derive(Debug, Clone)]
pub struct TableWriteThroughputStatisticManager {
    table_throughput: HashMap<u32, VecDeque<TableWriteThroughputStatistic>>,
    max_statistic_expired_secs: i64,
}

impl TableWriteThroughputStatisticManager {
    pub fn new(max_statistic_expired_secs: i64) -> Self {
        Self {
            table_throughput: HashMap::new(),
            max_statistic_expired_secs,
        }
    }

    pub fn add_table_throughput_with_ts(
        &mut self,
        table_id: u32,
        throughput: u64,
        timestamp_secs: i64,
    ) {
        let table_throughput = self.table_throughput.entry(table_id).or_default();
        table_throughput.push_back(TableWriteThroughputStatistic {
            throughput,
            timestamp_secs,
        });

        // skip expired statistics
        while let Some(statistic) = table_throughput.front() {
            if statistic.is_expired(self.max_statistic_expired_secs, timestamp_secs) {
                table_throughput.pop_front();
            } else {
                break;
            }
        }

        if table_throughput.is_empty() {
            self.table_throughput.remove(&table_id);
        }
    }

    // `get_table_throughput` return the statistics of the table with the given `table_id` within the given `window_secs`.
    // The statistics are sorted by timestamp in descending order.
    pub fn get_table_throughput_descending(
        &self,
        table_id: u32,
        window_secs: i64,
    ) -> impl Iterator<Item = &TableWriteThroughputStatistic> {
        let timestamp_secs = chrono::Utc::now().timestamp();
        self.table_throughput
            .get(&table_id)
            .into_iter()
            .flatten()
            .rev()
            .take_while(move |statistic| !statistic.is_expired(window_secs, timestamp_secs))
    }

    pub fn remove_table(&mut self, table_id: u32) {
        self.table_throughput.remove(&table_id);
    }

    // `avg_write_throughput` returns the average write throughput of the table with the given `table_id` within the given `window_secs`.
    pub fn avg_write_throughput(&self, table_id: u32, window_secs: i64) -> f64 {
        let mut total_throughput = 0;
        let mut total_count = 0;
        let mut statistic_iter = self
            .get_table_throughput_descending(table_id, window_secs)
            .peekable();

        if statistic_iter.peek().is_none() {
            return 0.0;
        }

        for statistic in statistic_iter {
            total_throughput += statistic.throughput;
            total_count += 1;
        }

        total_throughput as f64 / total_count as f64
    }
}

```

## High-Level Overview

This file (`table_write_throughput_statistic.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 116
- Total characters: 3822
- Identifiers found: 43

### Extracted Identifiers

The following 43 identifiers were extracted from this file:

- `AsRef`
- `HashMap`
- `RisingWave`
- `Some`
- `TableWriteThroughputStatistic`
- `TableWriteThroughputStatisticManager`
- `VecDeque`
- `add_table_throughput_with_ts`
- `as_ref`
- `avg_write_throughput`
- `derive`
- `entry`
- `flatten`
- `front`
- `get`
- `get_table_throughput`
- `get_table_throughput_descending`
- `into_iter`
- `is_empty`
- `is_expired`
- `is_none`
- `max`
- `max_statistic_expired_secs`
- `new`
- `now`
- `or_default`
- `overflow`
- `peek`
- `peekable`
- `pop_front`
- `push_back`
- `remove`
- `remove_table`
- `rev`
- `statistic_iter`
- `table_id`
- `table_throughput`
- `take_while`
- `timestamp`
- `timestamp_secs`
- `total_count`
- `total_throughput`
- `window_secs`

## Code Structure

### Functions/Methods (7 found)

- `as_ref()`
- `is_expired()`
- `new()`
- `add_table_throughput_with_ts()`
- `get_table_throughput_descending()`
- `remove_table()`
- `avg_write_throughput()`

### Types/Classes (2 found)

- `TableWriteThroughputStatistic`
- `TableWriteThroughputStatisticManager`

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

# Documentation: nexmark_source.rs

## File Metadata
- **Path:** `src/tests/simulation/tests/integration_tests/scale/nexmark_source.rs`
- **Type:** .rs
- **Size:** 3318 characters, 104 lines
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

use std::time::Duration;

use anyhow::Result;
use risingwave_simulation::cluster::Configuration;
use risingwave_simulation::ctl_ext::predicate::identity_contains;
use risingwave_simulation::nexmark::{NexmarkCluster, THROUGHPUT};
use tokio::time::sleep;

#[tokio::test]
async fn nexmark_source() -> Result<()> {
    nexmark_source_inner(false).await
}

#[tokio::test]
async fn nexmark_source_with_watermark() -> Result<()> {
    nexmark_source_inner(true).await
}

/// Check that everything works well after scaling of source-related executor.
async fn nexmark_source_inner(watermark: bool) -> Result<()> {
    let expected_events = 20 * THROUGHPUT;
    let expected_events_range = if watermark {
        // If there's watermark, we'll possibly get fewer events.
        (0.99 * expected_events as f64) as usize..=expected_events
    } else {
        // If there's no watermark, we'll get exactly the expected number of events.
        expected_events..=expected_events
    };

    let mut cluster = NexmarkCluster::new(
        Configuration::for_scale(),
        6,
        Some(expected_events),
        watermark,
    )
    .await?;

    // Materialize all sources so that we can also check whether the row id generator is working
    // correctly after scaling.
    // https://github.com/risingwavelabs/risingwave/issues/7103
    for table in ["person", "auction", "bid"] {
        cluster
            .run(&format!(
                "create materialized view materialized_{table} as select * from {table};"
            ))
            .await?;
    }

    macro_rules! reschedule {
        () => {
            let fragments = cluster
                .locate_fragments([identity_contains("StreamSource")])
                .await?;
            assert_eq!(fragments.len(), 3);
            for fragment in fragments {
                cluster.reschedule(fragment.random_reschedule()).await?;
            }
        };
    }

    sleep(Duration::from_secs(5)).await;
    reschedule!();

    sleep(Duration::from_secs(5)).await;
    reschedule!();

    sleep(Duration::from_secs(30)).await;

    // Check the total number of events.
    let result = cluster
        .run(
            r#"
with count_p as (select count(*) count_p from materialized_person),
     count_a as (select count(*) count_a from materialized_auction),
     count_b as (select count(*) count_b from materialized_bid)
select count_p + count_a + count_b from count_p, count_a, count_b;"#,
        )
        .await?;

    let actual_events: usize = result.trim().parse()?;
    assert!(
        expected_events_range.contains(&actual_events),
        "expected event num in {:?}, got {}",
        expected_events_range,
        actual_events
    );

    Ok(())
}

```

## High-Level Overview

This file (`nexmark_source.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 104
- Total characters: 3318
- Identifiers found: 34

### Extracted Identifiers

The following 34 identifiers were extracted from this file:

- `NexmarkCluster`
- `RisingWave`
- `Some`
- `StreamSource`
- `actual_events`
- `assert_eq`
- `contains`
- `count`
- `count_a`
- `count_b`
- `count_p`
- `ctl_ext`
- `expected_events`
- `expected_events_range`
- `for_scale`
- `from_secs`
- `identity_contains`
- `len`
- `locate_fragments`
- `macro_rules`
- `materialized_auction`
- `materialized_bid`
- `materialized_person`
- `new`
- `nexmark_source`
- `nexmark_source_inner`
- `nexmark_source_with_watermark`
- `parse`
- `random_reschedule`
- `reschedule`
- `risingwave_simulation`
- `run`
- `sleep`
- `trim`

## Code Structure

### Functions/Methods (3 found)

- `nexmark_source()`
- `nexmark_source_with_watermark()`
- `nexmark_source_inner()`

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

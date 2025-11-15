# Documentation: nexmark_q4.rs

## File Metadata
- **Path:** `src/tests/simulation/tests/integration_tests/scale/nexmark_q4.rs`
- **Type:** .rs
- **Size:** 7702 characters, 283 lines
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
use itertools::Itertools;
use risingwave_common::hash::WorkerSlotId;
use risingwave_simulation::cluster::{Configuration, KillOpts};
use risingwave_simulation::ctl_ext::predicate::{BoxedPredicate, identity_contains};
use risingwave_simulation::nexmark::queries::q4::*;
use risingwave_simulation::nexmark::{NexmarkCluster, THROUGHPUT};
use risingwave_simulation::utils::AssertResult;
use tokio::time::sleep;

#[cfg(target_os = "linux")]
const RESULT: &str = r#"
10 28586726.812614259597806215722
11 29089413.538191395961369622476
12 29245370.435142594296228150874
13 30910968.113309352517985611511
14 26961712.806972789115646258503
"#;

#[cfg(target_os = "macos")]
const RESULT: &str = r#"
10 28586726.810786106032906764168
11 29089413.531167690956979806848
12 29245370.427782888684452621895
13 30910968.113309352517985611511
14 26961712.806972789115646258503
"#;

async fn init() -> Result<NexmarkCluster> {
    let mut cluster =
        NexmarkCluster::new(Configuration::for_scale(), 6, Some(20 * THROUGHPUT), false).await?;
    cluster.run(CREATE).await?;
    Ok(cluster)
}

async fn wait_initial_data(cluster: &mut NexmarkCluster) -> Result<String> {
    cluster
        .wait_until_non_empty(SELECT, INITIAL_INTERVAL, INITIAL_TIMEOUT)
        .await
}

#[tokio::test]
async fn nexmark_q4_ref() -> Result<()> {
    let mut cluster = init().await?;

    sleep(Duration::from_secs(25)).await;
    cluster.run(SELECT).await?.assert_result_eq(RESULT);

    Ok(())
}

async fn nexmark_q4_common(
    predicates: impl IntoIterator<Item = BoxedPredicate>,
    recovery: bool,
) -> Result<()> {
    let mut cluster = init().await?;

    let fragment = cluster.locate_one_fragment(predicates).await?;
    let workers = fragment.all_worker_count().into_keys().collect_vec();

    // 0s
    wait_initial_data(&mut cluster)
        .await?
        .assert_result_ne(RESULT);

    // 0~10s
    cluster
        .reschedule(fragment.reschedule(
            [
                WorkerSlotId::new(workers[0], 0),
                WorkerSlotId::new(workers[0], 1),
            ],
            [],
        ))
        .await?;

    sleep(Duration::from_secs(5)).await;

    // 5~15s
    cluster.run(SELECT).await?.assert_result_ne(RESULT);
    cluster
        .reschedule(fragment.reschedule(
            [
                WorkerSlotId::new(workers[1], 0),
                WorkerSlotId::new(workers[1], 1),
            ],
            [
                WorkerSlotId::new(workers[0], 0),
                WorkerSlotId::new(workers[0], 1),
            ],
        ))
        .await?;

    sleep(Duration::from_secs(20)).await;

    if recovery {
        // Trigger recovery
        cluster.kill_node(&KillOpts::ALL).await;

        sleep(Duration::from_secs(5)).await;
    }

    // 25~35s
    cluster.run(SELECT).await?.assert_result_eq(RESULT);

    Ok(())
}

#[tokio::test]
async fn nexmark_q4_materialize_agg() -> Result<()> {
    nexmark_q4_common(
        [
            identity_contains("materialize"),
            identity_contains("hashagg"),
        ],
        false,
    )
    .await
}
#[tokio::test]
async fn nexmark_q4_materialize_agg_with_recovery() -> Result<()> {
    nexmark_q4_common(
        [
            identity_contains("materialize"),
            identity_contains("hashagg"),
        ],
        true,
    )
    .await
}

#[tokio::test]
async fn nexmark_q4_source() -> Result<()> {
    nexmark_q4_common([identity_contains("source: bid")], false).await
}

#[tokio::test]
async fn nexmark_q4_source_with_recovery() -> Result<()> {
    nexmark_q4_common([identity_contains("source: bid")], true).await
}

#[tokio::test]
async fn nexmark_q4_agg_join() -> Result<()> {
    nexmark_q4_common(
        [identity_contains("hashagg"), identity_contains("hashjoin")],
        false,
    )
    .await
}

#[tokio::test]
async fn nexmark_q4_cascade() -> Result<()> {
    let mut cluster = init().await?;

    let fragment_1 = cluster
        .locate_one_fragment([
            identity_contains("materialize"),
            identity_contains("hashagg"),
        ])
        .await?;
    let id_1 = fragment_1.id();

    let fragment_2 = cluster
        .locate_one_fragment([identity_contains("hashagg"), identity_contains("hashjoin")])
        .await?;
    let id_2 = fragment_2.id();

    // todo, fragment_1's worker
    let workers = fragment_1.all_worker_count().into_keys().collect_vec();

    // 0s
    wait_initial_data(&mut cluster)
        .await?
        .assert_result_ne(RESULT);

    // 0~10s
    cluster
        .reschedule(format!(
            "{}:[{}];{}:[{}]",
            fragment_1.id(),
            format_args!("{}:-2", workers[0]),
            fragment_2.id(),
            format_args!("{}:-1,{}:-1,{}:-1", workers[0], workers[1], workers[2]),
        ))
        .await?;

    sleep(Duration::from_secs(5)).await;

    // 5~15s
    cluster.run(SELECT).await?.assert_result_ne(RESULT);
    cluster
        .reschedule(format!(
            "{}:[{},{}];{}:[{},{}]",
            id_1,
            format_args!("{}:-1,{}:-1", workers[1], workers[2]),
            format_args!("{}:2", workers[0]),
            id_2,
            format_args!("{}:-1", workers[1]),
            format_args!("{}:1,{}:1", workers[0], workers[2]),
        ))
        .await?;

    sleep(Duration::from_secs(20)).await;

    // 25~35s
    cluster.run(SELECT).await?.assert_result_eq(RESULT);

    Ok(())
}

// https://github.com/risingwavelabs/risingwave/issues/5567
#[tokio::test]
async fn nexmark_q4_materialize_agg_cache_invalidation() -> Result<()> {
    let mut cluster = init().await?;

    let fragment = cluster
        .locate_one_fragment([
            identity_contains("materialize"),
            identity_contains("hashagg"),
        ])
        .await?;
    let id = fragment.id();
    let workers = fragment.all_worker_count().into_keys().collect_vec();

    // Let worker slot 0 handle all groups.
    cluster
        .reschedule(format!(
            "{}:[{}]",
            id,
            format_args!("{}:-1,{}:-2,{}:-2", workers[0], workers[1], workers[2]),
        ))
        .await?;
    sleep(Duration::from_secs(7)).await;
    let result_1 = cluster.run(SELECT).await?.assert_result_ne(RESULT);

    // Scale out.
    cluster
        .reschedule(format!(
            "{}:[{}]",
            id,
            format_args!("{}:1,{}:2,{}:2", workers[0], workers[1], workers[2]),
        ))
        .await?;
    sleep(Duration::from_secs(7)).await;
    cluster
        .run(SELECT)
        .await?
        .assert_result_ne(result_1)
        .assert_result_ne(RESULT);

    // Let worker slot 0 handle all groups again.
    // Note that there're only 5 groups, so if the worker slot 0 doesn't invalidate the cache
    // correctly, it will yield the wrong result.
    cluster
        .reschedule(format!(
            "{}:[{}]",
            id,
            format_args!("{}:-1,{}:-2,{}:-2", workers[0], workers[1], workers[2]),
        ))
        .await?;
    sleep(Duration::from_secs(20)).await;

    cluster.run(SELECT).await?.assert_result_eq(RESULT);

    Ok(())
}

```

## High-Level Overview

This file (`nexmark_q4.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 283
- Total characters: 7702
- Identifiers found: 40

### Extracted Identifiers

The following 40 identifiers were extracted from this file:

- `AssertResult`
- `BoxedPredicate`
- `IntoIterator`
- `KillOpts`
- `NexmarkCluster`
- `RisingWave`
- `Some`
- `WorkerSlotId`
- `all_worker_count`
- `assert_result_eq`
- `assert_result_ne`
- `cfg`
- `collect_vec`
- `ctl_ext`
- `for_scale`
- `format_args`
- `from_secs`
- `identity_contains`
- `init`
- `into_keys`
- `kill_node`
- `locate_one_fragment`
- `new`
- `nexmark_q4_agg_join`
- `nexmark_q4_cascade`
- `nexmark_q4_common`
- `nexmark_q4_materialize_agg`
- `nexmark_q4_materialize_agg_cache_invalidation`
- `nexmark_q4_materialize_agg_with_recovery`
- `nexmark_q4_ref`
- `nexmark_q4_source`
- `nexmark_q4_source_with_recovery`
- `reschedule`
- `risingwave_common`
- `risingwave_simulation`
- `run`
- `sleep`
- `target_os`
- `wait_initial_data`
- `wait_until_non_empty`

## Code Structure

### Functions/Methods (11 found)

- `init()`
- `wait_initial_data()`
- `nexmark_q4_ref()`
- `nexmark_q4_common()`
- `nexmark_q4_materialize_agg()`
- `nexmark_q4_materialize_agg_with_recovery()`
- `nexmark_q4_source()`
- `nexmark_q4_source_with_recovery()`
- `nexmark_q4_agg_join()`
- `nexmark_q4_cascade()`
- `nexmark_q4_materialize_agg_cache_invalidation()`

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

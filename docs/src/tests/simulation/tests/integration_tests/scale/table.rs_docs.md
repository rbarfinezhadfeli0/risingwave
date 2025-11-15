# Documentation: table.rs

## File Metadata
- **Path:** `src/tests/simulation/tests/integration_tests/scale/table.rs`
- **Type:** .rs
- **Size:** 4975 characters, 179 lines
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

use std::iter::repeat_with;

use anyhow::Result;
use itertools::Itertools;
use risingwave_common::hash::WorkerSlotId;
use risingwave_simulation::cluster::{Cluster, Configuration};
use risingwave_simulation::ctl_ext::predicate::identity_contains;

const ROOT_TABLE_CREATE: &str = "create table t (v1 int);";
const MV1: &str = "create materialized view m1 as select * from t;";

macro_rules! insert_and_flush {
    ($cluster:ident) => {{
        let mut session = $cluster.start_session();
        let values = repeat_with(|| rand::random::<i32>())
            .take(100)
            .map(|i| format!("({})", i))
            .join(",");
        session
            .run(format!("insert into t values {}", values))
            .await?;
        session.run("flush").await?;
    }};
}

#[tokio::test]
async fn test_table() -> Result<()> {
    let mut cluster = Cluster::start(Configuration::for_scale()).await?;
    cluster.run(ROOT_TABLE_CREATE).await?;

    let fragment = cluster
        .locate_one_fragment([identity_contains("dml"), identity_contains("source")])
        .await?;

    insert_and_flush!(cluster);

    let workers = fragment.all_worker_count().into_keys().collect_vec();

    cluster
        .reschedule(fragment.reschedule(
            [
                WorkerSlotId::new(workers[0], 0),
                WorkerSlotId::new(workers[1], 0),
                WorkerSlotId::new(workers[2], 0),
            ],
            [],
        ))
        .await?;

    insert_and_flush!(cluster);

    cluster
        .reschedule(fragment.reschedule(
            [WorkerSlotId::new(workers[0], 1)],
            [
                WorkerSlotId::new(workers[0], 0),
                WorkerSlotId::new(workers[2], 0),
            ],
        ))
        .await?;

    insert_and_flush!(cluster);

    Ok(())
}

#[tokio::test]
async fn test_mv_on_scaled_table() -> Result<()> {
    let mut cluster = Cluster::start(Configuration::for_scale()).await?;
    cluster.run(ROOT_TABLE_CREATE).await?;

    let fragment = cluster
        .locate_one_fragment([identity_contains("materialize")])
        .await?;

    let workers = fragment.all_worker_count().into_keys().collect_vec();

    cluster
        .reschedule(fragment.reschedule(
            [
                WorkerSlotId::new(workers[0], 0),
                WorkerSlotId::new(workers[1], 0),
                WorkerSlotId::new(workers[2], 0),
            ],
            [],
        ))
        .await?;

    insert_and_flush!(cluster);

    cluster
        .reschedule(fragment.reschedule(
            [WorkerSlotId::new(workers[0], 1)],
            [
                WorkerSlotId::new(workers[0], 0),
                WorkerSlotId::new(workers[2], 0),
            ],
        ))
        .await?;

    insert_and_flush!(cluster);

    cluster.run(MV1).await?;

    insert_and_flush!(cluster);

    Ok(())
}

#[tokio::test]
async fn test_scale_on_schema_change() -> Result<()> {
    let mut cluster = Cluster::start(Configuration::for_scale_no_shuffle()).await?;
    cluster.run(ROOT_TABLE_CREATE).await?;

    cluster.run(MV1).await?;

    let fragment = cluster
        .locate_one_fragment([identity_contains("materialize"), identity_contains("union")])
        .await?;

    let workers = fragment.all_worker_count().into_keys().collect_vec();

    cluster
        .reschedule(fragment.reschedule(
            [
                WorkerSlotId::new(workers[0], 0),
                WorkerSlotId::new(workers[1], 0),
                WorkerSlotId::new(workers[2], 0),
            ],
            [],
        ))
        .await?;

    insert_and_flush!(cluster);

    cluster.run("alter table t add column v2 int").await?;

    let fragment = cluster
        .locate_one_fragment([
            identity_contains("materialize"),
            identity_contains("StreamTableScan"),
        ])
        .await?;

    cluster
        .reschedule_resolve_no_shuffle(fragment.reschedule(
            [WorkerSlotId::new(workers[0], 1)],
            [
                WorkerSlotId::new(workers[0], 0),
                WorkerSlotId::new(workers[2], 0),
            ],
        ))
        .await?;

    let fragment = cluster
        .locate_one_fragment([identity_contains("materialize"), identity_contains("union")])
        .await?;
    let used = fragment.used_worker_slots();
    assert_eq!(used.len(), 4);

    insert_and_flush!(cluster);

    Ok(())
}

```

## High-Level Overview

This file (`table.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 179
- Total characters: 4975
- Identifiers found: 31

### Extracted Identifiers

The following 31 identifiers were extracted from this file:

- `RisingWave`
- `StreamTableScan`
- `WorkerSlotId`
- `all_worker_count`
- `assert_eq`
- `collect_vec`
- `ctl_ext`
- `for_scale`
- `for_scale_no_shuffle`
- `identity_contains`
- `insert_and_flush`
- `into_keys`
- `join`
- `len`
- `locate_one_fragment`
- `macro_rules`
- `map`
- `new`
- `repeat_with`
- `reschedule`
- `reschedule_resolve_no_shuffle`
- `risingwave_common`
- `risingwave_simulation`
- `run`
- `start`
- `start_session`
- `take`
- `test_mv_on_scaled_table`
- `test_scale_on_schema_change`
- `test_table`
- `used_worker_slots`

## Code Structure

### Functions/Methods (3 found)

- `test_table()`
- `test_mv_on_scaled_table()`
- `test_scale_on_schema_change()`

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

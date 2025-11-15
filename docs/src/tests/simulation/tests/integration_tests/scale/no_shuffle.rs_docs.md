# Documentation: no_shuffle.rs

## File Metadata
- **Path:** `src/tests/simulation/tests/integration_tests/scale/no_shuffle.rs`
- **Type:** .rs
- **Size:** 6314 characters, 212 lines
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
use itertools::Itertools;
use risingwave_common::hash::WorkerSlotId;
use risingwave_simulation::cluster::{Cluster, Configuration};
use risingwave_simulation::ctl_ext::predicate::{identity_contains, no_identity_contains};
use risingwave_simulation::utils::AssertResult;

#[tokio::test]
async fn test_delta_join() -> Result<()> {
    let mut cluster = Cluster::start(Configuration::for_scale_no_shuffle()).await?;
    let mut session = cluster.start_session();

    session.run("set rw_implicit_flush = true;").await?;
    session
        .run("set rw_streaming_enable_delta_join = true;")
        .await?;

    session
        .run("create table a (a1 int primary key, a2 int);")
        .await?;
    session
        .run("create table b (b1 int primary key, b2 int);")
        .await?;
    let [t1, t2]: [_; 2] = cluster
        .locate_fragments([identity_contains("materialize")])
        .await?
        .try_into()
        .unwrap();

    session
        .run("create materialized view v as select * from a join b on a.a1 = b.b1;")
        .await?;
    let lookup_fragments = cluster
        .locate_fragments([identity_contains("lookup")])
        .await?;
    assert_eq!(lookup_fragments.len(), 2, "failed to plan delta join");
    let union_fragment = cluster
        .locate_one_fragment([
            identity_contains("union"),
            no_identity_contains("materialize"), // skip union for table
        ])
        .await?;

    let mut test_times = 0;
    macro_rules! test_works {
        () => {
            let keys = || (0..100).map(|i| test_times * 100 + i);

            for key in keys() {
                session
                    .run(format!("insert into a values ({key}, 233)"))
                    .await?;
                session
                    .run(format!("insert into b values ({key}, 666)"))
                    .await?;
            }
            session.run("flush").await?;

            let result = keys()
                .rev()
                .map(|key| format!("{key} 233 {key} 666"))
                .join("\n");

            session
                .run("select * from v order by a1 desc limit 100;")
                .await?
                .assert_result_eq(result);

            #[allow(unused_assignments)]
            {
                test_times += 1;
            }
        };
    }

    test_works!();

    let workers = union_fragment.all_worker_count().into_keys().collect_vec();
    // Scale-in one side
    cluster
        .reschedule(format!("{}:[{}:-1]", t1.id(), workers[0]))
        .await?;

    test_works!();

    // Scale-in both sides together
    cluster
        .reschedule(format!(
            "{}:[{}];{}:[{}]",
            t1.id(),
            format_args!("{}:-1", workers[1]),
            t2.id(),
            format_args!("{}:-1, {}:-1", workers[0], workers[1])
        ))
        .await?;
    test_works!();

    // Scale-out one side
    cluster
        .reschedule(format!("{}:[{}:1]", t2.id(), workers[0]))
        .await?;
    test_works!();

    // Scale-out both sides together
    cluster
        .reschedule(format!(
            "{}:[{}];{}:[{}]",
            t1.id(),
            format_args!("{}:1,{}:1", workers[0], workers[1]),
            t2.id(),
            format_args!("{}:1", workers[1]),
        ))
        .await?;
    test_works!();

    // Scale-in join with union
    cluster
        .reschedule(format!(
            "{}:[{}];{}:[{}]",
            t1.id(),
            format_args!("{}:-1", workers[2]),
            t2.id(),
            format_args!("{}:-1", workers[2])
        ))
        .await?;
    test_works!();

    let result = cluster
        .reschedule(format!("{}:[{}:-1]", lookup_fragments[0].id(), workers[0]))
        .await;
    assert!(
        result.is_err(),
        "directly scale-in lookup (downstream) should fail"
    );

    Ok(())
}

#[tokio::test]
async fn test_share_multiple_no_shuffle_upstream() -> Result<()> {
    let mut cluster = Cluster::start(Configuration::for_scale_no_shuffle()).await?;
    let mut session = cluster.start_session();

    session.run("create table t (a int, b int);").await?;
    session
        .run("create materialized view mv as with cte as (select a, sum(b) sum from t group by a) select count(*) from cte c1 join cte c2 on c1.a = c2.a;")
        .await?;

    let fragment = cluster
        .locate_one_fragment([identity_contains("hashagg")])
        .await?;

    let workers = fragment.all_worker_count().into_keys().collect_vec();

    cluster
        .reschedule(fragment.reschedule([WorkerSlotId::new(workers[0], 0)], []))
        .await?;

    cluster
        .reschedule(fragment.reschedule([], [WorkerSlotId::new(workers[0], 0)]))
        .await?;

    Ok(())
}

#[tokio::test]
async fn test_resolve_no_shuffle_upstream() -> Result<()> {
    let mut cluster = Cluster::start(Configuration::for_scale_no_shuffle()).await?;
    let mut session = cluster.start_session();

    session.run("create table t (v int);").await?;
    session
        .run("create materialized view m1 as select * from t;")
        .await?;

    let fragment = cluster
        .locate_one_fragment([identity_contains("StreamTableScan")])
        .await?;

    let workers = fragment.all_worker_count().into_keys().collect_vec();

    let result = cluster
        .reschedule(fragment.reschedule([WorkerSlotId::new(workers[0], 0)], []))
        .await;

    assert!(result.is_err());

    cluster
        .reschedule_resolve_no_shuffle(fragment.reschedule([WorkerSlotId::new(workers[0], 0)], []))
        .await?;

    cluster
        .reschedule_resolve_no_shuffle(fragment.reschedule([], [WorkerSlotId::new(workers[0], 0)]))
        .await?;

    Ok(())
}

```

## High-Level Overview

This file (`no_shuffle.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 212
- Total characters: 6314
- Identifiers found: 48

### Extracted Identifiers

The following 48 identifiers were extracted from this file:

- `AssertResult`
- `RisingWave`
- `StreamTableScan`
- `WorkerSlotId`
- `all_worker_count`
- `allow`
- `assert_eq`
- `assert_result_eq`
- `collect_vec`
- `count`
- `ctl_ext`
- `for_scale_no_shuffle`
- `format_args`
- `identity_contains`
- `into_keys`
- `is_err`
- `join`
- `keys`
- `len`
- `locate_fragments`
- `locate_one_fragment`
- `lookup`
- `lookup_fragments`
- `macro_rules`
- `map`
- `new`
- `no_identity_contains`
- `reschedule`
- `reschedule_resolve_no_shuffle`
- `rev`
- `risingwave_common`
- `risingwave_simulation`
- `run`
- `rw_implicit_flush`
- `rw_streaming_enable_delta_join`
- `start`
- `start_session`
- `sum`
- `test_delta_join`
- `test_resolve_no_shuffle_upstream`
- `test_share_multiple_no_shuffle_upstream`
- `test_times`
- `test_works`
- `try_into`
- `union_fragment`
- `unused_assignments`
- `unwrap`
- `values`

## Code Structure

### Functions/Methods (3 found)

- `test_delta_join()`
- `test_share_multiple_no_shuffle_upstream()`
- `test_resolve_no_shuffle_upstream()`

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

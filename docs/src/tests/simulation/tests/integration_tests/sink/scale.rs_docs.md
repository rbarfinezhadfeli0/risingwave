# Documentation: scale.rs

## File Metadata
- **Path:** `src/tests/simulation/tests/integration_tests/sink/scale.rs`
- **Type:** .rs
- **Size:** 5748 characters, 184 lines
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
use std::sync::atomic::Ordering::Relaxed;
use std::time::Duration;

use anyhow::Result;
use itertools::Itertools;
use rand::{Rng, rng as thread_rng};
use risingwave_common::hash::WorkerSlotId;
use risingwave_simulation::cluster::{Cluster, KillOpts};
use risingwave_simulation::ctl_ext::predicate::identity_contains;
use tokio::time::sleep;

use crate::sink::utils::{
    CREATE_SINK, CREATE_SOURCE, DROP_SINK, DROP_SOURCE, SimulationTestSink, SimulationTestSource,
    start_sink_test_cluster,
};
use crate::{assert_eq_with_err_returned as assert_eq, assert_with_err_returned as assert};

async fn scale_and_check(
    cluster: &mut Cluster,
    test_sink: &SimulationTestSink,
    target_count: usize,
    schedule_plan: impl Iterator<Item = (String, usize)>,
) -> Result<()> {
    for (plan, expected_parallelism) in schedule_plan {
        let prev_count = test_sink.store.id_count();
        assert!(prev_count <= target_count);
        if prev_count == target_count {
            return Ok(());
        }
        cluster.reschedule(plan).await?;
        let after_count = test_sink.store.id_count();
        sleep(Duration::from_secs(10)).await;
        if thread_rng().random_bool(0.5) {
            sleep(Duration::from_secs(10)).await;
            let before_kill_count = test_sink.store.id_count();
            cluster.kill_node(&KillOpts::ALL).await;
            sleep(Duration::from_secs(10)).await;
        }
    }
    Ok(())
}

async fn scale_test_inner(is_decouple: bool, is_coordinated_sink: bool) -> Result<()> {
    let mut cluster = start_sink_test_cluster().await?;

    let source_parallelism = 6;

    let test_sink = SimulationTestSink::register_new(is_coordinated_sink);
    let test_source = SimulationTestSource::register_new(source_parallelism, 0..100000, 0.2, 20);

    let mut session = cluster.start_session();

    session.run("set streaming_parallelism = 6").await?;
    if is_decouple {
        session.run("set sink_decouple = true").await?;
    } else {
        session.run("set sink_decouple = false").await?;
    }
    session.run(CREATE_SOURCE).await?;
    session.run(CREATE_SINK).await?;
    test_sink.wait_initial_parallelism(6).await?;

    let mut sink_fragments = cluster
        .locate_fragments([identity_contains("Sink")])
        .await?;

    assert_eq!(sink_fragments.len(), 1);
    let fragment = sink_fragments.pop().unwrap();
    let id = fragment.id();

    let count = test_source.id_list.len();
    let workers = fragment.all_worker_count().into_keys().collect_vec();

    scale_and_check(
        &mut cluster,
        &test_sink,
        count,
        vec![
            // (format!("{id}-[1,2,3]"), 3),
            (
                fragment.reschedule(
                    [
                        WorkerSlotId::new(workers[0], 0),
                        WorkerSlotId::new(workers[1], 0),
                        WorkerSlotId::new(workers[1], 1),
                    ],
                    [],
                ),
                3,
            ),
            // (format!("{id}-[4,5]+[1,2]"), 3)
            (
                fragment.reschedule(
                    [
                        WorkerSlotId::new(workers[2], 0),
                        WorkerSlotId::new(workers[2], 1),
                    ],
                    [
                        WorkerSlotId::new(workers[0], 1),
                        WorkerSlotId::new(workers[1], 0),
                    ],
                ),
                3,
            ),
            // (format!("{id}+[3,4,5]"), 6),
            (
                fragment.reschedule(
                    [],
                    [
                        WorkerSlotId::new(workers[1], 1),
                        WorkerSlotId::new(workers[2], 0),
                        WorkerSlotId::new(workers[2], 1),
                    ],
                ),
                6,
            ),
        ]
        .into_iter(),
    )
    .await?;

    test_sink.store.wait_for_count(count).await?;

    let mut session = cluster.start_session();
    session.run(DROP_SINK).await?;
    session.run(DROP_SOURCE).await?;

    assert!(source_parallelism <= test_source.create_stream_count.load(Relaxed));

    assert_eq!(0, test_sink.parallelism_counter.load(Relaxed));
    assert!(test_sink.store.checkpoint_count() > 0);

    test_sink.store.check_simple_result(&test_source.id_list)?;
    assert!(test_sink.store.checkpoint_count() > 0);

    Ok(())
}

fn init_logger() {
    let _ = tracing_subscriber::fmt()
        .with_env_filter(tracing_subscriber::EnvFilter::from_default_env())
        .with_ansi(false)
        .try_init();
}

#[tokio::test]
async fn test_sink_scale() -> Result<()> {
    init_logger();
    scale_test_inner(false, false).await
}

#[tokio::test]
async fn test_coordinated_sink_scale() -> Result<()> {
    init_logger();
    scale_test_inner(false, true).await
}

#[tokio::test]
async fn test_sink_decouple_scale() -> Result<()> {
    init_logger();
    scale_test_inner(true, false).await
}

#[tokio::test]
async fn test_coordinated_sink_decouple_scale() -> Result<()> {
    init_logger();
    scale_test_inner(true, true).await
}

```

## High-Level Overview

This file (`scale.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 184
- Total characters: 5748
- Identifiers found: 69

### Extracted Identifiers

The following 69 identifiers were extracted from this file:

- `EnvFilter`
- `KillOpts`
- `RisingWave`
- `SimulationTestSink`
- `SimulationTestSource`
- `WorkerSlotId`
- `after_count`
- `all_worker_count`
- `assert_eq`
- `assert_eq_with_err_returned`
- `assert_with_err_returned`
- `before_kill_count`
- `check_simple_result`
- `checkpoint_count`
- `collect_vec`
- `create_stream_count`
- `ctl_ext`
- `expected_parallelism`
- `fmt`
- `for`
- `from_default_env`
- `from_secs`
- `id_count`
- `id_list`
- `identity_contains`
- `init_logger`
- `into_iter`
- `into_keys`
- `is_coordinated_sink`
- `is_decouple`
- `kill_node`
- `len`
- `load`
- `locate_fragments`
- `new`
- `parallelism_counter`
- `pop`
- `prev_count`
- `random_bool`
- `register_new`
- `reschedule`
- `risingwave_common`
- `risingwave_simulation`
- `run`
- `scale_and_check`
- `scale_test_inner`
- `schedule_plan`
- `sink_decouple`
- `sink_fragments`
- `sleep`

_(... and 19 more)_

## Code Structure

### Functions/Methods (7 found)

- `scale_and_check()`
- `scale_test_inner()`
- `init_logger()`
- `test_sink_scale()`
- `test_coordinated_sink_scale()`
- `test_sink_decouple_scale()`
- `test_coordinated_sink_decouple_scale()`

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

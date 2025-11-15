# Documentation: recovery.rs

## File Metadata
- **Path:** `src/tests/simulation/tests/integration_tests/sink/recovery.rs`
- **Type:** .rs
- **Size:** 3600 characters, 115 lines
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
use risingwave_simulation::cluster::{Cluster, KillOpts};
use tokio::time::sleep;

use crate::sink::utils::{
    CREATE_SINK, CREATE_SOURCE, DROP_SINK, DROP_SOURCE, SimulationTestSink, SimulationTestSource,
    start_sink_test_cluster,
};
use crate::{assert_eq_with_err_returned as assert_eq, assert_with_err_returned as assert};

async fn kill_and_check(
    cluster: &mut Cluster,
    test_sink: &SimulationTestSink,
    target: usize,
) -> anyhow::Result<()> {
    let mut prev_count = 0;
    sleep(Duration::from_secs(2)).await;
    for i in 0..5 {
        let curr_count = test_sink.store.id_count();
        if curr_count == target {
            assert!(i > 0, "test finish without kill");
            break;
        }
        assert!(
            curr_count >= prev_count,
            "not make progress between kill. Prev count {}, curr count {}, i {}",
            prev_count,
            curr_count,
            i
        );
        prev_count = curr_count;
        cluster.kill_node(&KillOpts::ALL).await;
        sleep(Duration::from_secs(10)).await;
    }
    Ok(())
}

async fn recovery_test_inner(is_decouple: bool, is_coordinated_sink: bool) -> Result<()> {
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

    let count = test_source.id_list.len();

    kill_and_check(&mut cluster, &test_sink, count).await?;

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

#[tokio::test]
async fn test_sink_recovery() -> Result<()> {
    recovery_test_inner(false, false).await
}

#[tokio::test]
async fn test_sink_decouple_recovery() -> Result<()> {
    recovery_test_inner(true, false).await
}

#[tokio::test]
async fn test_coordinated_sink_recovery() -> Result<()> {
    recovery_test_inner(false, true).await
}

#[tokio::test]
async fn test_coordinated_sink_decouple_recovery() -> Result<()> {
    recovery_test_inner(true, true).await
}

```

## High-Level Overview

This file (`recovery.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 115
- Total characters: 3600
- Identifiers found: 40

### Extracted Identifiers

The following 40 identifiers were extracted from this file:

- `KillOpts`
- `RisingWave`
- `SimulationTestSink`
- `SimulationTestSource`
- `assert_eq`
- `assert_eq_with_err_returned`
- `assert_with_err_returned`
- `check_simple_result`
- `checkpoint_count`
- `create_stream_count`
- `curr_count`
- `from_secs`
- `id_count`
- `id_list`
- `is_coordinated_sink`
- `is_decouple`
- `kill_and_check`
- `kill_node`
- `len`
- `load`
- `parallelism_counter`
- `prev_count`
- `recovery_test_inner`
- `register_new`
- `risingwave_simulation`
- `run`
- `sink_decouple`
- `sleep`
- `source_parallelism`
- `start_session`
- `start_sink_test_cluster`
- `streaming_parallelism`
- `test_coordinated_sink_decouple_recovery`
- `test_coordinated_sink_recovery`
- `test_sink`
- `test_sink_decouple_recovery`
- `test_sink_recovery`
- `test_source`
- `wait_for_count`
- `wait_initial_parallelism`

## Code Structure

### Functions/Methods (6 found)

- `kill_and_check()`
- `recovery_test_inner()`
- `test_sink_recovery()`
- `test_sink_decouple_recovery()`
- `test_coordinated_sink_recovery()`
- `test_coordinated_sink_decouple_recovery()`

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

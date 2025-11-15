# Documentation: rate_limit.rs

## File Metadata
- **Path:** `src/tests/simulation/tests/integration_tests/sink/rate_limit.rs`
- **Type:** .rs
- **Size:** 3138 characters, 90 lines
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
use tokio::time::sleep;

use crate::sink::utils::{
    CREATE_SINK, CREATE_SOURCE, DROP_SINK, DROP_SOURCE, SimulationTestSink, SimulationTestSource,
    start_sink_test_cluster,
};
use crate::{assert_eq_with_err_returned as assert_eq, assert_with_err_returned as assert};

#[tokio::test]
async fn test_sink_decouple_rate_limit() -> Result<()> {
    let mut cluster = start_sink_test_cluster().await?;

    let source_parallelism = 6;

    let test_sink = SimulationTestSink::register_new(false);
    // There will be 1000 * 0.2 = 200 rows generated
    let test_source = SimulationTestSource::register_new(source_parallelism, 0..1000, 0.2, 20);

    let mut session = cluster.start_session();

    session.run("set streaming_parallelism = 2").await?;
    session.run("set sink_decouple = true").await?;
    session.run("set sink_rate_limit = 0").await?;
    session.run(CREATE_SOURCE).await?;
    session.run(CREATE_SINK).await?;
    test_sink.wait_initial_parallelism(2).await?;

    // sink should not write anything due to 0 rate limit
    sleep(Duration::from_secs(1)).await;
    assert_eq!(0, test_sink.store.id_count());

    // sink should write small number of rows with rate limit set to 1
    // the estimated sink throughput is 2 rows per second and we use 8 rows as the upper bound to check
    session
        .run("alter sink test_sink set sink_rate_limit to 1")
        .await?;
    sleep(Duration::from_secs(1)).await;
    assert!(test_sink.store.id_count() > 0);
    assert!(test_sink.store.id_count() <= 8);

    // sink should be paused
    session
        .run("alter sink test_sink set sink_rate_limit to 0")
        .await?;
    sleep(Duration::from_secs(1)).await;
    let id_count = test_sink.store.id_count();
    sleep(Duration::from_secs(1)).await;
    assert_eq!(id_count, test_sink.store.id_count());

    // sink should be running without rate limit
    session
        .run("alter sink test_sink set sink_rate_limit to default")
        .await?;
    sleep(Duration::from_secs(1)).await;
    assert!(test_sink.store.id_count() > id_count);

    test_sink
        .store
        .wait_for_count(test_source.id_list.len())
        .await?;

    session.run(DROP_SINK).await?;
    session.run(DROP_SOURCE).await?;

    assert_eq!(0, test_sink.parallelism_counter.load(Relaxed));
    test_sink.store.check_simple_result(&test_source.id_list)?;
    assert!(test_sink.store.checkpoint_count() > 0);

    Ok(())
}

```

## High-Level Overview

This file (`rate_limit.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 90
- Total characters: 3138
- Identifiers found: 28

### Extracted Identifiers

The following 28 identifiers were extracted from this file:

- `RisingWave`
- `SimulationTestSink`
- `SimulationTestSource`
- `assert_eq`
- `assert_eq_with_err_returned`
- `assert_with_err_returned`
- `check_simple_result`
- `checkpoint_count`
- `from_secs`
- `id_count`
- `id_list`
- `len`
- `load`
- `parallelism_counter`
- `register_new`
- `run`
- `sink_decouple`
- `sink_rate_limit`
- `sleep`
- `source_parallelism`
- `start_session`
- `start_sink_test_cluster`
- `streaming_parallelism`
- `test_sink`
- `test_sink_decouple_rate_limit`
- `test_source`
- `wait_for_count`
- `wait_initial_parallelism`

## Code Structure

### Functions/Methods (1 found)

- `test_sink_decouple_rate_limit()`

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

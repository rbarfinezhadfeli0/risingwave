# Documentation: resource_group.rs

## File Metadata
- **Path:** `src/tests/simulation/tests/integration_tests/scale/resource_group.rs`
- **Type:** .rs
- **Size:** 4419 characters, 145 lines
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

use std::collections::HashMap;
use std::time::Duration;

use anyhow::Result;
use risingwave_common::config::default;
use risingwave_common::util::worker_util::DEFAULT_RESOURCE_GROUP;
use risingwave_simulation::cluster::{Cluster, Configuration};
use risingwave_simulation::ctl_ext::predicate::{identity_contains, no_identity_contains};
use risingwave_simulation::utils::AssertResult;
use tokio::time::sleep;

#[tokio::test]
async fn test_resource_group() -> Result<()> {
    let mut config = Configuration::for_arrangement_backfill();

    config.compute_nodes = 3;
    config.compute_node_cores = 2;
    config.compute_resource_groups = HashMap::from([
        (1, DEFAULT_RESOURCE_GROUP.to_owned()),
        (2, "test".to_owned()),
        (3, "test".to_owned()),
    ]);

    let mut cluster = Cluster::start(config).await?;
    let mut session = cluster.start_session();

    cluster.simple_kill_nodes(["compute-2", "compute-3"]).await;

    let compute_node_timeout = default::meta::max_heartbeat_interval_sec() as u64;
    let meta_parallelism_ctrl_period = default::meta::parallelism_control_trigger_period_sec();

    sleep(Duration::from_secs(compute_node_timeout * 2)).await;

    session.run("create table t(v int)").await?;
    session
        .run("create materialized view m as select * from t")
        .await?;

    assert!(
        session
            .run("alter table t set resource_group to 'test'")
            .await
            .is_err()
    );
    assert!(
        session
            .run("alter materialized view m set resource_group to 'test'")
            .await
            .is_err()
    );

    cluster.simple_restart_nodes(["compute-2"]).await;

    sleep(Duration::from_secs(meta_parallelism_ctrl_period * 2)).await;

    let union_fragment = cluster
        .locate_one_fragment([identity_contains("union")])
        .await?;

    let mat_fragment = cluster
        .locate_one_fragment([
            identity_contains("materialize"),
            no_identity_contains("union"),
        ])
        .await?;

    assert_eq!(union_fragment.inner.actors.len(), 2);
    assert_eq!(mat_fragment.inner.actors.len(), 2);

    let _ = session
        .run("alter materialized view m set resource_group to 'test'")
        .await?;

    let mat_fragment = cluster
        .locate_one_fragment([
            identity_contains("materialize"),
            no_identity_contains("union"),
        ])
        .await?;

    assert_eq!(mat_fragment.inner.actors.len(), 2);

    cluster.simple_restart_nodes(["compute-3"]).await;

    sleep(Duration::from_secs(meta_parallelism_ctrl_period * 2)).await;

    let union_fragment = cluster
        .locate_one_fragment([identity_contains("union")])
        .await?;

    let mat_fragment = cluster
        .locate_one_fragment([
            identity_contains("materialize"),
            no_identity_contains("union"),
        ])
        .await?;

    assert_eq!(union_fragment.inner.actors.len(), 2);
    assert_eq!(mat_fragment.inner.actors.len(), 4);

    session
        .run("select resource_group from rw_streaming_jobs where name = 'm'")
        .await?
        .assert_result_eq("test");

    let _ = session
        .run("alter materialized view m reset resource_group;")
        .await?;

    session
        .run("select resource_group from rw_streaming_jobs where name = 'm'")
        .await?
        .assert_result_eq(DEFAULT_RESOURCE_GROUP);

    let union_fragment = cluster
        .locate_one_fragment([identity_contains("union")])
        .await?;

    let mat_fragment = cluster
        .locate_one_fragment([
            identity_contains("materialize"),
            no_identity_contains("union"),
        ])
        .await?;

    assert_eq!(union_fragment.inner.actors.len(), 2);
    assert_eq!(mat_fragment.inner.actors.len(), 2);

    Ok(())
}

```

## High-Level Overview

This file (`resource_group.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 145
- Total characters: 4419
- Identifiers found: 36

### Extracted Identifiers

The following 36 identifiers were extracted from this file:

- `AssertResult`
- `HashMap`
- `RisingWave`
- `assert_eq`
- `assert_result_eq`
- `compute_node_cores`
- `compute_node_timeout`
- `compute_nodes`
- `compute_resource_groups`
- `ctl_ext`
- `for_arrangement_backfill`
- `from`
- `from_secs`
- `identity_contains`
- `is_err`
- `len`
- `locate_one_fragment`
- `mat_fragment`
- `max_heartbeat_interval_sec`
- `meta_parallelism_ctrl_period`
- `no_identity_contains`
- `parallelism_control_trigger_period_sec`
- `resource_group`
- `risingwave_common`
- `risingwave_simulation`
- `run`
- `rw_streaming_jobs`
- `simple_kill_nodes`
- `simple_restart_nodes`
- `sleep`
- `start`
- `start_session`
- `test_resource_group`
- `to_owned`
- `union_fragment`
- `worker_util`

## Code Structure

### Functions/Methods (1 found)

- `test_resource_group()`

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

# Documentation: adaptive_strategy.rs

## File Metadata
- **Path:** `src/tests/simulation/tests/integration_tests/scale/adaptive_strategy.rs`
- **Type:** .rs
- **Size:** 6083 characters, 155 lines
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
use risingwave_common::util::worker_util::DEFAULT_RESOURCE_GROUP;
use risingwave_simulation::cluster::{Cluster, Configuration};
use risingwave_simulation::utils::AssertResult;
use tokio::time::sleep;

#[tokio::test]
async fn test_adaptive_strategy_create() -> Result<()> {
    // 3cn * 2core
    let config = Configuration::for_auto_parallelism(10, true);

    assert_eq!(config.compute_node_cores * config.compute_nodes, 6);

    let mut cluster = Cluster::start(config).await?;
    let mut session = cluster.start_session();
    session
        .run("alter system set adaptive_parallelism_strategy to AUTO")
        .await?;
    session.run("create table t_auto(v int)").await?;
    session.run("select distinct parallelism from rw_fragment_parallelism where name = 't_auto' and distribution_type = 'HASH';").await?.assert_result_eq("6");

    session
        .run("alter system set adaptive_parallelism_strategy to FULL")
        .await?;
    session.run("create table t_full(v int)").await?;
    session.run("select distinct parallelism from rw_fragment_parallelism where name = 't_full' and distribution_type = 'HASH';").await?.assert_result_eq("6");

    session
        .run("alter system set adaptive_parallelism_strategy to 'BOUNDED(2)'")
        .await?;
    session.run("create table t_bounded_2(v int)").await?;
    session.run("select distinct parallelism from rw_fragment_parallelism where name = 't_bounded_2' and distribution_type = 'HASH';").await?.assert_result_eq("2");

    session
        .run("alter system set adaptive_parallelism_strategy to 'RATIO(0.5)'")
        .await?;
    session.run("create table t_ratio_half(v int)").await?;
    session.run("select distinct parallelism from rw_fragment_parallelism where name = 't_ratio_half' and distribution_type = 'HASH';").await?.assert_result_eq("3");

    session
        .run("alter system set adaptive_parallelism_strategy to 'RATIO(0.00001)'")
        .await?;
    session.run("create table t_ratio_min(v int)").await?;
    session.run("select distinct parallelism from rw_fragment_parallelism where name = 't_ratio_min' and distribution_type = 'HASH';").await?.assert_result_eq("1");

    Ok(())
}

#[tokio::test]
async fn test_adaptive_strategy_alter() -> Result<()> {
    // 3cn * 2core
    let config = Configuration::for_auto_parallelism(10, true);

    assert_eq!(config.compute_node_cores * config.compute_nodes, 6);

    let mut cluster = Cluster::start(config).await?;
    let mut session = cluster.start_session();

    session
        .run("alter system set adaptive_parallelism_strategy to AUTO")
        .await?;
    session.run("create table t(v int)").await?;

    session.run("select distinct parallelism from rw_fragment_parallelism where name = 't' and distribution_type = 'HASH';").await?.assert_result_eq("6");

    session
        .run("alter system set adaptive_parallelism_strategy to FULL")
        .await?;

    session.run("select distinct parallelism from rw_fragment_parallelism where name = 't' and distribution_type = 'HASH';").await?.assert_result_eq("6");

    session
        .run("alter system set adaptive_parallelism_strategy to 'BOUNDED(2)'")
        .await?;

    sleep(Duration::from_secs(100)).await;

    session.run("select distinct parallelism from rw_fragment_parallelism where name = 't' and distribution_type = 'HASH';").await?.assert_result_eq("2");

    session
        .run("alter system set adaptive_parallelism_strategy to 'RATIO(0.5)'")
        .await?;

    sleep(Duration::from_secs(100)).await;
    session.run("select distinct parallelism from rw_fragment_parallelism where name = 't' and distribution_type = 'HASH';").await?.assert_result_eq("3");

    Ok(())
}

#[tokio::test]
async fn test_adaptive_strategy_alter_resource_group() -> Result<()> {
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

    session
        .run("SET STREAMING_USE_ARRANGEMENT_BACKFILL = true;")
        .await?;

    session
        .run("alter system set adaptive_parallelism_strategy to AUTO")
        .await?;

    session.run("create table t(v int)").await?;
    session
        .run("create materialized view m as select * from t")
        .await?;

    session.run("select distinct parallelism from rw_fragment_parallelism where name = 't' and distribution_type = 'HASH';").await?.assert_result_eq("2");

    session.run("select distinct parallelism from rw_fragment_parallelism where name = 'm' and distribution_type = 'HASH';").await?.assert_result_eq("2");

    session
        .run("alter materialized view m set resource_group to 'test'")
        .await?;

    session.run("select distinct parallelism from rw_fragment_parallelism where name = 'm' and distribution_type = 'HASH';").await?.assert_result_eq("4");

    session
        .run("alter system set adaptive_parallelism_strategy to 'BOUNDED(2)'")
        .await?;

    sleep(Duration::from_secs(100)).await;

    session.run("select distinct parallelism from rw_fragment_parallelism where name = 'm' and distribution_type = 'HASH';").await?.assert_result_eq("2");

    Ok(())
}

```

## High-Level Overview

This file (`adaptive_strategy.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 155
- Total characters: 6083
- Identifiers found: 34

### Extracted Identifiers

The following 34 identifiers were extracted from this file:

- `AssertResult`
- `BOUNDED`
- `HashMap`
- `RATIO`
- `RisingWave`
- `adaptive_parallelism_strategy`
- `assert_eq`
- `assert_result_eq`
- `compute_node_cores`
- `compute_nodes`
- `compute_resource_groups`
- `distribution_type`
- `for_arrangement_backfill`
- `for_auto_parallelism`
- `from`
- `from_secs`
- `resource_group`
- `risingwave_common`
- `risingwave_simulation`
- `run`
- `rw_fragment_parallelism`
- `sleep`
- `start`
- `start_session`
- `t_auto`
- `t_bounded_2`
- `t_full`
- `t_ratio_half`
- `t_ratio_min`
- `test_adaptive_strategy_alter`
- `test_adaptive_strategy_alter_resource_group`
- `test_adaptive_strategy_create`
- `to_owned`
- `worker_util`

## Code Structure

### Functions/Methods (3 found)

- `test_adaptive_strategy_create()`
- `test_adaptive_strategy_alter()`
- `test_adaptive_strategy_alter_resource_group()`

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

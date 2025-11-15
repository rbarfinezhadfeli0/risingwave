# Documentation: schedulability.rs

## File Metadata
- **Path:** `src/tests/simulation/tests/integration_tests/scale/schedulability.rs`
- **Type:** .rs
- **Size:** 3463 characters, 117 lines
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

use std::collections::HashSet;

use anyhow::Result;
use risingwave_common::hash::WorkerSlotId;
use risingwave_pb::common::{WorkerNode, WorkerType};
use risingwave_simulation::cluster::{Cluster, Configuration};

#[tokio::test]
async fn test_cordon_normal() -> Result<()> {
    let mut cluster = Cluster::start(Configuration::for_scale()).await?;
    let mut session = cluster.start_session();

    let mut workers: Vec<WorkerNode> = cluster
        .get_cluster_info()
        .await?
        .worker_nodes
        .into_iter()
        .filter(|worker| {
            worker.r#type() == WorkerType::ComputeNode
                && worker.property.as_ref().unwrap().is_streaming
        })
        .collect();

    let cordoned_worker = workers.pop().unwrap();
    let rest_worker_slots: HashSet<_> = workers
        .iter()
        .flat_map(|worker| {
            (0..worker.compute_node_parallelism()).map(|idx| WorkerSlotId::new(worker.id, idx as _))
        })
        .collect();

    cluster.cordon_worker(cordoned_worker.id).await?;

    session.run("create table t (v int);").await?;

    let fragments = cluster.locate_fragments([]).await?;

    for fragment in fragments {
        let used_worker_slots = fragment.used_worker_slots();

        assert_eq!(used_worker_slots, rest_worker_slots);
    }

    session.run("drop table t;").await?;

    cluster.uncordon_worker(cordoned_worker.id).await?;

    session.run("create table t2 (v int);").await?;

    let fragments = cluster.locate_fragments([]).await?;

    for fragment in fragments {
        let all_worker_slots = fragment.all_worker_slots();
        let used_worker_slots = fragment.used_worker_slots();
        assert_eq!(used_worker_slots, all_worker_slots);
    }

    Ok(())
}

#[tokio::test]
async fn test_cordon_no_shuffle_failed() -> Result<()> {
    let mut cluster = Cluster::start(Configuration::for_scale()).await?;
    let mut session = cluster.start_session();

    let mut workers: Vec<WorkerNode> = cluster
        .get_cluster_info()
        .await?
        .worker_nodes
        .into_iter()
        .filter(|worker| {
            worker.r#type() == WorkerType::ComputeNode
                && worker.property.as_ref().unwrap().is_streaming
        })
        .collect();

    session.run("create table t1 (v int);").await?;

    let cordoned_worker = workers.pop().unwrap();

    cluster.cordon_worker(cordoned_worker.id).await?;

    session.run("create table t2 (v int);").await?;

    let result = session
        .run("create materialized view mv1 as select * from t1;")
        .await;

    assert!(result.is_err());

    session
        .run("create materialized view mv2 as select * from t2;")
        .await?;

    cluster.uncordon_worker(cordoned_worker.id).await?;

    session
        .run("create materialized view mv1 as select * from t1;")
        .await?;

    Ok(())
}

```

## High-Level Overview

This file (`schedulability.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 117
- Total characters: 3463
- Identifiers found: 39

### Extracted Identifiers

The following 39 identifiers were extracted from this file:

- `ComputeNode`
- `HashSet`
- `RisingWave`
- `WorkerNode`
- `WorkerSlotId`
- `WorkerType`
- `all_worker_slots`
- `as_ref`
- `assert_eq`
- `collect`
- `compute_node_parallelism`
- `cordon_worker`
- `cordoned_worker`
- `filter`
- `flat_map`
- `for_scale`
- `get_cluster_info`
- `into_iter`
- `is_err`
- `is_streaming`
- `iter`
- `locate_fragments`
- `map`
- `new`
- `pop`
- `rest_worker_slots`
- `risingwave_common`
- `risingwave_pb`
- `risingwave_simulation`
- `run`
- `start`
- `start_session`
- `test_cordon_no_shuffle_failed`
- `test_cordon_normal`
- `type`
- `uncordon_worker`
- `unwrap`
- `used_worker_slots`
- `worker_nodes`

## Code Structure

### Functions/Methods (2 found)

- `test_cordon_normal()`
- `test_cordon_no_shuffle_failed()`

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

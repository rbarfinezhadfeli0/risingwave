# Documentation: profile.rs

## File Metadata
- **Path:** `src/ctl/src/cmd_impl/profile.rs`
- **Type:** .rs
- **Size:** 4775 characters, 140 lines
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

use std::path::PathBuf;

use chrono::prelude::Local;
use futures::future::try_join_all;
use risingwave_pb::common::WorkerType;
use risingwave_pb::monitor_service::ProfilingResponse;
use risingwave_rpc_client::ComputeClientPool;
use thiserror_ext::AsReport;
use tokio::fs::{File, create_dir_all};
use tokio::io::AsyncWriteExt;

use crate::CtlContext;

pub async fn cpu_profile(context: &CtlContext, sleep_s: u64) -> anyhow::Result<()> {
    let meta_client = context.meta_client().await?;

    let workers = meta_client.get_cluster_info().await?.worker_nodes;
    let compute_nodes = workers
        .into_iter()
        .filter(|w| w.r#type() == WorkerType::ComputeNode);

    let clients = ComputeClientPool::adhoc();

    let profile_root_path = std::env::var("PREFIX_PROFILING").unwrap_or_else(|_| {
        tracing::info!("PREFIX_PROFILING is not set, using current directory");
        "./".to_owned()
    });
    let profile_root_path = PathBuf::from(&profile_root_path);
    let dir_name = Local::now().format("%Y-%m-%d-%H-%M-%S").to_string();
    let dir_path = profile_root_path.join(dir_name);
    create_dir_all(&dir_path).await?;

    let mut profile_futs = vec![];

    // FIXME: the compute node may not be accessible directly from risectl, we may let the meta
    // service collect the reports from all compute nodes in the future.
    for cn in compute_nodes {
        let client = clients.get(&cn).await?;

        let dir_path_ref = &dir_path;

        let fut = async move {
            let response = client.profile(sleep_s).await;
            let host_addr = cn.get_host().expect("Should have host address");
            let node_name = format!(
                "compute-node-{}-{}",
                host_addr.get_host().replace('.', "-"),
                host_addr.get_port()
            );
            let svg_file_name = format!("{}.svg", node_name);
            match response {
                Ok(ProfilingResponse { result }) => {
                    let mut file = File::create(dir_path_ref.join(svg_file_name)).await?;
                    file.write_all(&result).await?;
                }
                Err(err) => {
                    tracing::error!(
                        error = %err.as_report(),
                        %node_name,
                        "Failed to get profiling result",
                    );
                }
            }
            Ok::<_, anyhow::Error>(())
        };
        profile_futs.push(fut);
    }

    try_join_all(profile_futs).await?;

    println!("Profiling results are saved at {}", dir_path.display());

    Ok(())
}

pub async fn heap_profile(context: &CtlContext, dir: Option<String>) -> anyhow::Result<()> {
    let dir = dir.unwrap_or_default();
    let meta_client = context.meta_client().await?;

    let workers = meta_client.get_cluster_info().await?.worker_nodes;
    let compute_nodes = workers
        .into_iter()
        .filter(|w| w.r#type() == WorkerType::ComputeNode);

    let clients = ComputeClientPool::adhoc();

    let mut profile_futs = vec![];

    // FIXME: the compute node may not be accessible directly from risectl, we may let the meta
    // service collect the reports from all compute nodes in the future.
    for cn in compute_nodes {
        let client = clients.get(&cn).await?;
        let dir = &dir;

        let fut = async move {
            let response = client.heap_profile(dir.clone()).await;
            let host_addr = cn.get_host().expect("Should have host address");

            let node_name = format!(
                "compute-node-{}-{}",
                host_addr.get_host().replace('.', "-"),
                host_addr.get_port()
            );

            if let Err(err) = response {
                tracing::error!(
                    error = %err.as_report(),
                    %node_name,
                    "Failed to dump profile",
                );
            }
            Ok::<_, anyhow::Error>(())
        };
        profile_futs.push(fut);
    }

    try_join_all(profile_futs).await?;

    println!(
        "Profiling results are saved at {} on each compute nodes",
        PathBuf::from(dir).display()
    );

    Ok(())
}

```

## High-Level Overview

This file (`profile.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 140
- Total characters: 4775
- Identifiers found: 56

### Extracted Identifiers

The following 56 identifiers were extracted from this file:

- `AsReport`
- `AsyncWriteExt`
- `ComputeClientPool`
- `ComputeNode`
- `CtlContext`
- `Err`
- `PathBuf`
- `ProfilingResponse`
- `RisingWave`
- `WorkerType`
- `adhoc`
- `as_report`
- `clone`
- `compute_nodes`
- `cpu_profile`
- `create`
- `create_dir_all`
- `dir_name`
- `dir_path`
- `dir_path_ref`
- `display`
- `expect`
- `filter`
- `format`
- `from`
- `get`
- `get_cluster_info`
- `get_host`
- `get_port`
- `heap_profile`
- `host_addr`
- `into_iter`
- `join`
- `meta_client`
- `monitor_service`
- `node_name`
- `now`
- `profile`
- `profile_futs`
- `profile_root_path`
- `push`
- `replace`
- `risingwave_pb`
- `risingwave_rpc_client`
- `sleep_s`
- `svg_file_name`
- `thiserror_ext`
- `to_owned`
- `to_string`
- `try_join_all`

_(... and 6 more)_

## Code Structure

### Functions/Methods (2 found)

- `cpu_profile()`
- `heap_profile()`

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

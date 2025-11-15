# Documentation: cluster_limit_service.rs

## File Metadata
- **Path:** `src/meta/service/src/cluster_limit_service.rs`
- **Type:** .rs
- **Size:** 3766 characters, 109 lines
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

use risingwave_common::util::cluster_limit::{
    ActorCountPerParallelism, ClusterLimit, WorkerActorCount,
};
use risingwave_meta::MetaResult;
use risingwave_meta::manager::{MetaSrvEnv, MetadataManager};
use risingwave_meta_model::WorkerId;
use risingwave_pb::common::WorkerType;
use risingwave_pb::common::worker_node::State;
use risingwave_pb::meta::cluster_limit_service_server::ClusterLimitService;
use risingwave_pb::meta::{GetClusterLimitsRequest, GetClusterLimitsResponse};
use tonic::{Request, Response, Status};

#[derive(Clone)]
pub struct ClusterLimitServiceImpl {
    env: MetaSrvEnv,
    metadata_manager: MetadataManager,
}

impl ClusterLimitServiceImpl {
    pub fn new(env: MetaSrvEnv, metadata_manager: MetadataManager) -> Self {
        ClusterLimitServiceImpl {
            env,
            metadata_manager,
        }
    }

    async fn get_active_actor_limit(&self) -> MetaResult<Option<ClusterLimit>> {
        let (soft_limit, hard_limit) = (
            self.env.opts.actor_cnt_per_worker_parallelism_soft_limit,
            self.env.opts.actor_cnt_per_worker_parallelism_hard_limit,
        );

        let running_worker_parallelism: HashMap<WorkerId, usize> = self
            .metadata_manager
            .list_worker_node(Some(WorkerType::ComputeNode), Some(State::Running))
            .await?
            .into_iter()
            .map(|e| (e.id as _, e.compute_node_parallelism()))
            .collect();
        let worker_actor_count: HashMap<u32, WorkerActorCount> = self
            .metadata_manager
            .worker_actor_count()
            .await?
            .into_iter()
            .filter_map(|(worker_id, actor_count)| {
                running_worker_parallelism
                    .get(&worker_id)
                    .map(|parallelism| {
                        (
                            worker_id as _,
                            WorkerActorCount {
                                actor_count,
                                parallelism: *parallelism,
                            },
                        )
                    })
            })
            .collect();

        let limit = ActorCountPerParallelism {
            worker_id_to_actor_count: worker_actor_count,
            hard_limit,
            soft_limit,
        };

        if limit.exceed_limit() {
            Ok(Some(ClusterLimit::ActorCount(limit)))
        } else {
            Ok(None)
        }
    }
}

#[async_trait::async_trait]
impl ClusterLimitService for ClusterLimitServiceImpl {
    #[cfg_attr(coverage, coverage(off))]
    async fn get_cluster_limits(
        &self,
        _request: Request<GetClusterLimitsRequest>,
    ) -> Result<Response<GetClusterLimitsResponse>, Status> {
        // TODO: support more limits
        match self.get_active_actor_limit().await {
            Ok(Some(limit)) => Ok(Response::new(GetClusterLimitsResponse {
                active_limits: vec![limit.into()],
            })),
            Ok(None) => Ok(Response::new(GetClusterLimitsResponse {
                active_limits: vec![],
            })),
            Err(e) => Err(e.into()),
        }
    }
}

```

## High-Level Overview

This file (`cluster_limit_service.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 109
- Total characters: 3766
- Identifiers found: 53

### Extracted Identifiers

The following 53 identifiers were extracted from this file:

- `ActorCount`
- `ActorCountPerParallelism`
- `ClusterLimit`
- `ClusterLimitService`
- `ClusterLimitServiceImpl`
- `ComputeNode`
- `Err`
- `GetClusterLimitsRequest`
- `GetClusterLimitsResponse`
- `HashMap`
- `MetaResult`
- `MetaSrvEnv`
- `MetadataManager`
- `RisingWave`
- `Some`
- `WorkerActorCount`
- `WorkerId`
- `WorkerType`
- `active_limits`
- `actor_cnt_per_worker_parallelism_hard_limit`
- `actor_cnt_per_worker_parallelism_soft_limit`
- `actor_count`
- `async_trait`
- `cfg_attr`
- `cluster_limit`
- `cluster_limit_service_server`
- `collect`
- `compute_node_parallelism`
- `coverage`
- `derive`
- `exceed_limit`
- `filter_map`
- `get`
- `get_active_actor_limit`
- `get_cluster_limits`
- `hard_limit`
- `into`
- `into_iter`
- `let`
- `list_worker_node`
- `map`
- `metadata_manager`
- `new`
- `risingwave_common`
- `risingwave_meta`
- `risingwave_meta_model`
- `risingwave_pb`
- `running_worker_parallelism`
- `soft_limit`
- `worker_actor_count`

_(... and 3 more)_

## Code Structure

### Functions/Methods (3 found)

- `new()`
- `get_active_actor_limit()`
- `get_cluster_limits()`

### Types/Classes (1 found)

- `ClusterLimitServiceImpl`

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

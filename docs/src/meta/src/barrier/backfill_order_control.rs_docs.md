# Documentation: backfill_order_control.rs

## File Metadata
- **Path:** `src/meta/src/barrier/backfill_order_control.rs`
- **Type:** .rs
- **Size:** 6308 characters, 161 lines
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

use std::collections::{HashMap, HashSet};

use risingwave_pb::stream_plan::FragmentTypeFlag;

use crate::model::{FragmentId, StreamJobFragments};

/// This is the "global" `fragment_id`.
/// The local `fragment_id` is namespaced by the `fragment_id`.
pub type ActorId = u32;

#[derive(Clone, Debug, Default)]
pub struct BackfillNode {
    fragment_id: FragmentId,
    /// How many more actors need to finish,
    /// before this fragment can finish backfilling.
    remaining_actors: HashSet<ActorId>,
    /// How many more dependencies need to finish,
    /// before this fragment can be backfilled.
    remaining_dependencies: HashSet<FragmentId>,
    children: Vec<FragmentId>,
}

/// Actor done                   -> update `fragment_id` state
/// Operator done                -> update downstream operator dependency
/// Operator's dependencies done -> queue operator for backfill
#[derive(Clone, Debug, Default)]
pub struct BackfillOrderState {
    // The order plan.
    current_backfill_nodes: HashMap<FragmentId, BackfillNode>,
    // Remaining nodes to finish
    remaining_backfill_nodes: HashMap<FragmentId, BackfillNode>,
    // The mapping between actors and fragment_ids
    actor_to_fragment_id: HashMap<ActorId, FragmentId>,
}

/// Get nodes with some dependencies.
/// These should initially be paused until their dependencies are done.
pub fn get_nodes_with_backfill_dependencies(
    backfill_orders: &HashMap<FragmentId, Vec<FragmentId>>,
) -> HashSet<FragmentId> {
    backfill_orders.values().flatten().copied().collect()
}

// constructor
impl BackfillOrderState {
    pub fn new(
        backfill_orders: HashMap<FragmentId, Vec<FragmentId>>,
        stream_job_fragments: &StreamJobFragments,
    ) -> Self {
        tracing::debug!(?backfill_orders, "initialize backfill order state");
        let actor_to_fragment_id = stream_job_fragments.actor_fragment_mapping();

        let mut backfill_nodes: HashMap<FragmentId, BackfillNode> = HashMap::new();

        for fragment in stream_job_fragments.fragments() {
            if fragment.fragment_type_mask & (FragmentTypeFlag::StreamScan as u32) > 0 {
                let fragment_id = fragment.fragment_id;
                backfill_nodes.insert(
                    fragment_id,
                    BackfillNode {
                        fragment_id,
                        remaining_actors: stream_job_fragments
                            .fragment_actors(fragment_id)
                            .iter()
                            .map(|actor| actor.actor_id)
                            .collect(),
                        remaining_dependencies: Default::default(),
                        children: backfill_orders
                            .get(&fragment_id)
                            .cloned()
                            .unwrap_or_else(Vec::new),
                    },
                );
            }
        }

        for (fragment_id, children) in backfill_orders {
            for child in &children {
                let child_node = backfill_nodes.get_mut(child).unwrap();
                child_node.remaining_dependencies.insert(fragment_id);
            }
        }

        let mut current_backfill_nodes = HashMap::new();
        let mut remaining_backfill_nodes = HashMap::new();
        for (fragment_id, node) in backfill_nodes {
            if node.remaining_dependencies.is_empty() {
                current_backfill_nodes.insert(fragment_id, node);
            } else {
                remaining_backfill_nodes.insert(fragment_id, node);
            }
        }

        Self {
            current_backfill_nodes,
            remaining_backfill_nodes,
            actor_to_fragment_id,
        }
    }
}

// state transitions
impl BackfillOrderState {
    pub fn finish_actor(&mut self, actor_id: ActorId) -> Vec<FragmentId> {
        // Find the fragment_id of the actor.
        if let Some(fragment_id) = self.actor_to_fragment_id.get(&actor_id)
            // Decrease the remaining_actor_count of the operator.
            // If the remaining_actor_count is 0, add the operator to the current_backfill_nodes.
            && let Some(node) = self.current_backfill_nodes.get_mut(fragment_id)
        {
            assert!(node.remaining_actors.remove(&actor_id), "missing actor");
            tracing::debug!(
                actor_id,
                remaining_actors = node.remaining_actors.len(),
                fragment_id,
                "finish_backfilling_actor"
            );
            if node.remaining_actors.is_empty() {
                return self.finish_fragment(*fragment_id);
            }
        }
        vec![]
    }

    pub fn finish_fragment(&mut self, fragment_id: FragmentId) -> Vec<FragmentId> {
        let mut newly_scheduled = vec![];
        // Decrease the remaining_dependency_count of the children.
        // If the remaining_dependency_count is 0, add the child to the current_backfill_nodes.
        if let Some(node) = self.current_backfill_nodes.remove(&fragment_id) {
            for child_id in &node.children {
                let child = self.remaining_backfill_nodes.get_mut(child_id).unwrap();
                assert!(
                    child.remaining_dependencies.remove(&fragment_id),
                    "missing dependency"
                );
                if child.remaining_dependencies.is_empty() {
                    tracing::debug!(fragment_id = ?child_id, "schedule next backfill node");
                    self.current_backfill_nodes
                        .insert(child.fragment_id, child.clone());
                    newly_scheduled.push(child.fragment_id)
                }
            }
        }
        newly_scheduled
    }
}

```

## High-Level Overview

This file (`backfill_order_control.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 161
- Total characters: 6308
- Identifiers found: 58

### Extracted Identifiers

The following 58 identifiers were extracted from this file:

- `ActorId`
- `BackfillNode`
- `BackfillOrderState`
- `FragmentId`
- `FragmentTypeFlag`
- `HashMap`
- `HashSet`
- `RisingWave`
- `Some`
- `StreamJobFragments`
- `StreamScan`
- `actor_fragment_mapping`
- `actor_id`
- `actor_to_fragment_id`
- `backfill_nodes`
- `backfill_orders`
- `child_id`
- `child_node`
- `clone`
- `cloned`
- `collect`
- `copied`
- `current_backfill_nodes`
- `default`
- `derive`
- `finish_actor`
- `finish_backfilling_actor`
- `finish_fragment`
- `flatten`
- `for`
- `fragment_actors`
- `fragment_id`
- `fragment_ids`
- `fragment_type_mask`
- `fragments`
- `get`
- `get_mut`
- `get_nodes_with_backfill_dependencies`
- `insert`
- `is_empty`
- `iter`
- `len`
- `map`
- `new`
- `newly_scheduled`
- `push`
- `remaining_actor_count`
- `remaining_actors`
- `remaining_backfill_nodes`
- `remaining_dependencies`

_(... and 8 more)_

## Code Structure

### Functions/Methods (4 found)

- `get_nodes_with_backfill_dependencies()`
- `new()`
- `finish_actor()`
- `finish_fragment()`

### Types/Classes (2 found)

- `BackfillNode`
- `BackfillOrderState`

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

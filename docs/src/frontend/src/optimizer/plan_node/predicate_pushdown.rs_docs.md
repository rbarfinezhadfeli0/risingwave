# Documentation: predicate_pushdown.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/predicate_pushdown.rs`
- **Type:** .rs
- **Size:** 3660 characters, 107 lines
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

use paste::paste;

use super::*;
use crate::optimizer::PlanVisitor;
use crate::optimizer::plan_visitor::ShareParentCounter;
use crate::{for_batch_plan_nodes, for_stream_plan_nodes};

/// The trait for predicate pushdown, only logical plan node will use it, though all plan node impl
/// it.
pub trait PredicatePushdown {
    /// Push predicate down for every logical plan node.
    ///
    /// There are three kinds of predicates:
    ///
    /// 1. those can't be pushed down. We just create a `LogicalFilter` for them above the current
    ///    `PlanNode`. i.e.,
    ///
    ///     ```ignore
    ///     LogicalFilter::create(self.clone().into(), predicate)
    ///     ```
    ///
    /// 2. those can be merged with current `PlanNode` (e.g., `LogicalJoin`). We just merge
    ///    the predicates with the `Condition` of it.
    ///
    /// 3. those can be pushed down. We pass them to current `PlanNode`'s input.
    fn predicate_pushdown(
        &self,
        predicate: Condition,
        ctx: &mut PredicatePushdownContext,
    ) -> PlanRef;
}

macro_rules! ban_predicate_pushdown {
    ($( { $convention:ident, $name:ident }),*) => {
        paste!{
            $(impl PredicatePushdown for [<$convention $name>] {
                fn predicate_pushdown(&self, _predicate: Condition, _ctx: &mut PredicatePushdownContext) -> PlanRef {
                    unreachable!("predicate pushdown is only allowed on logical plan")
                }
            })*
        }
    }
}
for_batch_plan_nodes! {ban_predicate_pushdown}
for_stream_plan_nodes! {ban_predicate_pushdown}

#[inline]
pub fn gen_filter_and_pushdown<T: PlanTreeNodeUnary + PlanNode>(
    node: &T,
    filter_predicate: Condition,
    pushed_predicate: Condition,
    ctx: &mut PredicatePushdownContext,
) -> PlanRef {
    let new_input = node.input().predicate_pushdown(pushed_predicate, ctx);
    let new_node = node.clone_with_input(new_input);
    LogicalFilter::create(new_node.into(), filter_predicate)
}

#[derive(Debug, Clone)]
pub struct PredicatePushdownContext {
    share_predicate_map: HashMap<PlanNodeId, Vec<Condition>>,
    share_parent_counter: ShareParentCounter,
}

impl PredicatePushdownContext {
    pub fn new(root: PlanRef) -> Self {
        let mut share_parent_counter = ShareParentCounter::default();
        share_parent_counter.visit(root);
        Self {
            share_predicate_map: Default::default(),
            share_parent_counter,
        }
    }

    pub fn get_parent_num(&self, share: &LogicalShare) -> usize {
        self.share_parent_counter.get_parent_num(share)
    }

    pub fn add_predicate(&mut self, plan_node_id: PlanNodeId, predicate: Condition) -> usize {
        self.share_predicate_map
            .entry(plan_node_id)
            .and_modify(|e| e.push(predicate.clone()))
            .or_insert_with(|| vec![predicate])
            .len()
    }

    pub fn take_predicate(&mut self, plan_node_id: PlanNodeId) -> Option<Vec<Condition>> {
        self.share_predicate_map.remove(&plan_node_id)
    }
}

```

## High-Level Overview

This file (`predicate_pushdown.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 107
- Total characters: 3660
- Identifiers found: 46

### Extracted Identifiers

The following 46 identifiers were extracted from this file:

- `HashMap`
- `LogicalFilter`
- `LogicalJoin`
- `LogicalShare`
- `PlanNode`
- `PlanNodeId`
- `PlanRef`
- `PlanTreeNodeUnary`
- `PlanVisitor`
- `PredicatePushdown`
- `PredicatePushdownContext`
- `RisingWave`
- `ShareParentCounter`
- `add_predicate`
- `and_modify`
- `ban_predicate_pushdown`
- `clone`
- `clone_with_input`
- `create`
- `default`
- `derive`
- `entry`
- `filter_predicate`
- `for`
- `for_batch_plan_nodes`
- `for_stream_plan_nodes`
- `gen_filter_and_pushdown`
- `get_parent_num`
- `input`
- `into`
- `len`
- `macro_rules`
- `new`
- `new_input`
- `new_node`
- `or_insert_with`
- `plan_node_id`
- `plan_visitor`
- `predicate_pushdown`
- `push`
- `pushed_predicate`
- `remove`
- `share_parent_counter`
- `share_predicate_map`
- `take_predicate`
- `visit`

## Code Structure

### Functions/Methods (7 found)

- `predicate_pushdown()`
- `predicate_pushdown()`
- `gen_filter_and_pushdown()`
- `new()`
- `get_parent_num()`
- `add_predicate()`
- `take_predicate()`

### Types/Classes (3 found)

- `for`
- `PredicatePushdown`
- `PredicatePushdownContext`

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

# Documentation: agg_group_by_simplify_rule.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/rule/agg_group_by_simplify_rule.rs`
- **Type:** .rs
- **Size:** 3628 characters, 92 lines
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

use risingwave_expr::aggregate::PbAggKind;

use super::super::plan_node::*;
use super::{BoxedRule, Rule};
use crate::expr::InputRef;
use crate::optimizer::plan_node::generic::{Agg, GenericPlanRef};
use crate::utils::{Condition, IndexSet};

/// Use functional dependencies to simplify aggregation's group by
/// Before:
/// group by = [a, b, c], where b -> [a, c]
/// After
/// group by b, `first_value`(a), `first_value`(c),
pub struct AggGroupBySimplifyRule {}
impl Rule for AggGroupBySimplifyRule {
    fn apply(&self, plan: PlanRef) -> Option<PlanRef> {
        let agg: &LogicalAgg = plan.as_logical_agg()?;
        let (agg_calls, group_key, grouping_sets, agg_input, _two_phase) = agg.clone().decompose();
        if !grouping_sets.is_empty() {
            return None;
        }
        let functional_dependency = agg_input.functional_dependency();
        let group_key = group_key.to_vec();
        if !functional_dependency.is_key(&group_key) {
            return None;
        }
        let minimized_group_key = functional_dependency.minimize_key(&group_key);
        if minimized_group_key.len() < group_key.len() {
            let new_group_key = IndexSet::from(minimized_group_key);
            let new_group_key_len = new_group_key.len();
            let mut new_agg_calls = vec![];
            for &i in &group_key {
                if !new_group_key.contains(i) {
                    let data_type = agg_input.schema().fields[i].data_type();
                    new_agg_calls.push(PlanAggCall {
                        agg_type: PbAggKind::InternalLastSeenValue.into(),
                        return_type: data_type.clone(),
                        inputs: vec![InputRef::new(i, data_type)],
                        distinct: false,
                        order_by: vec![],
                        filter: Condition::true_cond(),
                        direct_args: vec![],
                    });
                }
            }
            new_agg_calls.extend(agg_calls);

            // Use project to align schema type
            let mut out_fields = vec![];
            let mut remained_group_key_offset = 0;
            let mut removed_group_key_offset = new_group_key_len;
            for &i in &group_key {
                if new_group_key.contains(i) {
                    out_fields.push(remained_group_key_offset);
                    remained_group_key_offset += 1;
                } else {
                    out_fields.push(removed_group_key_offset);
                    removed_group_key_offset += 1;
                }
            }
            for i in group_key.len()..agg.base.schema().len() {
                out_fields.push(i);
            }
            let new_agg = Agg::new(new_agg_calls, new_group_key, agg.input());

            Some(LogicalProject::with_out_col_idx(new_agg.into(), out_fields.into_iter()).into())
        } else {
            None
        }
    }
}

impl AggGroupBySimplifyRule {
    pub fn create() -> BoxedRule {
        Box::new(AggGroupBySimplifyRule {})
    }
}

```

## High-Level Overview

This file (`agg_group_by_simplify_rule.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 92
- Total characters: 3628
- Identifiers found: 56

### Extracted Identifiers

The following 56 identifiers were extracted from this file:

- `AggGroupBySimplifyRule`
- `BoxedRule`
- `GenericPlanRef`
- `IndexSet`
- `InputRef`
- `InternalLastSeenValue`
- `LogicalAgg`
- `LogicalProject`
- `PbAggKind`
- `PlanAggCall`
- `PlanRef`
- `RisingWave`
- `Some`
- `agg_calls`
- `agg_input`
- `agg_type`
- `apply`
- `as_logical_agg`
- `clone`
- `contains`
- `create`
- `data_type`
- `decompose`
- `direct_args`
- `extend`
- `first_value`
- `from`
- `functional_dependency`
- `group_key`
- `grouping_sets`
- `input`
- `into`
- `into_iter`
- `is_empty`
- `is_key`
- `len`
- `let`
- `minimize_key`
- `minimized_group_key`
- `new`
- `new_agg`
- `new_agg_calls`
- `new_group_key`
- `new_group_key_len`
- `order_by`
- `out_fields`
- `plan_node`
- `push`
- `remained_group_key_offset`
- `removed_group_key_offset`

_(... and 6 more)_

## Code Structure

### Functions/Methods (2 found)

- `apply()`
- `create()`

### Types/Classes (1 found)

- `AggGroupBySimplifyRule`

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

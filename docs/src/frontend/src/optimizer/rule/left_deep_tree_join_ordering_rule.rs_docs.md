# Documentation: left_deep_tree_join_ordering_rule.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/rule/left_deep_tree_join_ordering_rule.rs`
- **Type:** .rs
- **Size:** 4273 characters, 138 lines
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

use super::super::plan_node::*;
use super::Rule;
use crate::optimizer::rule::BoxedRule;

/// Reorders a multi join into a left deep join via the heuristic ordering
pub struct LeftDeepTreeJoinOrderingRule {}

impl Rule for LeftDeepTreeJoinOrderingRule {
    fn apply(&self, plan: PlanRef) -> Option<PlanRef> {
        let join = plan.as_logical_multi_join()?;
        // check if join is inner and can be merged into multijoin
        let join_ordering = join.heuristic_ordering().ok()?; // maybe panic here instead?
        let left_deep_join = join.as_reordered_left_deep_join(&join_ordering);
        Some(left_deep_join)
    }
}

impl LeftDeepTreeJoinOrderingRule {
    pub fn create() -> BoxedRule {
        Box::new(LeftDeepTreeJoinOrderingRule {})
    }
}

#[cfg(test)]
mod tests {

    use risingwave_common::catalog::{Field, Schema};
    use risingwave_common::types::DataType;
    use risingwave_common::util::iter_util::ZipEqFast;
    use risingwave_pb::expr::expr_node::Type;
    use risingwave_pb::plan_common::JoinType;

    use super::*;
    use crate::expr::{ExprImpl, FunctionCall, InputRef};
    use crate::optimizer::optimizer_context::OptimizerContext;
    use crate::optimizer::plan_node::generic::GenericPlanRef;
    use crate::utils::Condition;

    #[tokio::test]
    async fn test_heuristic_join_ordering_from_multijoin() {
        // Converts a join graph
        // A-B C
        //
        // with initial ordering:
        //
        //      inner
        //     /   |
        //  cross  B
        //  / |
        // A  C
        //
        // to:
        //
        //     cross
        //     /   |
        //  inner  C
        //  / |
        // A  B

        let ty = DataType::Int32;
        let ctx = OptimizerContext::mock().await;
        let fields: Vec<Field> = (1..10)
            .map(|i| Field::with_name(ty.clone(), format!("v{}", i)))
            .collect();
        let relation_a = LogicalValues::new(
            vec![],
            Schema {
                fields: fields[0..3].to_vec(),
            },
            ctx.clone(),
        );
        let relation_c = LogicalValues::new(
            vec![],
            Schema {
                fields: fields[3..6].to_vec(),
            },
            ctx.clone(),
        );
        let relation_b = LogicalValues::new(
            vec![],
            Schema {
                fields: fields[6..9].to_vec(),
            },
            ctx,
        );

        let join_type = JoinType::Inner;
        let join_0 = LogicalJoin::new(
            relation_a.clone().into(),
            relation_c.clone().into(),
            join_type,
            Condition::true_cond(),
        );

        let on_1: ExprImpl = ExprImpl::FunctionCall(Box::new(
            FunctionCall::new(
                Type::Equal,
                vec![
                    ExprImpl::InputRef(Box::new(InputRef::new(2, ty.clone()))),
                    ExprImpl::InputRef(Box::new(InputRef::new(8, ty))),
                ],
            )
            .unwrap(),
        ));
        let join_1 = LogicalJoin::new(
            join_0.into(),
            relation_b.clone().into(),
            join_type,
            Condition::with_expr(on_1),
        );
        let multijoin_builder = LogicalMultiJoinBuilder::new(join_1.into());
        let multi_join = multijoin_builder.build();
        for (input, schema) in multi_join.inputs().iter().zip_eq_fast(vec![
            relation_a.schema(),
            relation_c.schema(),
            relation_b.schema(),
        ]) {
            assert_eq!(input.schema(), schema);
        }

        assert_eq!(multi_join.heuristic_ordering().unwrap(), vec![0, 2, 1]);
    }
}

```

## High-Level Overview

This file (`left_deep_tree_join_ordering_rule.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 138
- Total characters: 4273
- Identifiers found: 56

### Extracted Identifiers

The following 56 identifiers were extracted from this file:

- `BoxedRule`
- `DataType`
- `ExprImpl`
- `FunctionCall`
- `GenericPlanRef`
- `InputRef`
- `JoinType`
- `LeftDeepTreeJoinOrderingRule`
- `LogicalJoin`
- `LogicalMultiJoinBuilder`
- `LogicalValues`
- `OptimizerContext`
- `PlanRef`
- `RisingWave`
- `Some`
- `ZipEqFast`
- `apply`
- `as_logical_multi_join`
- `as_reordered_left_deep_join`
- `assert_eq`
- `build`
- `cfg`
- `clone`
- `collect`
- `create`
- `expr_node`
- `for`
- `heuristic_ordering`
- `inputs`
- `into`
- `iter`
- `iter_util`
- `join_ordering`
- `join_type`
- `left_deep_join`
- `map`
- `mock`
- `multi_join`
- `multijoin_builder`
- `new`
- `optimizer_context`
- `plan_common`
- `plan_node`
- `relation_a`
- `relation_b`
- `relation_c`
- `risingwave_common`
- `risingwave_pb`
- `schema`
- `test_heuristic_join_ordering_from_multijoin`

_(... and 6 more)_

## Code Structure

### Functions/Methods (3 found)

- `apply()`
- `create()`
- `test_heuristic_join_ordering_from_multijoin()`

### Types/Classes (1 found)

- `LeftDeepTreeJoinOrderingRule`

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

# Documentation: jsonb_stream_key_checker.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_visitor/jsonb_stream_key_checker.rs`
- **Type:** .rs
- **Size:** 4644 characters, 137 lines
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

use risingwave_common::catalog::{Field, FieldDisplay};
use risingwave_common::types::DataType;

use super::{DefaultBehavior, Merge};
use crate::optimizer::plan_node::generic::GenericPlanRef;
use crate::optimizer::plan_node::*;
use crate::optimizer::plan_visitor::PlanVisitor;

#[derive(Debug, Clone, Default)]
pub struct StreamKeyChecker;

impl StreamKeyChecker {
    fn visit_inputs(&mut self, plan: &impl PlanNode) -> Option<String> {
        let results = plan.inputs().into_iter().map(|input| self.visit(input));
        Self::default_behavior().apply(results)
    }

    fn err_msg(target: &str, field: &Field) -> String {
        format!(
            "JSONB column \"{}\" should not be in the {}.",
            target,
            FieldDisplay(field)
        )
    }
}

impl PlanVisitor for StreamKeyChecker {
    type Result = Option<String>;

    type DefaultBehavior = impl DefaultBehavior<Self::Result>;

    fn default_behavior() -> Self::DefaultBehavior {
        Merge(|a: Option<String>, b| a.or(b))
    }

    fn visit_logical_dedup(&mut self, plan: &LogicalDedup) -> Self::Result {
        let input = plan.input();
        let schema = input.schema();
        let data_types = schema.data_types();
        for idx in plan.dedup_cols() {
            if data_types[*idx] == DataType::Jsonb {
                return Some(StreamKeyChecker::err_msg("distinct key", &schema[*idx]));
            }
        }
        self.visit_inputs(plan)
    }

    fn visit_logical_top_n(&mut self, plan: &LogicalTopN) -> Self::Result {
        let input = plan.input();
        let schema = input.schema();
        let data_types = schema.data_types();
        for idx in plan.group_key() {
            if data_types[*idx] == DataType::Jsonb {
                return Some(StreamKeyChecker::err_msg("TopN group key", &schema[*idx]));
            }
        }
        for idx in plan
            .topn_order()
            .column_orders
            .iter()
            .map(|c| c.column_index)
        {
            if data_types[idx] == DataType::Jsonb {
                return Some(StreamKeyChecker::err_msg("TopN order key", &schema[idx]));
            }
        }
        self.visit_inputs(plan)
    }

    fn visit_logical_union(&mut self, plan: &LogicalUnion) -> Self::Result {
        if !plan.all() {
            for field in &plan.inputs()[0].schema().fields {
                if field.data_type() == DataType::Jsonb {
                    return Some(StreamKeyChecker::err_msg("field", field));
                }
            }
        }
        self.visit_inputs(plan)
    }

    fn visit_logical_agg(&mut self, plan: &LogicalAgg) -> Self::Result {
        let input = plan.input();
        let schema = input.schema();
        let data_types = schema.data_types();
        for idx in plan.group_key().indices() {
            if data_types[idx] == DataType::Jsonb {
                return Some(StreamKeyChecker::err_msg(
                    "aggregation group key",
                    &schema[idx],
                ));
            }
        }
        self.visit_inputs(plan)
    }

    fn visit_logical_over_window(&mut self, plan: &LogicalOverWindow) -> Self::Result {
        let input = plan.input();
        let schema = input.schema();
        let data_types = schema.data_types();

        for func in plan.window_functions() {
            for idx in func.partition_by.iter().map(|e| e.index()) {
                if data_types[idx] == DataType::Jsonb {
                    return Some(StreamKeyChecker::err_msg(
                        "over window partition key",
                        &schema[idx],
                    ));
                }
            }

            for idx in func.order_by.iter().map(|c| c.column_index) {
                if data_types[idx] == DataType::Jsonb {
                    return Some(StreamKeyChecker::err_msg(
                        "over window order by key",
                        &schema[idx],
                    ));
                }
            }
        }
        self.visit_inputs(plan)
    }
}

```

## High-Level Overview

This file (`jsonb_stream_key_checker.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 137
- Total characters: 4644
- Identifiers found: 48

### Extracted Identifiers

The following 48 identifiers were extracted from this file:

- `DataType`
- `DefaultBehavior`
- `FieldDisplay`
- `GenericPlanRef`
- `LogicalAgg`
- `LogicalDedup`
- `LogicalOverWindow`
- `LogicalUnion`
- `Merge`
- `PlanNode`
- `PlanVisitor`
- `Result`
- `RisingWave`
- `Some`
- `StreamKeyChecker`
- `all`
- `apply`
- `column_index`
- `column_orders`
- `data_type`
- `data_types`
- `dedup_cols`
- `default_behavior`
- `derive`
- `err_msg`
- `group_key`
- `index`
- `indices`
- `input`
- `inputs`
- `into_iter`
- `iter`
- `map`
- `order_by`
- `partition_by`
- `plan_node`
- `plan_visitor`
- `risingwave_common`
- `schema`
- `topn_order`
- `visit`
- `visit_inputs`
- `visit_logical_agg`
- `visit_logical_dedup`
- `visit_logical_over_window`
- `visit_logical_top_n`
- `visit_logical_union`
- `window_functions`

## Code Structure

### Functions/Methods (8 found)

- `visit_inputs()`
- `err_msg()`
- `default_behavior()`
- `visit_logical_dedup()`
- `visit_logical_top_n()`
- `visit_logical_union()`
- `visit_logical_agg()`
- `visit_logical_over_window()`

### Types/Classes (1 found)

- `StreamKeyChecker`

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

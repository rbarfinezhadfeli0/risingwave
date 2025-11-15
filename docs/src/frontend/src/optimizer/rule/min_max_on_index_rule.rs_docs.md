# Documentation: min_max_on_index_rule.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/rule/min_max_on_index_rule.rs`
- **Type:** .rs
- **Size:** 7537 characters, 210 lines
- **Language:** RS

## Original Source

```rs
//  Copyright 2025 RisingWave Labs
//
//  Licensed under the Apache License, Version 2.0 (the "License");
//  you may not use this file except in compliance with the License.
//  You may obtain a copy of the License at
//
//  http://www.apache.org/licenses/LICENSE-2.0
//
//  Unless required by applicable law or agreed to in writing, software
//  distributed under the License is distributed on an "AS IS" BASIS,
//  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
//  See the License for the specific language governing permissions and
//  limitations under the License.
//
// Copyright (c) 2011-present, Facebook, Inc.  All rights reserved.
// This source code is licensed under both the GPLv2 (found in the
// COPYING file in the root directory) and Apache 2.0 License
// (found in the LICENSE.Apache file in the root directory).

use std::collections::BTreeMap;
use std::vec;

use itertools::Itertools;
use risingwave_common::types::DataType;
use risingwave_common::util::sort_util::{ColumnOrder, OrderType};
use risingwave_expr::aggregate::{AggType, PbAggKind};

use super::{BoxedRule, Rule};
use crate::expr::{ExprImpl, ExprType, FunctionCall, InputRef};
use crate::optimizer::PlanRef;
use crate::optimizer::plan_node::generic::{Agg, GenericPlanRef};
use crate::optimizer::plan_node::{
    LogicalAgg, LogicalFilter, LogicalScan, LogicalTopN, PlanAggCall, PlanTreeNodeUnary,
};
use crate::optimizer::property::Order;
use crate::utils::{Condition, IndexSet};

pub struct MinMaxOnIndexRule {}

impl Rule for MinMaxOnIndexRule {
    fn apply(&self, plan: PlanRef) -> Option<PlanRef> {
        let logical_agg: &LogicalAgg = plan.as_logical_agg()?;
        if !logical_agg.group_key().is_empty() {
            return None;
        }
        let calls = logical_agg.agg_calls();
        if calls.is_empty() {
            return None;
        }
        let first_call = calls.iter().exactly_one().ok()?;

        if matches!(
            first_call.agg_type,
            AggType::Builtin(PbAggKind::Min | PbAggKind::Max)
        ) && !first_call.distinct
            && first_call.filter.always_true()
            && first_call.order_by.is_empty()
        {
            let logical_scan: LogicalScan = logical_agg.input().as_logical_scan()?.to_owned();
            let kind = &calls.first()?.agg_type;
            if !logical_scan.predicate().always_true() {
                return None;
            }
            let order = Order {
                column_orders: vec![ColumnOrder::new(
                    calls.first()?.inputs.first()?.index(),
                    if matches!(kind, AggType::Builtin(PbAggKind::Min)) {
                        OrderType::ascending()
                    } else {
                        OrderType::descending()
                    },
                )],
            };
            if let Some(p) = self.try_on_index(logical_agg, logical_scan.clone(), &order) {
                Some(p)
            } else {
                self.try_on_pk(logical_agg, logical_scan, &order)
            }
        } else {
            None
        }
    }
}

impl MinMaxOnIndexRule {
    pub fn create() -> BoxedRule {
        Box::new(MinMaxOnIndexRule {})
    }

    fn try_on_index(
        &self,
        logical_agg: &LogicalAgg,
        logical_scan: LogicalScan,
        required_order: &Order,
    ) -> Option<PlanRef> {
        let order_satisfied_index = logical_scan.indexes_satisfy_order(required_order);
        for index in order_satisfied_index {
            if let Some(index_scan) = logical_scan.to_index_scan_if_index_covered(index) {
                let non_null_filter = LogicalFilter::create_with_expr(
                    index_scan.into(),
                    FunctionCall::new_unchecked(
                        ExprType::IsNotNull,
                        vec![ExprImpl::InputRef(Box::new(InputRef::new(
                            0,
                            logical_agg.schema().fields[0].data_type.clone(),
                        )))],
                        DataType::Boolean,
                    )
                    .into(),
                );

                let topn =
                    LogicalTopN::new(non_null_filter, 1, 0, false, required_order.clone(), vec![]);

                let formatting_agg = Agg::new(
                    vec![PlanAggCall {
                        agg_type: logical_agg.agg_calls().first()?.agg_type.clone(),
                        return_type: logical_agg.schema().fields[0].data_type.clone(),
                        inputs: vec![InputRef::new(
                            0,
                            logical_agg.schema().fields[0].data_type.clone(),
                        )],
                        order_by: vec![],
                        distinct: false,
                        filter: Condition {
                            conjunctions: vec![],
                        },
                        direct_args: vec![],
                    }],
                    IndexSet::empty(),
                    topn.into(),
                );

                return Some(formatting_agg.into());
            }
        }

        None
    }

    fn try_on_pk(
        &self,
        logical_agg: &LogicalAgg,
        logical_scan: LogicalScan,
        order: &Order,
    ) -> Option<PlanRef> {
        let output_col_map = logical_scan
            .output_col_idx()
            .iter()
            .cloned()
            .enumerate()
            .map(|(id, col)| (col, id))
            .collect::<BTreeMap<_, _>>();
        let unmatched_idx = output_col_map.len();
        let primary_key = logical_scan.primary_key();
        let primary_key_order = Order {
            column_orders: primary_key
                .iter()
                .map(|o| {
                    ColumnOrder::new(
                        *output_col_map
                            .get(&o.column_index)
                            .unwrap_or(&unmatched_idx),
                        o.order_type,
                    )
                })
                .collect::<Vec<_>>(),
        };
        if primary_key_order.satisfies(order) {
            let non_null_filter = LogicalFilter::create_with_expr(
                logical_scan.into(),
                FunctionCall::new_unchecked(
                    ExprType::IsNotNull,
                    vec![ExprImpl::InputRef(Box::new(InputRef::new(
                        0,
                        logical_agg.schema().fields[0].data_type.clone(),
                    )))],
                    DataType::Boolean,
                )
                .into(),
            );

            let topn = LogicalTopN::new(non_null_filter, 1, 0, false, order.clone(), vec![]);

            let formatting_agg = Agg::new(
                vec![PlanAggCall {
                    agg_type: logical_agg.agg_calls().first()?.agg_type.clone(),
                    return_type: logical_agg.schema().fields[0].data_type.clone(),
                    inputs: vec![InputRef::new(
                        0,
                        logical_agg.schema().fields[0].data_type.clone(),
                    )],
                    order_by: vec![],
                    distinct: false,
                    filter: Condition {
                        conjunctions: vec![],
                    },
                    direct_args: vec![],
                }],
                IndexSet::empty(),
                topn.into(),
            );

            Some(formatting_agg.into())
        } else {
            None
        }
    }
}

```

## High-Level Overview

This file (`min_max_on_index_rule.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 210
- Total characters: 7537
- Identifiers found: 85

### Extracted Identifiers

The following 85 identifiers were extracted from this file:

- `AggType`
- `BoxedRule`
- `Builtin`
- `ColumnOrder`
- `Copyright`
- `DataType`
- `ExprImpl`
- `ExprType`
- `FunctionCall`
- `GPLv2`
- `GenericPlanRef`
- `IndexSet`
- `InputRef`
- `IsNotNull`
- `LogicalAgg`
- `LogicalFilter`
- `LogicalScan`
- `MinMaxOnIndexRule`
- `OrderType`
- `PbAggKind`
- `PlanAggCall`
- `PlanRef`
- `PlanTreeNodeUnary`
- `RisingWave`
- `Some`
- `agg_calls`
- `agg_type`
- `always_true`
- `apply`
- `as_logical_agg`
- `as_logical_scan`
- `ascending`
- `clone`
- `cloned`
- `column_index`
- `column_orders`
- `create`
- `create_with_expr`
- `data_type`
- `descending`
- `direct_args`
- `empty`
- `enumerate`
- `exactly_one`
- `first`
- `first_call`
- `formatting_agg`
- `get`
- `group_key`
- `index`

_(... and 35 more)_

## Code Structure

### Functions/Methods (4 found)

- `apply()`
- `create()`
- `try_on_index()`
- `try_on_pk()`

### Types/Classes (1 found)

- `MinMaxOnIndexRule`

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

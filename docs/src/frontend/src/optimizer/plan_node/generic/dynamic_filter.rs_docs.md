# Documentation: dynamic_filter.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/generic/dynamic_filter.rs`
- **Type:** .rs
- **Size:** 5483 characters, 177 lines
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

use pretty_xmlish::Pretty;
use risingwave_common::catalog::Schema;
use risingwave_common::util::sort_util::OrderType;
pub use risingwave_pb::expr::expr_node::Type as ExprType;

use super::{GenericPlanNode, GenericPlanRef};
use crate::expr::{ExprImpl, FunctionCall, InputRef};
use crate::optimizer::plan_node::stream;
use crate::optimizer::plan_node::utils::TableCatalogBuilder;
use crate::optimizer::property::FunctionalDependencySet;
use crate::utils::{Condition, ConditionDisplay};
use crate::{OptimizerContextRef, TableCatalog};

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct DynamicFilter<PlanRef> {
    /// The predicate (formed with exactly one of < , <=, >, >=)
    comparator: ExprType,
    left_index: usize,
    left: PlanRef,
    /// The right input can only have one column.
    right: PlanRef,
}
impl<PlanRef> DynamicFilter<PlanRef> {
    pub fn comparator(&self) -> ExprType {
        self.comparator
    }

    pub fn left_index(&self) -> usize {
        self.left_index
    }

    pub fn left(&self) -> &PlanRef {
        &self.left
    }

    pub fn right(&self) -> &PlanRef {
        &self.right
    }
}

impl<PlanRef: GenericPlanRef> GenericPlanNode for DynamicFilter<PlanRef> {
    fn schema(&self) -> Schema {
        self.left.schema().clone()
    }

    fn stream_key(&self) -> Option<Vec<usize>> {
        Some(self.left.stream_key()?.to_vec())
    }

    fn ctx(&self) -> OptimizerContextRef {
        self.left.ctx()
    }

    fn functional_dependency(&self) -> FunctionalDependencySet {
        self.left.functional_dependency().clone()
    }
}

impl<PlanRef: GenericPlanRef> DynamicFilter<PlanRef> {
    pub fn new(comparator: ExprType, left_index: usize, left: PlanRef, right: PlanRef) -> Self {
        assert_eq!(right.schema().len(), 1);
        Self {
            comparator,
            left_index,
            left,
            right,
        }
    }

    pub fn clone_with_left_right(&self, left: PlanRef, right: PlanRef) -> Self {
        Self::new(self.comparator, self.left_index, left, right)
    }

    /// normalize to the join predicate
    pub fn predicate(&self) -> Condition {
        Condition {
            conjunctions: vec![ExprImpl::from(
                FunctionCall::new(
                    self.comparator,
                    vec![
                        ExprImpl::from(InputRef::new(
                            self.left_index,
                            self.left.schema().fields()[self.left_index].data_type(),
                        )),
                        ExprImpl::from(InputRef::new(
                            self.left.schema().len(),
                            self.right.schema().fields()[0].data_type(),
                        )),
                    ],
                )
                .unwrap(),
            )],
        }
    }

    fn condition_display(&self) -> (Condition, Schema) {
        let mut concat_schema = self.left.schema().fields.clone();
        concat_schema.extend(self.right.schema().fields.clone());
        let concat_schema = Schema::new(concat_schema);

        let predicate = self.predicate();
        (predicate, concat_schema)
    }

    pub fn pretty_field<'a>(&self) -> Pretty<'a> {
        let (condition, input_schema) = &self.condition_display();
        Pretty::debug(&ConditionDisplay {
            condition,
            input_schema,
        })
    }
}

pub fn infer_left_internal_table_catalog(
    me: impl stream::StreamPlanRef,
    left_key_index: usize,
) -> TableCatalog {
    let schema = me.schema();

    let dist_keys = me.distribution().dist_column_indices().to_vec();

    // The pk of dynamic filter internal table should be left_key + input_pk.
    let mut pk_indices = vec![left_key_index];
    let read_prefix_len_hint = pk_indices.len();

    for i in me.stream_key().unwrap() {
        if *i != left_key_index {
            pk_indices.push(*i);
        }
    }

    let mut internal_table_catalog_builder = TableCatalogBuilder::default();

    schema.fields().iter().for_each(|field| {
        internal_table_catalog_builder.add_column(field);
    });

    pk_indices.iter().for_each(|idx| {
        internal_table_catalog_builder.add_order_column(*idx, OrderType::ascending())
    });

    internal_table_catalog_builder.build(dist_keys, read_prefix_len_hint)
}

pub fn infer_right_internal_table_catalog(input: impl stream::StreamPlanRef) -> TableCatalog {
    let schema = input.schema();

    // We require that the right table has distribution `Single`
    assert_eq!(
        input.distribution().dist_column_indices().to_vec(),
        Vec::<usize>::new()
    );

    let mut internal_table_catalog_builder = TableCatalogBuilder::default();

    schema.fields().iter().for_each(|field| {
        internal_table_catalog_builder.add_column(field);
    });

    // No distribution keys
    internal_table_catalog_builder.build(vec![], 0)
}

```

## High-Level Overview

This file (`dynamic_filter.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 177
- Total characters: 5483
- Identifiers found: 70

### Extracted Identifiers

The following 70 identifiers were extracted from this file:

- `ConditionDisplay`
- `DynamicFilter`
- `ExprImpl`
- `ExprType`
- `FunctionCall`
- `FunctionalDependencySet`
- `GenericPlanNode`
- `GenericPlanRef`
- `InputRef`
- `OptimizerContextRef`
- `OrderType`
- `PartialEq`
- `PlanRef`
- `RisingWave`
- `Some`
- `StreamPlanRef`
- `TableCatalog`
- `TableCatalogBuilder`
- `add_column`
- `add_order_column`
- `ascending`
- `assert_eq`
- `build`
- `clone`
- `clone_with_left_right`
- `comparator`
- `concat_schema`
- `condition_display`
- `ctx`
- `data_type`
- `debug`
- `default`
- `derive`
- `dist_column_indices`
- `dist_keys`
- `distribution`
- `expr_node`
- `extend`
- `fields`
- `for_each`
- `from`
- `functional_dependency`
- `infer_left_internal_table_catalog`
- `infer_right_internal_table_catalog`
- `input_pk`
- `input_schema`
- `internal_table_catalog_builder`
- `iter`
- `left`
- `left_index`

_(... and 20 more)_

## Code Structure

### Functions/Methods (15 found)

- `comparator()`
- `left_index()`
- `left()`
- `right()`
- `schema()`
- `stream_key()`
- `ctx()`
- `functional_dependency()`
- `new()`
- `clone_with_left_right()`
- `predicate()`
- `condition_display()`
- `pretty_field()`
- `infer_left_internal_table_catalog()`
- `infer_right_internal_table_catalog()`

### Types/Classes (1 found)

- `DynamicFilter`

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

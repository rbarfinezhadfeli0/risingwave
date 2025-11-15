# Documentation: mod.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/generic/mod.rs`
- **Type:** .rs
- **Size:** 3436 characters, 137 lines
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

//! This module contains the generic plan nodes that are shared by all the plan nodes.
//! They are meant to reuse the common fields between logical, batch and stream nodes.

use std::borrow::Cow;
use std::hash::Hash;

use pretty_xmlish::XmlNode;
use risingwave_common::catalog::Schema;

use super::{EqJoinPredicate, PlanNodeId, stream};
use crate::optimizer::optimizer_context::OptimizerContextRef;
use crate::optimizer::property::{Distribution, FunctionalDependencySet};

pub mod dynamic_filter;
pub use dynamic_filter::*;
mod hop_window;
pub use hop_window::*;
mod agg;
pub use agg::*;
mod project_set;
pub use project_set::*;
mod join;
pub use join::*;
mod project;
pub use project::*;
mod filter;
pub use filter::*;
mod expand;
pub use expand::*;
mod source;
pub use source::*;
mod table_scan;
pub use table_scan::*;
mod sys_scan;
pub use sys_scan::*;
mod log_scan;
pub use log_scan::*;

mod cdc_scan;
pub use cdc_scan::*;

mod union;
pub use union::*;
mod top_n;
pub use top_n::*;
mod share;
pub use share::*;
mod dedup;
pub use dedup::*;
mod intersect;
pub use intersect::*;
mod over_window;
pub use over_window::*;
mod except;
pub use except::*;
mod update;
pub use update::*;
mod delete;
pub use delete::*;
mod insert;
pub use insert::*;
mod limit;
pub use limit::*;
mod max_one_row;
pub use max_one_row::*;
mod cte_ref;
pub use cte_ref::*;
mod recursive_union;
pub use recursive_union::*;
mod changelog;
pub use changelog::*;
mod now;
pub use now::*;

mod file_scan;
pub use file_scan::*;

mod postgres_query;
pub use postgres_query::*;

mod mysql_query;
pub use mysql_query::*;

pub trait DistillUnit {
    fn distill_with_name<'a>(&self, name: impl Into<Cow<'a, str>>) -> XmlNode<'a>;
}

macro_rules! impl_distill_unit_from_fields {
    ($name:ident, $bound:path) => {
        use std::borrow::Cow;

        use pretty_xmlish::XmlNode;
        use $crate::optimizer::plan_node::generic::DistillUnit;
        impl<PlanRef: $bound> DistillUnit for $name<PlanRef> {
            fn distill_with_name<'a>(&self, name: impl Into<Cow<'a, str>>) -> XmlNode<'a> {
                XmlNode::simple_record(name, self.fields_pretty(), vec![])
            }
        }
    };
}
pub(super) use impl_distill_unit_from_fields;

#[auto_impl::auto_impl(&)]
pub trait GenericPlanRef: Eq + Hash {
    fn id(&self) -> PlanNodeId;
    fn schema(&self) -> &Schema;
    fn stream_key(&self) -> Option<&[usize]>;
    fn functional_dependency(&self) -> &FunctionalDependencySet;
    fn ctx(&self) -> OptimizerContextRef;
}

#[auto_impl::auto_impl(&)]
pub trait PhysicalPlanRef: GenericPlanRef {
    fn distribution(&self) -> &Distribution;
}

pub trait GenericPlanNode {
    fn functional_dependency(&self) -> FunctionalDependencySet;
    fn schema(&self) -> Schema;
    fn stream_key(&self) -> Option<Vec<usize>>;
    fn ctx(&self) -> OptimizerContextRef;
}

```

## High-Level Overview

This file (`mod.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 137
- Total characters: 3436
- Identifiers found: 42

### Extracted Identifiers

The following 42 identifiers were extracted from this file:

- `DistillUnit`
- `EqJoinPredicate`
- `FunctionalDependencySet`
- `GenericPlanNode`
- `GenericPlanRef`
- `OptimizerContextRef`
- `PhysicalPlanRef`
- `PlanNodeId`
- `PlanRef`
- `RisingWave`
- `XmlNode`
- `auto_impl`
- `cdc_scan`
- `cte_ref`
- `ctx`
- `distill_with_name`
- `distribution`
- `dynamic_filter`
- `fields_pretty`
- `file_scan`
- `functional_dependency`
- `hop_window`
- `impl_distill_unit_from_fields`
- `log_scan`
- `macro_rules`
- `max_one_row`
- `mysql_query`
- `optimizer_context`
- `over_window`
- `plan_node`
- `postgres_query`
- `pretty_xmlish`
- `project_set`
- `pub`
- `recursive_union`
- `risingwave_common`
- `schema`
- `simple_record`
- `stream_key`
- `sys_scan`
- `table_scan`
- `top_n`

## Code Structure

### Functions/Methods (12 found)

- `distill_with_name()`
- `distill_with_name()`
- `id()`
- `schema()`
- `stream_key()`
- `functional_dependency()`
- `ctx()`
- `distribution()`
- `functional_dependency()`
- `schema()`
- `stream_key()`
- `ctx()`

### Types/Classes (4 found)

- `DistillUnit`
- `GenericPlanRef`
- `PhysicalPlanRef`
- `GenericPlanNode`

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

# Documentation: now.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/generic/now.rs`
- **Type:** .rs
- **Size:** 3102 characters, 105 lines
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

use educe::Educe;
use enum_as_inner::EnumAsInner;
use pretty_xmlish::{Pretty, Str, XmlNode};
use risingwave_common::catalog::{Field, Schema};
use risingwave_common::types::{DataType, Interval, Timestamptz};

use super::{DistillUnit, GenericPlanNode};
use crate::OptimizerContextRef;
use crate::optimizer::plan_node::utils::childless_record;
use crate::optimizer::property::FunctionalDependencySet;

#[derive(Debug, Clone, Educe)]
#[educe(PartialEq, Eq, Hash)]
pub struct Now {
    #[educe(PartialEq(ignore))]
    #[educe(Hash(ignore))]
    pub ctx: OptimizerContextRef,

    pub mode: Mode,
}

#[derive(Debug, Clone, PartialEq, Eq, Hash, EnumAsInner)]
pub enum Mode {
    /// Emit current timestamp on startup, update it on barrier.
    UpdateCurrent,
    /// Generate a series of timestamps starting from `start_timestamp` with `interval`.
    /// Keep generating new timestamps on barrier.
    GenerateSeries {
        start_timestamp: Timestamptz,
        interval: Interval,
    },
}

impl GenericPlanNode for Now {
    fn functional_dependency(&self) -> crate::optimizer::property::FunctionalDependencySet {
        FunctionalDependencySet::new(1) // only one column and no dependency
    }

    fn schema(&self) -> risingwave_common::catalog::Schema {
        Schema::new(vec![Field {
            data_type: DataType::Timestamptz,
            name: String::from(if self.mode.is_update_current() {
                "now"
            } else {
                "ts"
            }),
        }])
    }

    fn stream_key(&self) -> Option<Vec<usize>> {
        match self.mode {
            Mode::UpdateCurrent => Some(vec![]),
            Mode::GenerateSeries { .. } => Some(vec![0]),
        }
    }

    fn ctx(&self) -> OptimizerContextRef {
        self.ctx.clone()
    }
}

impl Now {
    pub fn update_current(ctx: OptimizerContextRef) -> Self {
        Self::new_inner(ctx, Mode::UpdateCurrent)
    }

    pub fn generate_series(
        ctx: OptimizerContextRef,
        start_timestamp: Timestamptz,
        interval: Interval,
    ) -> Self {
        Self::new_inner(
            ctx,
            Mode::GenerateSeries {
                start_timestamp,
                interval,
            },
        )
    }

    fn new_inner(ctx: OptimizerContextRef, mode: Mode) -> Self {
        Self { ctx, mode }
    }
}

impl DistillUnit for Now {
    fn distill_with_name<'a>(&self, name: impl Into<Str<'a>>) -> XmlNode<'a> {
        childless_record(name, vec![("mode", Pretty::debug(&self.mode))])
    }
}

```

## High-Level Overview

This file (`now.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 105
- Total characters: 3102
- Identifiers found: 37

### Extracted Identifiers

The following 37 identifiers were extracted from this file:

- `DataType`
- `DistillUnit`
- `EnumAsInner`
- `FunctionalDependencySet`
- `GenerateSeries`
- `GenericPlanNode`
- `Hash`
- `Mode`
- `Now`
- `OptimizerContextRef`
- `PartialEq`
- `RisingWave`
- `Some`
- `UpdateCurrent`
- `XmlNode`
- `childless_record`
- `clone`
- `ctx`
- `data_type`
- `debug`
- `derive`
- `distill_with_name`
- `educe`
- `enum_as_inner`
- `from`
- `functional_dependency`
- `generate_series`
- `is_update_current`
- `new`
- `new_inner`
- `plan_node`
- `pretty_xmlish`
- `risingwave_common`
- `schema`
- `start_timestamp`
- `stream_key`
- `update_current`

## Code Structure

### Functions/Methods (8 found)

- `functional_dependency()`
- `schema()`
- `stream_key()`
- `ctx()`
- `update_current()`
- `generate_series()`
- `new_inner()`
- `distill_with_name()`

### Types/Classes (2 found)

- `Now`
- `Mode`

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

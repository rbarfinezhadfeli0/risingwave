# Documentation: apply_visitor.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_visitor/apply_visitor.rs`
- **Type:** .rs
- **Size:** 2948 characters, 92 lines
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

use super::{DefaultBehavior, Merge};
use crate::PlanRef;
use crate::error::{ErrorCode, RwError};
use crate::optimizer::plan_node::{LogicalApply, PlanTreeNodeBinary};
use crate::optimizer::plan_visitor::PlanVisitor;

pub struct HasMaxOneRowApply();

impl PlanVisitor for HasMaxOneRowApply {
    type Result = bool;

    type DefaultBehavior = impl DefaultBehavior<Self::Result>;

    fn default_behavior() -> Self::DefaultBehavior {
        Merge(|a, b| a | b)
    }

    fn visit_logical_apply(&mut self, plan: &LogicalApply) -> bool {
        plan.max_one_row() | self.visit(plan.left()) | self.visit(plan.right())
    }
}

#[derive(Debug, PartialEq, Eq, PartialOrd, Ord, Clone, Copy, Default)]
enum CheckResult {
    #[default]
    Ok,
    CannotBeUnnested,
    MoreThanOneRow,
}

impl From<CheckResult> for Result<(), RwError> {
    fn from(val: CheckResult) -> Self {
        let msg = match val {
            CheckResult::Ok => return Ok(()),
            CheckResult::CannotBeUnnested => "Subquery can not be unnested.",
            CheckResult::MoreThanOneRow => "Scalar subquery might produce more than one row.",
        };

        Err(ErrorCode::InternalError(msg.to_owned()).into())
    }
}

#[derive(Default)]
pub struct CheckApplyElimination {
    result: CheckResult,
}

impl PlanVisitor for CheckApplyElimination {
    type Result = ();

    type DefaultBehavior = impl DefaultBehavior<Self::Result>;

    fn default_behavior() -> Self::DefaultBehavior {
        Merge(std::cmp::max)
    }

    fn visit_logical_apply(&mut self, plan: &LogicalApply) {
        // If there's a runtime max-one-row check on the right side, it's likely to be the
        // reason for the failed unnesting. Report users with a more precise error message.
        if plan.right().as_logical_max_one_row().is_some() {
            self.result = CheckResult::MoreThanOneRow;
        } else {
            self.result = CheckResult::CannotBeUnnested;
        }
    }
}

#[easy_ext::ext(PlanCheckApplyEliminationExt)]
impl PlanRef {
    /// Checks if all `LogicalApply` nodes in the plan have been eliminated, that is,
    /// subqueries are successfully unnested.
    pub fn check_apply_elimination(&self) -> Result<(), RwError> {
        let mut visitor = CheckApplyElimination::default();
        visitor.visit(self.clone());
        visitor.result.into()
    }
}

```

## High-Level Overview

This file (`apply_visitor.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 92
- Total characters: 2948
- Identifiers found: 39

### Extracted Identifiers

The following 39 identifiers were extracted from this file:

- `CannotBeUnnested`
- `CheckApplyElimination`
- `CheckResult`
- `DefaultBehavior`
- `Err`
- `ErrorCode`
- `HasMaxOneRowApply`
- `InternalError`
- `LogicalApply`
- `Merge`
- `MoreThanOneRow`
- `PartialEq`
- `PartialOrd`
- `PlanCheckApplyEliminationExt`
- `PlanRef`
- `PlanTreeNodeBinary`
- `PlanVisitor`
- `Result`
- `RisingWave`
- `RwError`
- `as_logical_max_one_row`
- `check_apply_elimination`
- `clone`
- `default`
- `default_behavior`
- `derive`
- `easy_ext`
- `ext`
- `from`
- `into`
- `is_some`
- `left`
- `max_one_row`
- `plan_node`
- `plan_visitor`
- `right`
- `to_owned`
- `visit`
- `visit_logical_apply`

## Code Structure

### Functions/Methods (6 found)

- `default_behavior()`
- `visit_logical_apply()`
- `from()`
- `default_behavior()`
- `visit_logical_apply()`
- `check_apply_elimination()`

### Types/Classes (3 found)

- `HasMaxOneRowApply`
- `CheckResult`
- `CheckApplyElimination`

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

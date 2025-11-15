# Documentation: share.rs

## File Metadata
- **Path:** `src/frontend/src/binder/relation/share.rs`
- **Type:** .rs
- **Size:** 4037 characters, 111 lines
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

use either::Either;
use itertools::Itertools;
use risingwave_common::catalog::Field;

use crate::binder::bind_context::RecursiveUnion;
use crate::binder::statement::RewriteExprsRecursive;
use crate::binder::{BoundQuery, Relation, ShareId};
use crate::error::{ErrorCode, Result};
use crate::optimizer::plan_node::generic::{_CHANGELOG_ROW_ID, CHANGELOG_OP};

/// Share a relation during binding and planning.
/// It could be used to share a (recursive) CTE, a source, a view and so on.

#[derive(Debug, Clone)]
pub enum BoundShareInput {
    Query(Either<BoundQuery, RecursiveUnion>),
    ChangeLog(Relation),
}
impl BoundShareInput {
    pub fn fields(&self) -> Result<Vec<(bool, Field)>> {
        match self {
            BoundShareInput::Query(q) => match q {
                Either::Left(q) => Ok(q
                    .schema()
                    .fields()
                    .iter()
                    .cloned()
                    .map(|f| (false, f))
                    .collect_vec()),
                Either::Right(r) => Ok(r
                    .schema
                    .fields()
                    .iter()
                    .cloned()
                    .map(|f| (false, f))
                    .collect_vec()),
            },
            BoundShareInput::ChangeLog(r) => {
                let (fields, _name) = if let Relation::BaseTable(bound_base_table) = r {
                    (
                        bound_base_table.table_catalog.columns().to_vec(),
                        bound_base_table.table_catalog.name().to_owned(),
                    )
                } else {
                    return Err(ErrorCode::BindError(
                        "Change log CTE must be a base table".to_owned(),
                    )
                    .into());
                };
                let fields = fields
                    .into_iter()
                    .map(|x| {
                        (
                            x.is_hidden,
                            Field::with_name(x.data_type().clone(), x.name()),
                        )
                    })
                    .chain(vec![
                        (
                            false,
                            Field::with_name(
                                risingwave_common::types::DataType::Int16,
                                CHANGELOG_OP.to_owned(),
                            ),
                        ),
                        (
                            true,
                            Field::with_name(
                                risingwave_common::types::DataType::Serial,
                                _CHANGELOG_ROW_ID.to_owned(),
                            ),
                        ),
                    ])
                    .collect();
                Ok(fields)
            }
        }
    }
}
#[derive(Debug, Clone)]
pub struct BoundShare {
    pub(crate) share_id: ShareId,
    pub(crate) input: BoundShareInput,
}

impl RewriteExprsRecursive for BoundShare {
    fn rewrite_exprs_recursive(&mut self, rewriter: &mut impl crate::expr::ExprRewriter) {
        match &mut self.input {
            BoundShareInput::Query(q) => match q {
                Either::Left(q) => q.rewrite_exprs_recursive(rewriter),
                Either::Right(r) => r.rewrite_exprs_recursive(rewriter),
            },
            BoundShareInput::ChangeLog(r) => r.rewrite_exprs_recursive(rewriter),
        };
    }
}

```

## High-Level Overview

This file (`share.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 111
- Total characters: 4037
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `BaseTable`
- `BindError`
- `BoundQuery`
- `BoundShare`
- `BoundShareInput`
- `ChangeLog`
- `DataType`
- `Err`
- `ErrorCode`
- `ExprRewriter`
- `Left`
- `Query`
- `RecursiveUnion`
- `RewriteExprsRecursive`
- `Right`
- `RisingWave`
- `ShareId`
- `bind_context`
- `bound_base_table`
- `chain`
- `clone`
- `cloned`
- `collect`
- `collect_vec`
- `columns`
- `data_type`
- `derive`
- `fields`
- `into`
- `into_iter`
- `is_hidden`
- `iter`
- `let`
- `map`
- `name`
- `plan_node`
- `pub`
- `rewrite_exprs_recursive`
- `risingwave_common`
- `schema`
- `share_id`
- `table_catalog`
- `to_owned`
- `to_vec`
- `with_name`

## Code Structure

### Functions/Methods (2 found)

- `fields()`
- `rewrite_exprs_recursive()`

### Types/Classes (2 found)

- `BoundShareInput`
- `BoundShare`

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

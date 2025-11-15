# Documentation: delete.rs

## File Metadata
- **Path:** `src/frontend/src/binder/delete.rs`
- **Type:** .rs
- **Size:** 4079 characters, 117 lines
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

use risingwave_common::acl::AclMode;
use risingwave_common::catalog::{Schema, TableVersionId};
use risingwave_pb::user::grant_privilege::PbObject;
use risingwave_sqlparser::ast::{Expr, ObjectName, SelectItem};

use super::statement::RewriteExprsRecursive;
use super::{Binder, BoundBaseTable};
use crate::catalog::TableId;
use crate::error::{ErrorCode, Result, RwError};
use crate::expr::ExprImpl;
use crate::user::UserId;

#[derive(Debug, Clone)]
pub struct BoundDelete {
    /// Id of the table to perform deleting.
    pub table_id: TableId,

    /// Version id of the table.
    pub table_version_id: TableVersionId,

    /// Name of the table to perform deleting.
    pub table_name: String,

    /// Owner of the table to perform deleting.
    pub owner: UserId,

    /// Used for scanning the records to delete with the `selection`.
    pub table: BoundBaseTable,

    pub selection: Option<ExprImpl>,

    /// used for the 'RETURNING" keyword to indicate the returning items and schema
    /// if the list is empty and the schema is None, the output schema will be a INT64 as the
    /// affected row cnt
    pub returning_list: Vec<ExprImpl>,

    pub returning_schema: Option<Schema>,
}

impl RewriteExprsRecursive for BoundDelete {
    fn rewrite_exprs_recursive(&mut self, rewriter: &mut impl crate::expr::ExprRewriter) {
        self.selection =
            std::mem::take(&mut self.selection).map(|expr| rewriter.rewrite_expr(expr));

        let new_returning_list = std::mem::take(&mut self.returning_list)
            .into_iter()
            .map(|expr| rewriter.rewrite_expr(expr))
            .collect::<Vec<_>>();
        self.returning_list = new_returning_list;
    }
}

impl Binder {
    pub(super) fn bind_delete(
        &mut self,
        name: ObjectName,
        selection: Option<Expr>,
        returning_items: Vec<SelectItem>,
    ) -> Result<BoundDelete> {
        let (schema_name, table_name) = Self::resolve_schema_qualified_name(&self.db_name, name)?;
        let schema_name = schema_name.as_deref();
        let table = self.bind_table(schema_name, &table_name)?;

        let table_catalog = &table.table_catalog;
        Self::check_for_dml(table_catalog, false)?;
        self.check_privilege(
            PbObject::TableId(table_catalog.id.table_id),
            table_catalog.database_id,
            AclMode::Delete,
            table_catalog.owner,
        )?;

        if !returning_items.is_empty() && table_catalog.has_generated_column() {
            return Err(RwError::from(ErrorCode::BindError(
                "`RETURNING` clause is not supported for tables with generated columns".to_owned(),
            )));
        }
        let table_id = table_catalog.id;
        let owner = table_catalog.owner;
        let table_version_id = table_catalog.version_id().expect("table must be versioned");

        let (returning_list, fields) = self.bind_returning_list(returning_items)?;
        let returning = !returning_list.is_empty();
        let delete = BoundDelete {
            table_id,
            table_version_id,
            table_name,
            owner,
            table,
            selection: selection
                .map(|expr| self.bind_expr(expr)?.enforce_bool_clause("WHERE"))
                .transpose()?,
            returning_list,
            returning_schema: if returning {
                Some(Schema { fields })
            } else {
                None
            },
        };
        Ok(delete)
    }
}

```

## High-Level Overview

This file (`delete.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 117
- Total characters: 4079
- Identifiers found: 57

### Extracted Identifiers

The following 57 identifiers were extracted from this file:

- `AclMode`
- `BindError`
- `BoundBaseTable`
- `BoundDelete`
- `Err`
- `ErrorCode`
- `ExprImpl`
- `ExprRewriter`
- `ObjectName`
- `PbObject`
- `RewriteExprsRecursive`
- `RisingWave`
- `RwError`
- `SelectItem`
- `Some`
- `TableId`
- `TableVersionId`
- `UserId`
- `as_deref`
- `bind_delete`
- `bind_expr`
- `bind_returning_list`
- `bind_table`
- `check_for_dml`
- `check_privilege`
- `database_id`
- `db_name`
- `derive`
- `enforce_bool_clause`
- `expect`
- `from`
- `grant_privilege`
- `has_generated_column`
- `into_iter`
- `is_empty`
- `let`
- `map`
- `new_returning_list`
- `pub`
- `resolve_schema_qualified_name`
- `returning_items`
- `returning_list`
- `returning_schema`
- `rewrite_expr`
- `rewrite_exprs_recursive`
- `risingwave_common`
- `risingwave_pb`
- `risingwave_sqlparser`
- `schema_name`
- `table_catalog`

_(... and 7 more)_

## Code Structure

### Functions/Methods (2 found)

- `rewrite_exprs_recursive()`
- `bind_delete()`

### Types/Classes (1 found)

- `BoundDelete`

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

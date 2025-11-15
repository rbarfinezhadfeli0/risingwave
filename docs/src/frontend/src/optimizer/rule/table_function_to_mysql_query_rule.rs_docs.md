# Documentation: table_function_to_mysql_query_rule.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/rule/table_function_to_mysql_query_rule.rs`
- **Type:** .rs
- **Size:** 3494 characters, 90 lines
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

use itertools::Itertools;
use risingwave_common::catalog::{Field, Schema};
use risingwave_common::types::{DataType, ScalarImpl};

use super::{BoxedRule, Rule};
use crate::expr::{Expr, TableFunctionType};
use crate::optimizer::PlanRef;
use crate::optimizer::plan_node::generic::GenericPlanRef;
// use crate::optimizer::plan_node::{LogicalMySqlQuery, LogicalTableFunction};
use crate::optimizer::plan_node::{LogicalMySqlQuery, LogicalTableFunction};

/// Transform a special `TableFunction` (with `MYSQL_QUERY` table function type) into a `LogicalMySqlQuery`
pub struct TableFunctionToMySqlQueryRule {}
impl Rule for TableFunctionToMySqlQueryRule {
    fn apply(&self, plan: PlanRef) -> Option<PlanRef> {
        let logical_table_function: &LogicalTableFunction = plan.as_logical_table_function()?;
        if logical_table_function.table_function.function_type != TableFunctionType::MysqlQuery {
            return None;
        }
        assert!(!logical_table_function.with_ordinality);
        let table_function_return_type = logical_table_function.table_function().return_type();

        if let DataType::Struct(st) = table_function_return_type.clone() {
            let fields = st
                .iter()
                .map(|(name, data_type)| Field::with_name(data_type.clone(), name.to_owned()))
                .collect_vec();

            let schema = Schema::new(fields);

            assert_eq!(logical_table_function.table_function().args.len(), 6);
            let mut eval_args = vec![];
            for arg in &logical_table_function.table_function().args {
                assert_eq!(arg.return_type(), DataType::Varchar);
                let value = arg.try_fold_const().unwrap().unwrap();
                match value {
                    Some(ScalarImpl::Utf8(s)) => {
                        eval_args.push(s.to_string());
                    }
                    _ => {
                        unreachable!("must be a varchar")
                    }
                }
            }
            let hostname = eval_args[0].clone();
            let port = eval_args[1].clone();
            let username = eval_args[2].clone();
            let password = eval_args[3].clone();
            let database = eval_args[4].clone();
            let query = eval_args[5].clone();

            Some(
                LogicalMySqlQuery::new(
                    logical_table_function.ctx(),
                    schema,
                    hostname,
                    port,
                    username,
                    password,
                    database,
                    query,
                )
                .into(),
            )
        } else {
            unreachable!("TableFunction return type should be struct")
        }
    }
}

impl TableFunctionToMySqlQueryRule {
    pub fn create() -> BoxedRule {
        Box::new(TableFunctionToMySqlQueryRule {})
    }
}

```

## High-Level Overview

This file (`table_function_to_mysql_query_rule.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 90
- Total characters: 3494
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `BoxedRule`
- `DataType`
- `GenericPlanRef`
- `LogicalMySqlQuery`
- `LogicalTableFunction`
- `MysqlQuery`
- `PlanRef`
- `RisingWave`
- `ScalarImpl`
- `Some`
- `Struct`
- `TableFunction`
- `TableFunctionToMySqlQueryRule`
- `TableFunctionType`
- `Utf8`
- `apply`
- `as_logical_table_function`
- `assert_eq`
- `clone`
- `collect_vec`
- `create`
- `ctx`
- `data_type`
- `eval_args`
- `function_type`
- `into`
- `iter`
- `len`
- `logical_table_function`
- `map`
- `new`
- `plan_node`
- `push`
- `return_type`
- `risingwave_common`
- `should`
- `table_function`
- `table_function_return_type`
- `to_owned`
- `to_string`
- `try_fold_const`
- `type`
- `unwrap`
- `with_name`
- `with_ordinality`

## Code Structure

### Functions/Methods (2 found)

- `apply()`
- `create()`

### Types/Classes (1 found)

- `TableFunctionToMySqlQueryRule`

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

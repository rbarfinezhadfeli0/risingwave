# Documentation: test_utils.rs

## File Metadata
- **Path:** `src/sqlparser/src/test_utils.rs`
- **Type:** .rs
- **Size:** 4786 characters, 154 lines
- **Language:** RS

## Original Source

```rs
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

/// This module contains internal utilities used for testing the library.
/// While technically public, the library's users are not supposed to rely
/// on this module, as it will change without notice.
// Integration tests (i.e. everything under `tests/`) import this
// via `tests/test_utils/executor`.

#[cfg(not(feature = "std"))]
use alloc::{
    boxed::Box,
    string::{String, ToString},
    vec,
    vec::Vec,
};
use core::fmt::Debug;

use crate::ast::*;
use crate::parser::{Parser, ParserError};
use crate::tokenizer::Tokenizer;

pub fn run_parser_method<F, T: Debug + PartialEq>(sql: &str, f: F) -> T
where
    F: Fn(&mut Parser<'_>) -> T,
{
    let mut tokenizer = Tokenizer::new(sql);
    let tokens = tokenizer.tokenize_with_location().unwrap();
    f(&mut Parser(&tokens))
}

pub fn parse_sql_statements(sql: &str) -> Result<Vec<Statement>, ParserError> {
    Parser::parse_sql(sql)
    // To fail the `ensure_multiple_dialects_are_tested` test:
    // Parser::parse_sql(&**self.dialects.first().unwrap(), sql)
}

/// Ensures that `sql` parses as a single statement and returns it.
///
/// If non-empty `canonical` SQL representation is provided,
/// additionally asserts that parsing `sql` results in the same parse
/// tree as parsing `canonical`, and that serializing it back to string
/// results in the `canonical` representation.
#[track_caller]
pub fn one_statement_parses_to(sql: &str, canonical: &str) -> Statement {
    let mut statements = parse_sql_statements(sql).unwrap();
    assert_eq!(statements.len(), 1);

    if !canonical.is_empty() && sql != canonical {
        assert_eq!(parse_sql_statements(canonical).unwrap(), statements);
    }

    let only_statement = statements.pop().unwrap();
    if !canonical.is_empty() {
        assert_eq!(canonical, only_statement.to_string())
    }
    only_statement
}

/// Ensures that `sql` parses as a single [Statement], and is not modified
/// after a serialization round-trip.
#[track_caller]
pub fn verified_stmt(query: &str) -> Statement {
    one_statement_parses_to(query, query)
}

/// Ensures that `sql` parses as a single [Query], and is not modified
/// after a serialization round-trip.
#[track_caller]
pub fn verified_query(sql: &str) -> Query {
    match verified_stmt(sql) {
        Statement::Query(query) => *query,
        _ => panic!("Expected Query"),
    }
}

#[track_caller]
pub fn query(sql: &str, canonical: &str) -> Query {
    match one_statement_parses_to(sql, canonical) {
        Statement::Query(query) => *query,
        _ => panic!("Expected Query"),
    }
}

/// Ensures that `sql` parses as a single [Select], and is not modified
/// after a serialization round-trip.
#[track_caller]
pub fn verified_only_select(query: &str) -> Select {
    match verified_query(query).body {
        SetExpr::Select(s) => *s,
        _ => panic!("Expected SetExpr::Select"),
    }
}

/// Ensures that `sql` parses as an expression, and is not modified
/// after a serialization round-trip.
pub fn verified_expr(sql: &str) -> Expr {
    let ast = run_parser_method(sql, |parser| parser.parse_expr()).unwrap();
    assert_eq!(sql, &ast.to_string(), "round-tripping without changes");
    ast
}

pub fn only<T>(v: impl IntoIterator<Item = T>) -> T {
    let mut iter = v.into_iter();
    match (iter.next(), iter.next()) {
        (Some(item), None) => item,
        _ => {
            panic!("only called on collection without exactly one item")
        }
    }
}

pub fn expr_from_projection(item: &SelectItem) -> &Expr {
    match item {
        SelectItem::UnnamedExpr(expr) => expr,
        _ => panic!("Expected UnnamedExpr"),
    }
}

pub fn number(n: &'static str) -> Value {
    Value::Number(n.parse().unwrap())
}

pub fn table_alias(name: impl Into<String>) -> Option<TableAlias> {
    Some(TableAlias {
        name: Ident::new_unchecked(name),
        columns: vec![],
    })
}

pub fn table(name: impl Into<String>) -> TableFactor {
    TableFactor::Table {
        name: ObjectName(vec![Ident::new_unchecked(name.into())]),
        as_of: None,
        alias: None,
    }
}

pub fn join(relation: TableFactor) -> Join {
    Join {
        relation,
        join_operator: JoinOperator::Inner(JoinConstraint::Natural),
    }
}

```

## High-Level Overview

This file (`test_utils.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 154
- Total characters: 4786
- Identifiers found: 58

### Extracted Identifiers

The following 58 identifiers were extracted from this file:

- `Inner`
- `IntoIterator`
- `JoinConstraint`
- `JoinOperator`
- `Number`
- `ObjectName`
- `Parser`
- `ParserError`
- `PartialEq`
- `Query`
- `Select`
- `SelectItem`
- `SetExpr`
- `Some`
- `TableAlias`
- `TableFactor`
- `ToString`
- `UnnamedExpr`
- `as_of`
- `assert_eq`
- `cfg`
- `ensure_multiple_dialects_are_tested`
- `expr_from_projection`
- `first`
- `into`
- `into_iter`
- `is_empty`
- `join`
- `join_operator`
- `len`
- `match`
- `new`
- `new_unchecked`
- `next`
- `not`
- `number`
- `one_statement_parses_to`
- `only`
- `only_statement`
- `parse`
- `parse_expr`
- `parse_sql`
- `parse_sql_statements`
- `pop`
- `query`
- `run_parser_method`
- `table`
- `table_alias`
- `test_utils`
- `tests`

_(... and 8 more)_

## Code Structure

### Functions/Methods (14 found)

- `run_parser_method()`
- `parse_sql_statements()`
- `one_statement_parses_to()`
- `verified_stmt()`
- `verified_query()`
- `query()`
- `verified_only_select()`
- `verified_expr()`
- `only()`
- `expr_from_projection()`
- `number()`
- `table_alias()`
- `table()`
- `join()`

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

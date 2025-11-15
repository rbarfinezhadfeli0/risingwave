# Documentation: mod.rs

## File Metadata
- **Path:** `src/tests/sqlsmith/tests/frontend/mod.rs`
- **Type:** .rs
- **Size:** 9935 characters, 329 lines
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

use std::env;
use std::sync::Arc;

use libtest_mimic::{Arguments, Failed, Trial};
use rand::rngs::SmallRng;
use rand::{Rng, SeedableRng};
use risingwave_frontend::handler::HandlerArgs;
use risingwave_frontend::session::SessionImpl;
use risingwave_frontend::test_utils::LocalFrontend;
use risingwave_frontend::{
    Binder, FrontendOpts, OptimizerContext, OptimizerContextRef, Planner, handler,
};
use risingwave_sqlparser::ast::Statement;
use risingwave_sqlsmith::config::Configuration;
use risingwave_sqlsmith::{
    Table, is_permissible_error, mview_sql_gen, parse_create_table_statements, parse_sql, sql_gen,
};
use thiserror_ext::AsReport;
use tokio::runtime::Runtime;

type Result<T> = std::result::Result<T, Failed>;

/// Environment for Sqlsmith to generate and test queries
pub struct SqlsmithEnv {
    session: Arc<SessionImpl>,
    tables: Vec<Table>,
    setup_sql: String,
}

/// Executes sql queries, prints recoverable errors.
/// Panic recovery happens separately, see [`reproduce_failing_queries`].
/// Returns `Ok(true)` if query result was ignored.
/// Skip status is required, so that we know if a SQL statement writing to the database was skipped.
/// Then, we can infer the correct state of the database.
async fn handle(session: Arc<SessionImpl>, stmt: Statement, sql: Arc<str>) -> Result<bool> {
    let result = handler::handle(session.clone(), stmt, sql, vec![])
        .await
        .map(|_| ())
        .map_err(|e| format!("Error Reason:\n{}", e.as_report()).into());
    validate_result(result)
}

fn get_seed_table_sql() -> String {
    let seed_files = [
        "tests/testdata/tpch.sql",
        "tests/testdata/nexmark.sql",
        "tests/testdata/alltypes.sql",
    ];
    seed_files
        .iter()
        .map(|filename| std::fs::read_to_string(filename).unwrap())
        .collect::<String>()
}

/// Prints failing queries and their setup code, if execution fails.
/// NOTE: This depends on convention of test suites
/// not writing to stderr, unless the test fails.
/// (This applies to nextest).
fn reproduce_failing_queries(setup: &str, failing: &str) {
    eprintln!(
        "
---- START

-- Failing SQL setup code:
{}

-- Failing SQL query:
{};

---- END
",
        setup, failing
    );
}

/// Create the tables defined in testdata.
async fn create_tables(
    session: Arc<SessionImpl>,
    rng: &mut impl Rng,
) -> Result<(Vec<Table>, String)> {
    let mut setup_sql = String::with_capacity(1000);
    let sql = get_seed_table_sql();
    setup_sql.push_str(&sql);

    let (mut tables, statements) = parse_create_table_statements(sql);

    for s in statements {
        let create_sql: Arc<str> = Arc::from(s.to_string());
        handle(session.clone(), s, create_sql).await?;
    }

    // Generate some mviews
    for i in 0..20 {
        let (sql, table) = mview_sql_gen(
            rng,
            tables.clone(),
            &format!("m{}", i),
            &Configuration::default(),
        );
        let sql: Arc<str> = Arc::from(sql);
        reproduce_failing_queries(&setup_sql, &sql);
        setup_sql.push_str(&format!("{};", &sql));
        let stmts = parse_sql(&sql);
        let stmt = stmts[0].clone();
        let skipped = handle(session.clone(), stmt, sql).await?;
        if !skipped {
            tables.push(table);
        }
    }
    Ok((tables, setup_sql))
}

/// Unparse
fn unparse(sql: Statement) -> String {
    format!("{}", sql)
}

/// Parse first SQL statement
fn parse_first_sql_stmt(sql: &str) -> Statement {
    parse_sql(sql)[0].clone()
}

/// Tests property `parse(unparse(parse(sql))) == parse(sql)`
fn round_trip_parse_test(sql: &str) -> Result<Statement> {
    let start = parse_first_sql_stmt(sql);
    let round_trip = parse_first_sql_stmt(&unparse(parse_first_sql_stmt(sql)));
    if start != round_trip {
        Err(format!(
            "Roundtrip test failed\nStart: {}\nRoundtrip: {}\n\
            Start AST: {:?}\nRoundtrip AST: {:?}",
            sql, round_trip, start, round_trip
        )
        .into())
    } else {
        Ok(start)
    }
}

async fn test_stream_query(
    session: Arc<SessionImpl>,
    tables: Vec<Table>,
    seed: u64,
    setup_sql: &str,
) -> Result<()> {
    let mut rng;
    if let Ok(x) = env::var("RW_RANDOM_SEED_SQLSMITH")
        && x == "true"
    {
        rng = SmallRng::from_os_rng();
    } else {
        rng = SmallRng::seed_from_u64(seed);
    }

    let (sql, table) = mview_sql_gen(
        &mut rng,
        tables.clone(),
        "stream_query",
        &Configuration::default(),
    );
    let sql: Arc<str> = Arc::from(sql);
    reproduce_failing_queries(setup_sql, &sql);
    // The generated SQL must be parsable.
    let stmt = round_trip_parse_test(&sql)?;
    let skipped = handle(session.clone(), stmt, sql).await?;
    if !skipped {
        let drop_sql: Arc<str> = Arc::from(format!("DROP MATERIALIZED VIEW {}", table.name));
        let drop_stmts = parse_sql(&drop_sql);
        let drop_stmt = drop_stmts[0].clone();
        handle(session.clone(), drop_stmt, drop_sql).await?;
    }
    Ok(())
}

fn run_batch_query(
    session: Arc<SessionImpl>,
    context: OptimizerContextRef,
    stmt: Statement,
) -> Result<()> {
    let _guard = session.txn_begin_implicit();

    let mut binder = Binder::new(&session);
    let bound = binder
        .bind(stmt)
        .map_err(|e| Failed::from(format!("Failed to bind:\nReason:\n{}", e.as_report())))?;
    let mut planner = Planner::new_for_batch(context);
    let mut plan_root = planner.plan(bound).map_err(|e| {
        Failed::from(format!(
            "Failed to generate logical plan:\nReason:\n{}",
            e.as_report()
        ))
    })?;
    plan_root.gen_batch_plan().map_err(|e| {
        Failed::from(format!(
            "Failed to generate batch plan:\nReason:\n{}",
            e.as_report()
        ))
    })?;
    plan_root.gen_batch_distributed_plan().map_err(|e| {
        Failed::from(format!(
            "Failed to generate batch distributed plan:\nReason:\n{}",
            e.as_report()
        ))
    })?;
    Ok(())
}

fn test_batch_query(
    session: Arc<SessionImpl>,
    tables: Vec<Table>,
    seed: u64,
    setup_sql: &str,
) -> Result<()> {
    let mut rng;
    if let Ok(x) = env::var("RW_RANDOM_SEED_SQLSMITH")
        && x == "true"
    {
        rng = SmallRng::from_os_rng();
    } else {
        rng = SmallRng::seed_from_u64(seed);
    }

    let sql: Arc<str> = Arc::from(sql_gen(&mut rng, tables, &Configuration::default()));
    reproduce_failing_queries(setup_sql, &sql);

    // The generated SQL must be parsable.
    let stmt = round_trip_parse_test(&sql)?;
    let context: OptimizerContextRef =
        OptimizerContext::from_handler_args(HandlerArgs::new(session.clone(), &stmt, sql)?).into();

    match stmt {
        Statement::Query(_) => {
            let result = run_batch_query(session, context, stmt);
            validate_result(result)?;
            Ok(())
        }
        _ => Err(format!("Invalid Query: {}", stmt).into()),
    }
}

fn build_runtime() -> Runtime {
    tokio::runtime::Builder::new_current_thread()
        .enable_all()
        .build()
        .unwrap()
}

/// Setup schema, session for sqlsmith query tests to run.
/// It is synchronous as constrained by the `libtest_mimic` framework.
/// NOTE: tokio runtime is required by frontend to execute query phases.
fn setup_sqlsmith_with_seed(seed: u64) -> Result<SqlsmithEnv> {
    build_runtime().block_on(setup_sqlsmith_with_seed_inner(seed))
}

async fn setup_sqlsmith_with_seed_inner(seed: u64) -> Result<SqlsmithEnv> {
    let frontend = LocalFrontend::new(FrontendOpts::default()).await;
    let session = frontend.session_ref();

    let mut rng;
    if let Ok(x) = env::var("RW_RANDOM_SEED_SQLSMITH")
        && x == "true"
    {
        rng = SmallRng::from_os_rng();
    } else {
        rng = SmallRng::seed_from_u64(seed);
    }
    let (tables, setup_sql) = create_tables(session.clone(), &mut rng).await?;
    Ok(SqlsmithEnv {
        session,
        tables,
        setup_sql,
    })
}

/// Returns error if it is not permissible.
/// If error was permissible, query still failed, return skip status: true.
/// Otherwise no error: skip status: false.
fn validate_result<T>(result: Result<T>) -> Result<bool> {
    if let Err(e) = result {
        if let Some(s) = e.message()
            && is_permissible_error(s)
        {
            return Ok(true);
        } else {
            return Err(e);
        }
    }
    Ok(false)
}

pub fn run() {
    let args = Arguments::from_args();
    let env = Arc::new(setup_sqlsmith_with_seed(0).unwrap());

    let num_tests = 512;
    let tests = (0..num_tests)
        .map(|i| {
            let env = env.clone();
            Trial::test(format!("run_sqlsmith_on_frontend_{}", i), move || {
                let SqlsmithEnv {
                    session,
                    tables,
                    setup_sql,
                } = &*env;
                test_batch_query(session.clone(), tables.clone(), i, setup_sql)?;
                let test_stream_query =
                    test_stream_query(session.clone(), tables.clone(), i, setup_sql);
                build_runtime().block_on(test_stream_query)?;
                Ok(())
            })
        })
        .collect();

    libtest_mimic::run(&args, tests).exit();
}

```

## High-Level Overview

This file (`mod.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 329
- Total characters: 9935
- Identifiers found: 88

### Extracted Identifiers

The following 88 identifiers were extracted from this file:

- `AsReport`
- `Err`
- `FrontendOpts`
- `HandlerArgs`
- `LocalFrontend`
- `OptimizerContext`
- `OptimizerContextRef`
- `Query`
- `Result`
- `RisingWave`
- `SeedableRng`
- `SessionImpl`
- `SmallRng`
- `Some`
- `SqlsmithEnv`
- `as_report`
- `bind`
- `block_on`
- `build`
- `build_runtime`
- `clone`
- `collect`
- `create_sql`
- `create_tables`
- `default`
- `drop_sql`
- `drop_stmt`
- `drop_stmts`
- `enable_all`
- `exit`
- `from`
- `from_args`
- `from_handler_args`
- `from_os_rng`
- `gen_batch_distributed_plan`
- `gen_batch_plan`
- `get_seed_table_sql`
- `handle`
- `into`
- `is_permissible_error`
- `iter`
- `let`
- `libtest_mimic`
- `map`
- `map_err`
- `message`
- `mview_sql_gen`
- `new`
- `new_current_thread`
- `new_for_batch`

_(... and 38 more)_

## Code Structure

### Functions/Methods (15 found)

- `handle()`
- `get_seed_table_sql()`
- `reproduce_failing_queries()`
- `create_tables()`
- `unparse()`
- `parse_first_sql_stmt()`
- `round_trip_parse_test()`
- `test_stream_query()`
- `run_batch_query()`
- `test_batch_query()`
- `build_runtime()`
- `setup_sqlsmith_with_seed()`
- `setup_sqlsmith_with_seed_inner()`
- `validate_result()`
- `run()`

### Types/Classes (1 found)

- `SqlsmithEnv`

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

# Documentation: client.rs

## File Metadata
- **Path:** `src/tests/simulation/src/client.rs`
- **Type:** .rs
- **Size:** 6727 characters, 229 lines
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

use std::time::Duration;

use itertools::Itertools;
use lru::{Iter, LruCache};
use risingwave_sqlparser::ast::Statement;
use risingwave_sqlparser::parser::Parser;
use sqllogictest::{DBOutput, DefaultColumnType};

/// A RisingWave client.
pub struct RisingWave {
    client: tokio_postgres::Client,
    task: tokio::task::JoinHandle<()>,
    host: String,
    dbname: String,
    /// The `SET` statements that have been executed on this client.
    /// We need to replay them when reconnecting.
    set_stmts: SetStmts,
}

/// `SetStmts` stores and compacts all `SET` statements that have been executed in the client
/// history.
pub struct SetStmts {
    stmts_cache: LruCache<String, String>,
}

impl Default for SetStmts {
    fn default() -> Self {
        Self {
            stmts_cache: LruCache::unbounded(),
        }
    }
}

struct SetStmtsIterator<'a, 'b>
where
    'a: 'b,
{
    _stmts: &'a SetStmts,
    stmts_iter: core::iter::Rev<Iter<'b, String, String>>,
}

impl<'a> SetStmtsIterator<'a, '_> {
    fn new(stmts: &'a SetStmts) -> Self {
        Self {
            _stmts: stmts,
            stmts_iter: stmts.stmts_cache.iter().rev(),
        }
    }
}

impl SetStmts {
    fn push(&mut self, sql: &str) {
        let ast = Parser::parse_sql(sql).expect("a set statement should be parsed successfully");
        match ast
            .into_iter()
            .exactly_one()
            .expect("should contain only one statement")
        {
            // record `local` for variable and `SetTransaction` if supported in the future.
            Statement::SetVariable {
                local: _,
                variable,
                value: _,
            } => {
                let key = variable.real_value().to_lowercase();
                // store complete sql as value.
                self.stmts_cache.put(key, sql.to_owned());
            }
            _ => unreachable!(),
        }
    }
}

impl Iterator for SetStmtsIterator<'_, '_> {
    type Item = String;

    fn next(&mut self) -> Option<Self::Item> {
        let (_, stmt) = self.stmts_iter.next()?;
        Some(stmt.clone())
    }
}

impl RisingWave {
    pub async fn connect(
        host: String,
        dbname: String,
    ) -> Result<Self, tokio_postgres::error::Error> {
        let set_stmts = SetStmts::default();
        let (client, task) = Self::connect_inner(&host, &dbname, &set_stmts).await?;
        Ok(Self {
            client,
            task,
            host,
            dbname,
            set_stmts,
        })
    }

    pub async fn connect_inner(
        host: &str,
        dbname: &str,
        set_stmts: &SetStmts,
    ) -> Result<(tokio_postgres::Client, tokio::task::JoinHandle<()>), tokio_postgres::error::Error>
    {
        let (client, connection) = tokio_postgres::Config::new()
            .host(host)
            .port(4566)
            .dbname(dbname)
            .user("root")
            .connect_timeout(Duration::from_secs(5))
            .connect(tokio_postgres::NoTls)
            .await?;
        let task = tokio::spawn(async move {
            if let Err(e) = connection.await {
                tracing::error!("postgres connection error: {e}");
            }
        });
        // replay all SET statements
        for stmt in SetStmtsIterator::new(set_stmts) {
            client.simple_query(&stmt).await?;
        }
        Ok((client, task))
    }

    pub async fn reconnect(&mut self) -> Result<(), tokio_postgres::error::Error> {
        let (client, task) = Self::connect_inner(&self.host, &self.dbname, &self.set_stmts).await?;
        self.client = client;
        self.task = task;
        Ok(())
    }

    /// Returns a reference of the inner Postgres client.
    pub fn pg_client(&self) -> &tokio_postgres::Client {
        &self.client
    }
}

impl Drop for RisingWave {
    fn drop(&mut self) {
        self.task.abort();
    }
}

#[async_trait::async_trait]
impl sqllogictest::AsyncDB for RisingWave {
    type ColumnType = DefaultColumnType;
    type Error = tokio_postgres::error::Error;

    async fn run(&mut self, sql: &str) -> Result<DBOutput<Self::ColumnType>, Self::Error> {
        use sqllogictest::DBOutput;

        if self.client.is_closed() {
            // connection error, reset the client
            self.reconnect().await?;
        }

        if sql.trim_start().to_lowercase().starts_with("set") {
            self.set_stmts.push(sql);
        }

        let mut output = vec![];

        let rows = self.client.simple_query(sql).await?;
        let mut cnt = 0;
        for row in rows {
            let mut row_vec = vec![];
            match row {
                tokio_postgres::SimpleQueryMessage::Row(row) => {
                    for i in 0..row.len() {
                        match row.get(i) {
                            Some(v) => {
                                if v.is_empty() {
                                    row_vec.push("(empty)".to_owned());
                                } else {
                                    row_vec.push(v.to_owned());
                                }
                            }
                            None => row_vec.push("NULL".to_owned()),
                        }
                    }
                }
                tokio_postgres::SimpleQueryMessage::CommandComplete(cnt_) => {
                    cnt = cnt_;
                    break;
                }
                _ => unreachable!(),
            }
            output.push(row_vec);
        }

        if output.is_empty() {
            Ok(DBOutput::StatementComplete(cnt))
        } else {
            Ok(DBOutput::Rows {
                types: vec![DefaultColumnType::Any; output[0].len()],
                rows: output,
            })
        }
    }

    async fn shutdown(&mut self) {}

    fn engine_name(&self) -> &str {
        "risingwave"
    }

    async fn sleep(dur: Duration) {
        tokio::time::sleep(dur).await
    }

    async fn run_command(_command: std::process::Command) -> std::io::Result<std::process::Output> {
        unimplemented!("spawning process is not supported in simulation mode")
    }
}

```

## High-Level Overview

This file (`client.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 229
- Total characters: 6727
- Identifiers found: 67

### Extracted Identifiers

The following 67 identifiers were extracted from this file:

- `ColumnType`
- `CommandComplete`
- `DefaultColumnType`
- `Err`
- `Error`
- `Item`
- `JoinHandle`
- `LruCache`
- `NoTls`
- `RisingWave`
- `Row`
- `SetStmts`
- `SetStmtsIterator`
- `SetTransaction`
- `SetVariable`
- `SimpleQueryMessage`
- `Some`
- `StatementComplete`
- `abort`
- `async_trait`
- `clone`
- `connect`
- `connect_inner`
- `connect_timeout`
- `dbname`
- `default`
- `drop`
- `engine_name`
- `exactly_one`
- `expect`
- `from_secs`
- `get`
- `host`
- `into_iter`
- `is_closed`
- `is_empty`
- `iter`
- `len`
- `let`
- `new`
- `next`
- `parse_sql`
- `pg_client`
- `port`
- `push`
- `put`
- `real_value`
- `reconnect`
- `rev`
- `risingwave_sqlparser`

_(... and 17 more)_

## Code Structure

### Functions/Methods (14 found)

- `default()`
- `new()`
- `push()`
- `next()`
- `connect()`
- `connect_inner()`
- `reconnect()`
- `pg_client()`
- `drop()`
- `run()`
- `shutdown()`
- `engine_name()`
- `sleep()`
- `run_command()`

### Types/Classes (3 found)

- `RisingWave`
- `SetStmts`
- `SetStmtsIterator`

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

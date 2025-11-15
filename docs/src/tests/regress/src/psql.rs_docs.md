# Documentation: psql.rs

## File Metadata
- **Path:** `src/tests/regress/src/psql.rs`
- **Type:** .rs
- **Size:** 3739 characters, 130 lines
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

use anyhow::{Context, bail};
use tokio::process::Command;
use tracing::{debug, info};

use crate::Opts;

const PG_DB_NAME: &str = "postgres";

pub(crate) struct Psql {
    opts: Opts,
}

pub(crate) struct PsqlCommandBuilder {
    database: String,
    cmd: Command,
}

impl Psql {
    pub(crate) fn new(opts: Opts) -> Self {
        Self { opts }
    }

    #[allow(clippy::unused_async)]
    pub(crate) async fn init(&self) -> anyhow::Result<()> {
        info!("Initializing instances.");

        for _db in [self.opts.database_name(), PG_DB_NAME] {
            // self.drop_database_if_exists(db).await?;
            // self.create_database(db).await?;
        }

        Ok(())
    }

    pub(crate) async fn create_database<S: AsRef<str>>(&self, db: S) -> anyhow::Result<()> {
        info!("Creating database {}", db.as_ref());

        let mut cmd = PsqlCommandBuilder::new(PG_DB_NAME, &self.opts)
            .add_cmd(format!(
                r#"CREATE DATABASE "{}" TEMPLATE=template0 LC_COLLATE='C' LC_CTYPE='C'"#,
                db.as_ref()
            ))
            .build();

        let status = cmd
            .status()
            .await
            .with_context(|| format!("Failed to execute command: {:?}", cmd))?;
        if status.success() {
            info!("Succeeded to create database {}", db.as_ref());
            Ok(())
        } else {
            bail!("Failed to create database {}", db.as_ref())
        }
    }

    pub(crate) async fn drop_database_if_exists<S: AsRef<str>>(&self, db: S) -> anyhow::Result<()> {
        info!("Dropping database {} if exists", db.as_ref());

        let mut cmd = PsqlCommandBuilder::new("postgres", &self.opts)
            .add_cmd(format!(r#"DROP DATABASE IF EXISTS "{}""#, db.as_ref()))
            .build();

        debug!("Dropping database command is: {:?}", cmd);

        let status = cmd
            .status()
            .await
            .with_context(|| format!("Failed to execute command: {:?}", cmd))?;

        if status.success() {
            info!("Succeeded to drop database {}", db.as_ref());
            Ok(())
        } else {
            bail!("Failed to drop database {}", db.as_ref())
        }
    }
}

impl PsqlCommandBuilder {
    pub(crate) fn new<S: ToString>(database: S, opts: &Opts) -> Self {
        let mut cmd = Command::new("psql");
        cmd.arg("-X")
            .args(["-h", opts.host().as_str()])
            .args(["-p", format!("{}", opts.port()).as_str()]);

        Self {
            database: database.to_string(),
            cmd,
        }
    }

    pub(crate) fn add_cmd<S: AsRef<str>>(mut self, cmd: S) -> Self {
        let cmd = cmd.as_ref();
        let mut escaped_cmd = "".to_owned();

        // Escape any shell double-quote metacharacters
        for c in cmd.chars() {
            if r#"\"$`"#.contains(c) {
                escaped_cmd.push('\\');
            }
            escaped_cmd.push(c);
        }

        // Append command
        self.cmd.args(["-c", &escaped_cmd]);

        self
    }

    pub(crate) fn build(mut self) -> Command {
        self.cmd.arg(&self.database);
        self.cmd
    }
}

```

## High-Level Overview

This file (`psql.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 130
- Total characters: 3739
- Identifiers found: 30

### Extracted Identifiers

The following 30 identifiers were extracted from this file:

- `AsRef`
- `Psql`
- `PsqlCommandBuilder`
- `RisingWave`
- `ToString`
- `add_cmd`
- `allow`
- `arg`
- `args`
- `as_ref`
- `as_str`
- `build`
- `chars`
- `contains`
- `create_database`
- `database_name`
- `drop_database_if_exists`
- `escaped_cmd`
- `host`
- `init`
- `new`
- `port`
- `pub`
- `push`
- `status`
- `success`
- `to_owned`
- `to_string`
- `unused_async`
- `with_context`

## Code Structure

### Functions/Methods (7 found)

- `new()`
- `init()`
- `create_database()`
- `drop_database_if_exists()`
- `new()`
- `add_cmd()`
- `build()`

### Types/Classes (2 found)

- `Psql`
- `PsqlCommandBuilder`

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

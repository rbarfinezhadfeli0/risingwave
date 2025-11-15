# Documentation: opts.rs

## File Metadata
- **Path:** `src/tests/regress/src/opts.rs`
- **Type:** .rs
- **Size:** 4237 characters, 125 lines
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

use std::ffi::OsStr;
use std::path::{Path, PathBuf};

use anyhow::Context;
use clap::{Parser, ValueHint};
use path_absolutize::*;

#[derive(Debug, Clone, Copy, Eq, PartialEq)]
pub(crate) enum DatabaseMode {
    Postgres,
    Risingwave,
}

impl From<&OsStr> for DatabaseMode {
    fn from(mode: &OsStr) -> Self {
        let mode = mode
            .to_str()
            .expect("Expect utf-8 string for database mode");
        match mode.to_lowercase().as_str() {
            "postgres" | "pg" | "postgresql" => DatabaseMode::Postgres,
            "risingwave" | "rw" => DatabaseMode::Risingwave,
            _ => unreachable!("Unrecognized database mode. Support PostgreSQL or Risingwave only."),
        }
    }
}

#[derive(Parser, Debug, Clone)]
pub(crate) struct Opts {
    /// Database name used to connect to pg.
    #[clap(name = "DB", long = "database", default_value = "dev")]
    pg_db_name: String,
    /// Username used to connect to postgresql.
    #[clap(name = "PG_USERNAME", short = 'u', long = "user", default_value="postgres", value_hint=ValueHint::Username)]
    pg_user_name: String,
    /// Postgresql server address to test against.
    #[clap(name = "PG_SERVER_ADDRESS", long = "host", default_value = "localhost")]
    pg_server_host: String,
    /// Postgresql server port to test against.
    #[clap(name = "PG_SERVER_PORT", short = 'p', long = "port")]
    pg_server_port: u16,
    /// Input directory containing sqls, expected outputs.
    #[clap(name = "INPUT_DIR", short = 'i', long = "input", value_parser, value_hint = ValueHint::DirPath)]
    input_dir: PathBuf,
    /// Output directory containing output files, diff reuslts.
    #[clap(name = "OUTPUT_DIR", short = 'o', long = "output", value_parser, value_hint = ValueHint::DirPath)]
    output_dir: PathBuf,
    /// Schedule file containing each parallel schedule.
    #[clap(name = "SCHEDULE", short = 's', long = "schedule", value_parser, value_hint = ValueHint::FilePath)]
    schedule: PathBuf,
    /// Location for customized log file.
    #[clap(long, value_parser, default_value = "config/log4rs.yaml", value_hint=ValueHint::FilePath)]
    log4rs_config: PathBuf,
    /// Database mode
    #[clap(name = "DATABASE_MODE", long = "mode", value_parser)]
    database_mode: DatabaseMode,
}

impl Opts {
    pub(crate) fn pg_user_name(&self) -> &str {
        &self.pg_user_name
    }

    pub(crate) fn log4rs_config_path(&self) -> &Path {
        self.log4rs_config.as_path()
    }

    pub(crate) fn absolutized_input_dir(&self) -> anyhow::Result<PathBuf> {
        self.input_dir
            .absolutize()
            .map(|c| c.into_owned())
            .with_context(|| {
                format!(
                    "Failed to canonicalize input dir: {:?}",
                    self.input_dir.as_path()
                )
            })
    }

    pub(crate) fn absolutized_output_dir(&self) -> anyhow::Result<PathBuf> {
        self.output_dir
            .absolutize()
            .map(|c| c.into_owned())
            .with_context(|| {
                format!(
                    "Failed to canonicalize output dir: {:?}",
                    self.output_dir.as_path()
                )
            })
    }

    pub(crate) fn database_name(&self) -> &str {
        self.pg_db_name.as_str()
    }

    pub(crate) fn schedule_file_path(&self) -> &Path {
        self.schedule.as_path()
    }

    pub(crate) fn host(&self) -> String {
        self.pg_server_host.clone()
    }

    pub(crate) fn port(&self) -> u16 {
        self.pg_server_port
    }

    pub(crate) fn database_mode(&self) -> DatabaseMode {
        self.database_mode
    }
}

```

## High-Level Overview

This file (`opts.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 125
- Total characters: 4237
- Identifiers found: 41

### Extracted Identifiers

The following 41 identifiers were extracted from this file:

- `DatabaseMode`
- `DirPath`
- `FilePath`
- `Opts`
- `OsStr`
- `PartialEq`
- `PathBuf`
- `RisingWave`
- `ValueHint`
- `absolutize`
- `absolutized_input_dir`
- `absolutized_output_dir`
- `as_path`
- `as_str`
- `clap`
- `clone`
- `database_mode`
- `database_name`
- `default_value`
- `derive`
- `expect`
- `from`
- `host`
- `input_dir`
- `into_owned`
- `log4rs_config_path`
- `map`
- `output_dir`
- `path_absolutize`
- `pg_db_name`
- `pg_server_host`
- `pg_server_port`
- `pg_user_name`
- `port`
- `pub`
- `schedule_file_path`
- `to_lowercase`
- `to_str`
- `value_hint`
- `value_parser`
- `with_context`

## Code Structure

### Functions/Methods (10 found)

- `from()`
- `pg_user_name()`
- `log4rs_config_path()`
- `absolutized_input_dir()`
- `absolutized_output_dir()`
- `database_name()`
- `schedule_file_path()`
- `host()`
- `port()`
- `database_mode()`

### Types/Classes (2 found)

- `DatabaseMode`
- `Opts`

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

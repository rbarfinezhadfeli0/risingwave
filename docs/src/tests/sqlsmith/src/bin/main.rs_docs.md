# Documentation: main.rs

## File Metadata
- **Path:** `src/tests/sqlsmith/src/bin/main.rs`
- **Type:** .rs
- **Size:** 3817 characters, 129 lines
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

#![feature(register_tool)]
#![register_tool(rw)]
#![allow(rw::format_error)] // test code

use core::panic;
use std::time::Duration;

use clap::Parser as ClapParser;
use risingwave_sqlsmith::config::Configuration;
use risingwave_sqlsmith::print_function_table;
use risingwave_sqlsmith::test_runners::{generate, run, run_differential_testing};
use tokio_postgres::NoTls;

#[derive(ClapParser, Debug, Clone)]
#[clap(about, version, author)]
struct Opt {
    #[clap(subcommand)]
    command: Commands,
}

#[derive(clap::Args, Clone, Debug)]
struct TestOptions {
    /// The database server host.
    #[clap(long, default_value = "localhost")]
    host: String,

    /// The database server port.
    #[clap(short, long, default_value = "4566")]
    port: u16,

    /// The database name to connect.
    #[clap(short, long, default_value = "dev")]
    db: String,

    /// The database username.
    #[clap(short, long, default_value = "root")]
    user: String,

    /// The database password.
    #[clap(short = 'w', long, default_value = "")]
    pass: String,

    /// Path to the testing data files.
    #[clap(short, long)]
    testdata: String,

    /// The number of test cases to generate.
    #[clap(long, default_value = "100")]
    count: usize,

    /// Output directory - only applicable if we are generating
    /// query while testing.
    #[clap(long)]
    generate: Option<String>,

    /// Whether to run differential testing mode.
    #[clap(long)]
    differential_testing: bool,

    /// Path to weight configuration file.
    #[clap(long, default_value = "src/tests/sqlsmith/config.yml")]
    weight_config_path: String,
}

#[derive(clap::Subcommand, Clone, Debug)]
enum Commands {
    /// Prints the currently supported function/operator table.
    #[clap(name = "print-function-table")]
    PrintFunctionTable,

    /// Run testing.
    Test(TestOptions),
}

#[tokio::main(flavor = "multi_thread", worker_threads = 5)]
async fn main() {
    tracing_subscriber::fmt::init();

    let opt = Opt::parse();
    let command = opt.command;
    let opt = match command {
        Commands::PrintFunctionTable => {
            println!("{}", print_function_table());
            return;
        }
        Commands::Test(test_opts) => test_opts,
    };
    let (client, connection) = tokio_postgres::Config::new()
        .host(&opt.host)
        .port(opt.port)
        .dbname(&opt.db)
        .user(&opt.user)
        .password(&opt.pass)
        .connect_timeout(Duration::from_secs(5))
        .connect(NoTls)
        .await
        .unwrap_or_else(|e| panic!("Failed to connect to database: {}", e));
    tokio::spawn(async move {
        if let Err(e) = connection.await {
            tracing::error!("Postgres connection error: {:?}", e);
        }
    });
    let config = Configuration::new(&opt.weight_config_path);
    if opt.differential_testing {
        return run_differential_testing(&client, &opt.testdata, opt.count, &config, None)
            .await
            .unwrap();
    }
    if let Some(outdir) = opt.generate {
        generate(&client, &opt.testdata, opt.count, &outdir, &config, None).await;
    } else {
        run(&client, &opt.testdata, opt.count, &config, None).await;
    }
}

```

## High-Level Overview

This file (`main.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 129
- Total characters: 3817
- Identifiers found: 46

### Extracted Identifiers

The following 46 identifiers were extracted from this file:

- `ClapParser`
- `Commands`
- `Err`
- `NoTls`
- `Opt`
- `PrintFunctionTable`
- `RisingWave`
- `Some`
- `Test`
- `TestOptions`
- `allow`
- `clap`
- `connect`
- `connect_timeout`
- `dbname`
- `default_value`
- `derive`
- `differential_testing`
- `feature`
- `format_error`
- `from_secs`
- `generate`
- `host`
- `init`
- `let`
- `main`
- `multi_thread`
- `new`
- `parse`
- `password`
- `port`
- `print_function_table`
- `register_tool`
- `risingwave_sqlsmith`
- `run`
- `run_differential_testing`
- `spawn`
- `test_opts`
- `test_runners`
- `tokio_postgres`
- `tracing_subscriber`
- `unwrap`
- `unwrap_or_else`
- `user`
- `weight_config_path`
- `worker_threads`

## Code Structure

### Functions/Methods (1 found)

- `main()`

### Types/Classes (3 found)

- `Opt`
- `TestOptions`
- `Commands`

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

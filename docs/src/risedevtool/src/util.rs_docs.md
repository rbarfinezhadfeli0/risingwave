# Documentation: util.rs

## File Metadata
- **Path:** `src/risedevtool/src/util.rs`
- **Type:** .rs
- **Size:** 2963 characters, 114 lines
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

use std::fmt::Display;
use std::process::Command;
use std::sync::LazyLock;

use indicatif::{ProgressBar, ProgressStyle};
use itertools::Itertools;

pub fn get_program_name(cmd: &Command) -> String {
    let program_path = cmd.get_program().to_string_lossy();
    match program_path.rsplit_once('/') {
        Some((_, rest)) => rest.to_owned(),
        None => program_path.to_string(),
    }
}

pub fn get_program_args(cmd: &Command) -> String {
    cmd.get_args().map(|x| x.to_string_lossy()).join(" \\\n  ")
}

pub fn get_program_env_cmd(cmd: &Command) -> String {
    cmd.get_envs()
        .map(|(k, v)| {
            format!(
                "export {}={}",
                k.to_string_lossy(),
                v.map(|v| v.to_string_lossy()).unwrap_or_default()
            )
        })
        .join("\n")
}

pub fn new_spinner() -> ProgressBar {
    let pb = ProgressBar::new(0);
    pb.set_style(
        ProgressStyle::default_spinner()
            .template("🟡 {prefix}: {msg}")
            .unwrap(),
    );
    pb
}

pub fn begin_spin(pb: &ProgressBar) {
    pb.set_style(
        ProgressStyle::default_spinner()
            .template("{spinner} {prefix}: {msg}")
            .unwrap(),
    );
}

pub fn complete_spin(pb: &ProgressBar) {
    pb.set_style(
        ProgressStyle::default_spinner()
            .template("✅ {prefix}: {msg}")
            .unwrap(),
    );
}

pub fn fail_spin(pb: &ProgressBar) {
    pb.set_style(
        ProgressStyle::default_spinner()
            .template("❗ {prefix}: {msg}")
            .unwrap(),
    );
}

pub fn is_env_set(var: &str) -> bool {
    if let Ok(val) = std::env::var(var) {
        if let Ok(true) = val.parse() {
            return true;
        } else if let Ok(x) = val.parse::<usize>() {
            if x != 0 {
                return true;
            }
        }
    }
    false
}

pub fn is_enable_backtrace() -> bool {
    !is_env_set("DISABLE_BACKTRACE")
}

pub fn risedev_cmd() -> &'static str {
    static RISEDEV_CMD: LazyLock<String> = LazyLock::new(|| {
        if let Ok(val) = std::env::var("RISEDEV_CMD") {
            val
        } else {
            "./risedev".to_owned()
        }
    });

    RISEDEV_CMD.as_str()
}

pub fn stylized_risedev_subcmd(subcmd: &str) -> impl Display + use<> {
    console::style(format!("{} {}", risedev_cmd(), subcmd))
        .blue()
        .bold()
}

```

## High-Level Overview

This file (`util.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 114
- Total characters: 2963
- Identifiers found: 38

### Extracted Identifiers

The following 38 identifiers were extracted from this file:

- `LazyLock`
- `ProgressBar`
- `ProgressStyle`
- `RisingWave`
- `Some`
- `as_str`
- `begin_spin`
- `blue`
- `bold`
- `complete_spin`
- `default_spinner`
- `fail_spin`
- `get_args`
- `get_envs`
- `get_program`
- `get_program_args`
- `get_program_env_cmd`
- `get_program_name`
- `is_enable_backtrace`
- `is_env_set`
- `join`
- `map`
- `new`
- `new_spinner`
- `parse`
- `program_path`
- `risedev_cmd`
- `rsplit_once`
- `set_style`
- `style`
- `stylized_risedev_subcmd`
- `template`
- `to_owned`
- `to_string`
- `to_string_lossy`
- `unwrap`
- `unwrap_or_default`
- `var`

## Code Structure

### Functions/Methods (11 found)

- `get_program_name()`
- `get_program_args()`
- `get_program_env_cmd()`
- `new_spinner()`
- `begin_spin()`
- `complete_spin()`
- `fail_spin()`
- `is_env_set()`
- `is_enable_backtrace()`
- `risedev_cmd()`
- `stylized_risedev_subcmd()`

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

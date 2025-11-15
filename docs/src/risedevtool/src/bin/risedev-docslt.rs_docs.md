# Documentation: risedev-docslt.rs

## File Metadata
- **Path:** `src/risedevtool/src/bin/risedev-docslt.rs`
- **Type:** .rs
- **Size:** 3911 characters, 134 lines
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

use std::io::Write;
use std::path::{Path, PathBuf};

use anyhow::Result;
use itertools::Itertools;
use thiserror_ext::AsReport;
use tracing::*;

#[derive(Clone, PartialEq, Eq, PartialOrd, Ord)]
struct Position {
    filepath: PathBuf,
    line_no: usize,
}

struct SltBlock {
    position: Position,
    content: String,
}

/// Extracts all `slt` code blocks from a file.
fn extract_slt(filepath: &Path) -> Vec<SltBlock> {
    let content = std::fs::read_to_string(filepath).unwrap();

    let mut blocks = vec![];
    let mut iter = content.lines().enumerate();
    while let Some((i, line)) = iter.next() {
        if !line.trim_end().ends_with("```slt") {
            continue;
        }
        let mut content = String::new();
        loop {
            let Some((i, mut line)) = iter.next() else {
                panic!("unexpected end of file at {}", filepath.display());
            };
            line = line.trim();
            // skip empty lines
            if line.is_empty() {
                continue;
            }
            if !(line.starts_with("///") || line.starts_with("//!")) {
                panic!("expect /// or //! at {}:{}", filepath.display(), i + 1);
            }
            line = &line[3..];
            if line.trim() == "```" {
                break;
            }
            // strip one leading space
            content += line.strip_prefix(' ').unwrap_or(line);
            content += "\n";
        }
        blocks.push(SltBlock {
            position: Position {
                filepath: filepath.into(),
                line_no: i + 1,
            },
            content,
        });
    }
    blocks
}

fn main() -> Result<()> {
    tracing_subscriber::fmt()
        .with_max_level(tracing::Level::INFO)
        .without_time()
        .with_target(false)
        .with_level(true)
        .init();

    // output directory
    let slt_dir = PathBuf::from("e2e_test/generated/docslt");
    fs_err::remove_dir_all(&slt_dir).ok();
    fs_err::create_dir_all(&slt_dir)?;

    for entry in glob::glob("src/**/*.rs")? {
        let path = match entry {
            Ok(path) => path,
            Err(e) => {
                error!("{}", e.as_report());
                continue;
            }
        };
        let blocks = extract_slt(&path);
        if blocks.is_empty() {
            continue;
        }
        info!("found {} blocks at {}", blocks.len(), path.display());

        let slt_filename = path
            .components()
            .map(|comp| comp.as_os_str().to_str().unwrap())
            .filter(|name| *name != "src")
            .join("__")
            .replace(".rs", ".slt");
        let mut slt_file = fs_err::File::create(slt_dir.join(slt_filename))?;
        write!(
            slt_file,
            "\
            # DO NOT MODIFY THIS FILE\n\
            # This file is generated from `{}` at {}.\n\
            \n\
            statement ok\n\
            set RW_IMPLICIT_FLUSH to true;\n",
            path.display(),
            chrono::Utc::now()
        )?;
        for block in blocks {
            write!(
                slt_file,
                "\n\
                # ==== `slt` @ L{} ====\n\
                \n\
                {}\n",
                block.position.line_no, block.content
            )?;
        }
    }
    Ok(())
}

```

## High-Level Overview

This file (`risedev-docslt.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 134
- Total characters: 3911
- Identifiers found: 56

### Extracted Identifiers

The following 56 identifiers were extracted from this file:

- `AsReport`
- `Err`
- `PartialEq`
- `PartialOrd`
- `PathBuf`
- `Position`
- `RisingWave`
- `SltBlock`
- `Some`
- `as_os_str`
- `as_report`
- `components`
- `create`
- `create_dir_all`
- `derive`
- `display`
- `ends_with`
- `enumerate`
- `extract_slt`
- `filter`
- `fmt`
- `from`
- `fs_err`
- `glob`
- `init`
- `into`
- `is_empty`
- `join`
- `len`
- `line_no`
- `lines`
- `main`
- `map`
- `new`
- `next`
- `now`
- `push`
- `read_to_string`
- `remove_dir_all`
- `replace`
- `slt_dir`
- `slt_file`
- `slt_filename`
- `starts_with`
- `strip_prefix`
- `thiserror_ext`
- `to_str`
- `tracing_subscriber`
- `trim`
- `trim_end`

_(... and 6 more)_

## Code Structure

### Functions/Methods (2 found)

- `extract_slt()`
- `main()`

### Types/Classes (2 found)

- `Position`
- `SltBlock`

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

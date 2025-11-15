# Documentation: overwrite_options.rs

## File Metadata
- **Path:** `src/frontend/src/utils/overwrite_options.rs`
- **Type:** .rs
- **Size:** 3492 characters, 94 lines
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

use crate::handler::HandlerArgs;

/// Some options can be configured both in `WITH` clause and session variables.
/// The config in `WITH` clause has higher priority.
#[derive(Debug, Clone, Default)]
pub struct OverwriteOptions {
    pub source_rate_limit: Option<u32>,
    pub backfill_rate_limit: Option<u32>,
    pub dml_rate_limit: Option<u32>,
    pub sink_rate_limit: Option<u32>,
}

impl OverwriteOptions {
    pub(crate) const BACKFILL_RATE_LIMIT_KEY: &'static str = "backfill_rate_limit";
    pub(crate) const DML_RATE_LIMIT_KEY: &'static str = "dml_rate_limit";
    pub(crate) const SINK_RATE_LIMIT_KEY: &'static str = "sink_rate_limit";
    pub(crate) const SOURCE_RATE_LIMIT_KEY: &'static str = "source_rate_limit";

    pub fn new(args: &mut HandlerArgs) -> Self {
        let source_rate_limit = {
            if let Some(x) = args.with_options.remove(Self::SOURCE_RATE_LIMIT_KEY) {
                // FIXME(tabVersion): validate the value
                Some(x.parse::<u32>().unwrap())
            } else {
                let rate_limit = args.session.config().source_rate_limit();
                if rate_limit < 0 {
                    None
                } else {
                    Some(rate_limit as u32)
                }
            }
        };
        let backfill_rate_limit = {
            if let Some(x) = args.with_options.remove(Self::BACKFILL_RATE_LIMIT_KEY) {
                // FIXME(tabVersion): validate the value
                Some(x.parse::<u32>().unwrap())
            } else {
                let rate_limit = args.session.config().backfill_rate_limit();
                if rate_limit < 0 {
                    None
                } else {
                    Some(rate_limit as u32)
                }
            }
        };
        let dml_rate_limit = {
            if let Some(x) = args.with_options.remove(Self::DML_RATE_LIMIT_KEY) {
                // FIXME(tabVersion): validate the value
                Some(x.parse::<u32>().unwrap())
            } else {
                let rate_limit = args.session.config().dml_rate_limit();
                if rate_limit < 0 {
                    None
                } else {
                    Some(rate_limit as u32)
                }
            }
        };
        let sink_rate_limit = {
            if let Some(x) = args.with_options.remove(Self::SINK_RATE_LIMIT_KEY) {
                // FIXME(tabVersion): validate the value
                Some(x.parse::<u32>().unwrap())
            } else {
                let rate_limit = args.session.config().sink_rate_limit();
                if rate_limit < 0 {
                    None
                } else {
                    Some(rate_limit as u32)
                }
            }
        };
        Self {
            source_rate_limit,
            backfill_rate_limit,
            dml_rate_limit,
            sink_rate_limit,
        }
    }
}

```

## High-Level Overview

This file (`overwrite_options.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 94
- Total characters: 3492
- Identifiers found: 17

### Extracted Identifiers

The following 17 identifiers were extracted from this file:

- `FIXME`
- `HandlerArgs`
- `OverwriteOptions`
- `RisingWave`
- `Some`
- `backfill_rate_limit`
- `config`
- `derive`
- `dml_rate_limit`
- `new`
- `pub`
- `rate_limit`
- `remove`
- `sink_rate_limit`
- `source_rate_limit`
- `unwrap`
- `with_options`

## Code Structure

### Functions/Methods (1 found)

- `new()`

### Types/Classes (1 found)

- `OverwriteOptions`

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

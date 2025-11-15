# Documentation: alter_system.rs

## File Metadata
- **Path:** `src/frontend/src/handler/alter_system.rs`
- **Type:** .rs
- **Size:** 3512 characters, 83 lines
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

use pgwire::pg_response::StatementType;
use risingwave_common::session_config::SessionConfig;
use risingwave_common::system_param::reader::SystemParamsRead;
use risingwave_sqlparser::ast::{Ident, SetVariableValue};

use super::variable::set_var_to_param_str;
use super::{HandlerArgs, RwPgResponse};
use crate::error::{ErrorCode, Result};

// Warn user if barrier_interval_ms is set above 5mins.
const NOTICE_BARRIER_INTERVAL_MS: u32 = 300000;
// Warn user if checkpoint_frequency is set above 60.
const NOTICE_CHECKPOINT_FREQUENCY: u64 = 60;

pub async fn handle_alter_system(
    handler_args: HandlerArgs,
    param: Ident,
    value: SetVariableValue,
) -> Result<RwPgResponse> {
    let value = set_var_to_param_str(&value);
    let param_name = param.to_string();
    let meta_client = handler_args.session.env().meta_client();
    let mut builder = RwPgResponse::builder(StatementType::ALTER_SYSTEM);

    // Currently session params are separated from system params. If the param exist in session params, we set it. Otherwise
    // we try to set it as a system param.
    if SessionConfig::contains_param(&param_name) {
        if SessionConfig::check_no_alter_sys(&param_name)? {
            return Err(ErrorCode::InternalError(format!(
                "session param {} cannot be altered system wide",
                param_name
            ))
            .into());
        }
        meta_client
            .set_session_param(param_name.clone(), value.clone())
            .await?;

        if let Some(value) = value {
            builder = builder.notice(format!(
                "The config {param_name} of the current session has already been set to {value}"
            ));
            handler_args
                .session
                .set_config(param_name.as_str(), value)?;
        } else {
            builder = builder.notice(format!(
                "The config {param_name} of the current session has already been reset to default"
            ));
            handler_args.session.reset_config(param_name.as_str())?;
        }
    } else {
        let params = meta_client.set_system_param(param_name, value).await?;
        if let Some(params) = params {
            if params.barrier_interval_ms() >= NOTICE_BARRIER_INTERVAL_MS {
                builder = builder.notice(
                    format!("Barrier interval is set to {} ms >= {} ms. This can hurt freshness and potentially cause OOM.",
                             params.barrier_interval_ms(), NOTICE_BARRIER_INTERVAL_MS));
            }
            if params.checkpoint_frequency() >= NOTICE_CHECKPOINT_FREQUENCY {
                builder = builder.notice(
                    format!("Checkpoint frequency is set to {} >= {}. This can hurt freshness and potentially cause OOM.",
                             params.checkpoint_frequency(), NOTICE_CHECKPOINT_FREQUENCY));
            }
        }
    }
    Ok(builder.into())
}

```

## High-Level Overview

This file (`alter_system.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 83
- Total characters: 3512
- Identifiers found: 36

### Extracted Identifiers

The following 36 identifiers were extracted from this file:

- `Err`
- `ErrorCode`
- `HandlerArgs`
- `InternalError`
- `RisingWave`
- `RwPgResponse`
- `SessionConfig`
- `SetVariableValue`
- `Some`
- `StatementType`
- `SystemParamsRead`
- `as_str`
- `barrier_interval_ms`
- `builder`
- `check_no_alter_sys`
- `checkpoint_frequency`
- `clone`
- `contains_param`
- `env`
- `handle_alter_system`
- `handler_args`
- `into`
- `meta_client`
- `notice`
- `param_name`
- `pg_response`
- `reset_config`
- `risingwave_common`
- `risingwave_sqlparser`
- `session_config`
- `set_config`
- `set_session_param`
- `set_system_param`
- `set_var_to_param_str`
- `system_param`
- `to_string`

## Code Structure

### Functions/Methods (1 found)

- `handle_alter_system()`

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

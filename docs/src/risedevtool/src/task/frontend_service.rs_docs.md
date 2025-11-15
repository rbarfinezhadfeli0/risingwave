# Documentation: frontend_service.rs

## File Metadata
- **Path:** `src/risedevtool/src/task/frontend_service.rs`
- **Type:** .rs
- **Size:** 3277 characters, 101 lines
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

use std::process::Command;

use anyhow::{Result, anyhow};
use itertools::Itertools;

use super::{ExecuteContext, Task};
use crate::util::{get_program_args, get_program_env_cmd, get_program_name};
use crate::{FrontendConfig, add_tempo_endpoint};

pub struct FrontendService {
    config: FrontendConfig,
}

impl FrontendService {
    pub fn new(config: FrontendConfig) -> Result<Self> {
        Ok(Self { config })
    }

    /// Apply command args according to config
    pub fn apply_command_args(cmd: &mut Command, config: &FrontendConfig) -> Result<()> {
        cmd.arg("--listen-addr")
            .arg(format!("{}:{}", config.listen_address, config.port))
            .arg("--advertise-addr")
            .arg(format!("{}:{}", config.address, config.port))
            .arg("--prometheus-listener-addr")
            .arg(format!(
                "{}:{}",
                config.listen_address, config.exporter_port
            ))
            .arg("--health-check-listener-addr")
            .arg(format!(
                "{}:{}",
                config.listen_address, config.health_check_port
            ));

        let provide_meta_node = config.provide_meta_node.as_ref().unwrap();
        if provide_meta_node.is_empty() {
            return Err(anyhow!(
                "Cannot configure node: no meta node found in this configuration."
            ));
        } else {
            cmd.arg("--meta-addr").arg(
                provide_meta_node
                    .iter()
                    .map(|meta_node| format!("http://{}:{}", meta_node.address, meta_node.port))
                    .join(","),
            );
        }

        let provide_tempo = config.provide_tempo.as_ref().unwrap();
        add_tempo_endpoint(provide_tempo, cmd)?;

        Ok(())
    }
}

impl Task for FrontendService {
    fn execute(&mut self, ctx: &mut ExecuteContext<impl std::io::Write>) -> anyhow::Result<()> {
        ctx.service(self);
        ctx.pb.set_message("starting...");

        let mut cmd = ctx.risingwave_cmd("frontend-node")?;

        Self::apply_command_args(&mut cmd, &self.config)?;

        if !self.config.user_managed {
            ctx.run_command(ctx.tmux_run(cmd)?)?;
            ctx.pb.set_message("started");
        } else {
            ctx.pb.set_message("user managed");
            writeln!(
                &mut ctx.log,
                "Please use the following parameters to start the frontend:\n{}\n{} {}\n\n",
                get_program_env_cmd(&cmd),
                get_program_name(&cmd),
                get_program_args(&cmd)
            )?;
        }

        Ok(())
    }

    fn id(&self) -> String {
        self.config.id.clone()
    }
}

```

## High-Level Overview

This file (`frontend_service.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 101
- Total characters: 3277
- Identifiers found: 32

### Extracted Identifiers

The following 32 identifiers were extracted from this file:

- `Err`
- `ExecuteContext`
- `FrontendConfig`
- `FrontendService`
- `RisingWave`
- `add_tempo_endpoint`
- `apply_command_args`
- `arg`
- `as_ref`
- `clone`
- `execute`
- `exporter_port`
- `get_program_args`
- `get_program_env_cmd`
- `get_program_name`
- `health_check_port`
- `is_empty`
- `iter`
- `join`
- `listen_address`
- `map`
- `meta_node`
- `new`
- `provide_meta_node`
- `provide_tempo`
- `risingwave_cmd`
- `run_command`
- `service`
- `set_message`
- `tmux_run`
- `unwrap`
- `user_managed`

## Code Structure

### Functions/Methods (4 found)

- `new()`
- `apply_command_args()`
- `execute()`
- `id()`

### Types/Classes (1 found)

- `FrontendService`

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

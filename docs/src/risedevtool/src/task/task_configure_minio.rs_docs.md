# Documentation: task_configure_minio.rs

## File Metadata
- **Path:** `src/risedevtool/src/task/task_configure_minio.rs`
- **Type:** .rs
- **Size:** 3933 characters, 124 lines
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
use std::process::Command;
use std::time::Duration;

use anyhow::{Result, anyhow};

use super::{ExecuteContext, Task};
use crate::MinioConfig;

const HUMMOCK_REMOTE_NAME: &str = "hummock-minio";

pub struct ConfigureMinioTask {
    mcli_path: String,
    mcli_config_path: String,
    config: MinioConfig,
}

impl ConfigureMinioTask {
    pub fn new(config: MinioConfig) -> Result<Self> {
        let prefix_bin = env::var("PREFIX_BIN")?;
        let prefix_config = env::var("PREFIX_CONFIG")?;
        Ok(Self {
            mcli_path: format!("{}/mcli", prefix_bin),
            mcli_config_path: format!("{}/mcli", prefix_config),
            config,
        })
    }

    fn mcli(&mut self) -> Command {
        let mut cmd = Command::new(self.mcli_path.clone());
        cmd.arg("-C").arg(&self.mcli_config_path);
        cmd
    }
}

impl Task for ConfigureMinioTask {
    fn execute(&mut self, ctx: &mut ExecuteContext<impl std::io::Write>) -> anyhow::Result<()> {
        ctx.pb.set_message("waiting for online...");
        let minio_address = format!("{}:{}", self.config.address, self.config.port);
        let minio_console_address = format!(
            "{}:{}",
            self.config.console_address, self.config.console_port
        );
        let health_check_addr = format!("http://{}/minio/health/live", minio_address);
        ctx.wait_http(&health_check_addr)?;

        ctx.pb.set_message("configure...");

        let mut last_result = Err(anyhow!("unreachable"));

        // Wait for server to be configured, otherwise there might be `Server uninitialized` error.

        for _ in 0..100 {
            let mut cmd = self.mcli();
            cmd.arg("alias")
                .arg("set")
                .arg(HUMMOCK_REMOTE_NAME)
                .arg(format!("http://{}", minio_address))
                .arg(&self.config.root_user)
                .arg(&self.config.root_password);

            last_result = ctx.run_command(cmd);
            if last_result.is_ok() {
                break;
            }

            std::thread::sleep(Duration::from_millis(50));
        }

        last_result?;

        // Previously, we create a normal user for MinIO. Now we want to simplify the whole process,
        // and only create the bucket and access using root credentials.

        // let mut cmd =
        // self.mcli(); cmd.arg("admin")
        //     .arg("user")
        //     .arg("add")
        //     .arg(format!("{}/", HUMMOCK_REMOTE_NAME))
        //     .arg(&self.config.hummock_user)
        //     .arg(&self.config.hummock_password);
        // ctx.run_command(cmd)?;

        // let mut cmd = self.mcli();
        // cmd.arg("admin")
        //     .arg("policy")
        //     .arg("set")
        //     .arg(format!("{}/", HUMMOCK_REMOTE_NAME))
        //     .arg("readwrite")
        //     .arg(format!("user={}", self.config.hummock_user));
        // ctx.run_command(cmd)?;

        let mut cmd = self.mcli();
        cmd.arg("mb").arg(format!(
            "{}/{}",
            HUMMOCK_REMOTE_NAME, self.config.hummock_bucket
        ));
        ctx.run_command(cmd).ok();

        ctx.complete_spin();

        ctx.pb.set_message(format!(
            "api http://{}/, console http://{}/",
            minio_address, minio_console_address
        ));

        Ok(())
    }
}

```

## High-Level Overview

This file (`task_configure_minio.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 124
- Total characters: 3933
- Identifiers found: 33

### Extracted Identifiers

The following 33 identifiers were extracted from this file:

- `ConfigureMinioTask`
- `Err`
- `ExecuteContext`
- `MinioConfig`
- `RisingWave`
- `arg`
- `clone`
- `complete_spin`
- `console_address`
- `console_port`
- `execute`
- `from_millis`
- `health_check_addr`
- `hummock_bucket`
- `hummock_password`
- `hummock_user`
- `is_ok`
- `last_result`
- `mcli`
- `mcli_config_path`
- `mcli_path`
- `minio_address`
- `minio_console_address`
- `new`
- `prefix_bin`
- `prefix_config`
- `root_password`
- `root_user`
- `run_command`
- `set_message`
- `sleep`
- `var`
- `wait_http`

## Code Structure

### Functions/Methods (3 found)

- `new()`
- `mcli()`
- `execute()`

### Types/Classes (1 found)

- `ConfigureMinioTask`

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

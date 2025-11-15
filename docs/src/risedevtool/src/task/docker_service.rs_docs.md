# Documentation: docker_service.rs

## File Metadata
- **Path:** `src/risedevtool/src/task/docker_service.rs`
- **Type:** .rs
- **Size:** 5238 characters, 176 lines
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
use std::path::Path;
use std::process::{Command, Stdio};

use anyhow::{Context, Result};

use super::{ExecuteContext, Task};
use crate::DummyService;

/// Configuration for a docker-backed service.
///
/// The trait can be implemented for the configuration struct of a service.
/// After that, use `DockerService<Config>` as the service type.
pub trait DockerServiceConfig: Send + 'static {
    /// The unique identifier of the service.
    fn id(&self) -> String;

    /// Whether the service is managed by the user.
    ///
    /// If true, no docker container will be started and the service will be forwarded to
    /// the [`DummyService`].
    fn is_user_managed(&self) -> bool;

    /// The docker image to use, e.g. `mysql:5.7`.
    fn image(&self) -> String;

    /// Additional arguments to pass to the docker container.
    fn args(&self) -> Vec<String> {
        vec![]
    }

    /// The environment variables to pass to the docker container.
    fn envs(&self) -> Vec<(String, String)> {
        vec![]
    }

    /// The ports to expose on the host, e.g. `("0.0.0.0:23306", "3306")`.
    ///
    /// The first element of the tuple is the host port (or address), the second is the
    /// container port.
    fn ports(&self) -> Vec<(String, String)> {
        vec![]
    }

    /// The path in the container to persist data to, e.g. `/var/lib/mysql`.
    ///
    /// `Some` if the service is specified to persist data, `None` otherwise.
    fn data_path(&self) -> Option<String> {
        None
    }
}

/// A service that runs a docker container with the given configuration.
pub struct DockerService<B> {
    config: B,
}

impl<B> DockerService<B>
where
    B: DockerServiceConfig,
{
    pub fn new(config: B) -> Self {
        Self { config }
    }

    /// Run `docker image inspect <image>` to check if the image exists locally.
    ///
    /// `docker run --pull=missing` does the same thing, but as we split the pull and run
    /// into two commands while `pull` does not provide such an option, we need to check
    /// the image existence manually.
    fn check_image_exists(&self) -> bool {
        Command::new("docker")
            .arg("image")
            .arg("inspect")
            .arg(self.config.image())
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .status()
            .map(|status| status.success())
            .unwrap_or(false)
    }

    fn docker_pull(&self) -> Command {
        let mut cmd = Command::new("docker");
        cmd.arg("pull").arg(self.config.image());
        cmd
    }

    fn docker_run(&self) -> Result<Command> {
        let mut cmd = Command::new("docker");
        cmd.arg("run")
            .arg("--rm")
            .arg("--name")
            .arg(format!("risedev-{}", self.id()))
            .arg("--add-host")
            .arg("host.docker.internal:host-gateway");

        for (k, v) in self.config.envs() {
            cmd.arg("-e").arg(format!("{k}={v}"));
        }
        for (container, host) in self.config.ports() {
            cmd.arg("-p").arg(format!("{container}:{host}"));
        }

        if let Some(data_path) = self.config.data_path() {
            let path = Path::new(&env::var("PREFIX_DATA")?).join(self.id());
            fs_err::create_dir_all(&path)?;
            cmd.arg("-v")
                .arg(format!("{}:{}", path.to_string_lossy(), data_path));
        }

        cmd.arg(self.config.image());

        cmd.args(self.config.args());

        Ok(cmd)
    }
}

impl<B> Task for DockerService<B>
where
    B: DockerServiceConfig,
{
    fn execute(&mut self, ctx: &mut ExecuteContext<impl std::io::Write>) -> anyhow::Result<()> {
        if self.config.is_user_managed() {
            return DummyService::new(&self.id()).execute(ctx);
        }

        ctx.service(self);

        check_docker_installed()?;

        if !self.check_image_exists() {
            ctx.pb
                .set_message(format!("pulling image `{}`...", self.config.image()));
            ctx.run_command(self.docker_pull())?;
        }

        ctx.pb.set_message("starting...");
        ctx.run_command(ctx.tmux_run(self.docker_run()?)?)?;

        ctx.pb.set_message("started");

        Ok(())
    }

    fn id(&self) -> String {
        self.config.id()
    }
}

fn check_docker_installed() -> Result<()> {
    Command::new("docker")
        .arg("--version")
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .status()
        .map_err(anyhow::Error::from)
        .and_then(|status| status.exit_ok().map_err(anyhow::Error::from))
        .context("service requires docker to be installed")
}

```

## High-Level Overview

This file (`docker_service.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 176
- Total characters: 5238
- Identifiers found: 42

### Extracted Identifiers

The following 42 identifiers were extracted from this file:

- `DockerService`
- `DockerServiceConfig`
- `DummyService`
- `ExecuteContext`
- `RisingWave`
- `Some`
- `and_then`
- `arg`
- `args`
- `can`
- `check_docker_installed`
- `check_image_exists`
- `context`
- `create_dir_all`
- `data_path`
- `docker_pull`
- `docker_run`
- `envs`
- `execute`
- `exit_ok`
- `for`
- `fs_err`
- `image`
- `is_user_managed`
- `join`
- `map`
- `map_err`
- `new`
- `null`
- `port`
- `ports`
- `run_command`
- `service`
- `set_message`
- `status`
- `stderr`
- `stdout`
- `success`
- `tmux_run`
- `to_string_lossy`
- `unwrap_or`
- `var`

## Code Structure

### Functions/Methods (14 found)

- `id()`
- `is_user_managed()`
- `image()`
- `args()`
- `envs()`
- `ports()`
- `data_path()`
- `new()`
- `check_image_exists()`
- `docker_pull()`
- `docker_run()`
- `execute()`
- `id()`
- `check_docker_installed()`

### Types/Classes (4 found)

- `can`
- `of`
- `DockerServiceConfig`
- `DockerService`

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

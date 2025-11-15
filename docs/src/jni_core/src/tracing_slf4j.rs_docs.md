# Documentation: tracing_slf4j.rs

## File Metadata
- **Path:** `src/jni_core/src/tracing_slf4j.rs`
- **Type:** .rs
- **Size:** 3496 characters, 111 lines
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

use std::borrow::Cow;

use jni::objects::JString;
use jni::sys::{jboolean, jint};
use tracing::Level;

use crate::{EnvParam, execute_and_catch};

const TARGET: &str = "risingwave_connector_node";

#[unsafe(no_mangle)]
pub(crate) extern "system" fn Java_com_risingwave_java_binding_Binding_tracingSlf4jEvent(
    env: EnvParam<'_>,
    thread_name: JString<'_>,
    class_name: JString<'_>,
    level: jint,
    message: JString<'_>,
    stack_trace: JString<'_>,
) {
    execute_and_catch(env, move |env| {
        let thread_name = env.get_string(&thread_name)?;
        let thread_name: Cow<'_, str> = (&thread_name).into();

        let class_name = env.get_string(&class_name)?;
        let class_name: Cow<'_, str> = (&class_name).into();

        let message = env.get_string(&message)?;
        let message: Cow<'_, str> = (&message).into();

        let stack_trace = if stack_trace.is_null() {
            None
        } else {
            Some(env.get_string(&stack_trace)?)
        };
        let stack_trace: Option<Cow<'_, str>> = stack_trace.as_ref().map(|c| c.into());
        let stack_trace: Option<&str> = stack_trace.as_deref();

        macro_rules! event {
            ($lvl:expr) => {
                tracing::event!(
                    target: TARGET,
                    $lvl,
                    thread = &*thread_name,
                    class = &*class_name,
                    error = stack_trace,
                    "{message}",
                )
            };
        }

        // See `com.risingwave.tracing.TracingSlf4jImpl`.
        match level {
            0 => event!(Level::ERROR),
            1 => event!(Level::WARN),
            2 => event!(Level::INFO),
            3 => event!(Level::DEBUG),
            4 => event!(Level::TRACE),
            _ => unreachable!(),
        }

        Ok(())
    })
}

#[unsafe(no_mangle)]
pub(crate) extern "system" fn Java_com_risingwave_java_binding_Binding_tracingSlf4jEventEnabled(
    env: EnvParam<'_>,
    level: jint,
) -> jboolean {
    execute_and_catch(env, move |_env| {
        // Currently we only support `StaticDirective` in `tracing-subscriber`, so
        // filtering by fields like `thread` and `class` is not supported.
        // TODO: should we support dynamic `Directive`?
        macro_rules! event_enabled {
            ($lvl:expr) => {
                tracing::event_enabled!(
                    target: TARGET,
                    $lvl,
                )
            };
        }

        // See `com.risingwave.tracing.TracingSlf4jImpl`.
        let enabled = match level {
            0 => event_enabled!(Level::ERROR),
            1 => event_enabled!(Level::WARN),
            2 => event_enabled!(Level::INFO),
            3 => event_enabled!(Level::DEBUG),
            4 => event_enabled!(Level::TRACE),
            _ => unreachable!(),
        };

        Ok(enabled)
    })
    .into()
}

```

## High-Level Overview

This file (`tracing_slf4j.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 111
- Total characters: 3496
- Identifiers found: 22

### Extracted Identifiers

The following 22 identifiers were extracted from this file:

- `EnvParam`
- `Java_com_risingwave_java_binding_Binding_tracingSlf4jEvent`
- `Java_com_risingwave_java_binding_Binding_tracingSlf4jEventEnabled`
- `RisingWave`
- `Some`
- `StaticDirective`
- `as_deref`
- `as_ref`
- `class_name`
- `event_enabled`
- `execute_and_catch`
- `get_string`
- `into`
- `is_null`
- `macro_rules`
- `map`
- `no_mangle`
- `pub`
- `risingwave_connector_node`
- `stack_trace`
- `thread_name`
- `unsafe`

## Code Structure

### Functions/Methods (2 found)

- `Java_com_risingwave_java_binding_Binding_tracingSlf4jEvent()`
- `Java_com_risingwave_java_binding_Binding_tracingSlf4jEventEnabled()`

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

# Documentation: subtask.rs

## File Metadata
- **Path:** `src/stream/src/executor/subtask.rs`
- **Type:** .rs
- **Size:** 3409 characters, 88 lines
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

use futures::Future;
use thiserror_ext::AsReport;
use tokio::sync::mpsc;
use tokio::sync::mpsc::error::SendError;
use tokio_stream::wrappers::ReceiverStream;

use super::actor::spawn_blocking_drop_stream;
use crate::executor::prelude::*;

/// Handle used to drive the subtask.
pub type SubtaskHandle = impl Future<Output = ()> + Send + 'static;

/// The thin wrapper for subtask-wrapped executor, containing a channel to receive the messages from
/// the subtask.
pub struct SubtaskRxExecutor {
    rx: mpsc::Receiver<MessageStreamItem>,
}

impl Execute for SubtaskRxExecutor {
    fn execute(self: Box<Self>) -> super::BoxedMessageStream {
        ReceiverStream::new(self.rx).boxed()
    }
}

/// Wrap an executor into a subtask and a thin receiver executor, connected by a channel with a
/// buffer size of 1.
///
/// Used when there're multiple stateful executors in an actor. These subtasks can be concurrently
/// executed to improve the I/O performance, while the computing resource can be still bounded to a
/// single thread.
pub fn wrap(input: Executor, actor_id: ActorId) -> (SubtaskHandle, SubtaskRxExecutor) {
    let (tx, rx) = mpsc::channel(1);
    let rx_executor = SubtaskRxExecutor { rx };

    let handle = async move {
        let mut input = input.execute();

        while let Some(item) = input.next().await {
            // Decide whether to stop the subtask. We explicitly do this instead of relying on the
            // termination of the input stream, because we don't want to exhaust the stream, which
            // causes the stream dropped in the scope of the current async task and blocks other
            // actors. See `spawn_blocking_drop_stream` for more details.
            let to_stop = match &item {
                Ok(Message::Barrier(barrier)) => barrier.is_stop(actor_id),
                Ok(_) => false,
                Err(_) => true,
            };

            // It's possible that the downstream itself yields an error (e.g. from remote input) and
            // finishes, so we may fail to send the message. In this case, we can simply ignore the
            // send error and exit as well. If the message itself is another error, log it.
            if let Err(SendError(item)) = tx.send(item).await {
                match item {
                    Ok(_) => tracing::error!("actor downstream subtask failed"),
                    Err(e) => tracing::error!(
                        error = %e.as_report(),
                        "after actor downstream subtask failed, another error occurs"
                    ),
                }
                break;
            }

            if to_stop {
                break;
            }
        }

        spawn_blocking_drop_stream(input).await;
    }
    .instrument_await("Subtask");

    (handle, rx_executor)
}

```

## High-Level Overview

This file (`subtask.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 88
- Total characters: 3409
- Identifiers found: 30

### Extracted Identifiers

The following 30 identifiers were extracted from this file:

- `ActorId`
- `AsReport`
- `Barrier`
- `BoxedMessageStream`
- `Err`
- `MessageStreamItem`
- `ReceiverStream`
- `RisingWave`
- `SendError`
- `Some`
- `SubtaskHandle`
- `SubtaskRxExecutor`
- `actor_id`
- `as_report`
- `boxed`
- `channel`
- `error`
- `execute`
- `instrument_await`
- `is_stop`
- `let`
- `new`
- `next`
- `rx_executor`
- `send`
- `spawn_blocking_drop_stream`
- `thiserror_ext`
- `to_stop`
- `tokio_stream`
- `wrap`

## Code Structure

### Functions/Methods (2 found)

- `execute()`
- `wrap()`

### Types/Classes (1 found)

- `SubtaskRxExecutor`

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

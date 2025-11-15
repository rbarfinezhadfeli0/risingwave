# Documentation: epoch_check.rs

## File Metadata
- **Path:** `src/stream/src/executor/wrapper/epoch_check.rs`
- **Type:** .rs
- **Size:** 5786 characters, 147 lines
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

use std::sync::Arc;

use futures::{StreamExt, pin_mut};
use futures_async_stream::try_stream;

use crate::executor::error::StreamExecutorError;
use crate::executor::{ExecutorInfo, Message, MessageStream};

/// Streams wrapped by `epoch_check` will check whether the first message received is a barrier, and
/// the epoch in the barriers are monotonically increasing.
#[try_stream(ok = Message, error = StreamExecutorError)]
pub async fn epoch_check(info: Arc<ExecutorInfo>, input: impl MessageStream) {
    // Epoch number recorded from last barrier message.
    let mut last_epoch = None;

    pin_mut!(input);
    while let Some(message) = input.next().await {
        let message = message?;

        if let Message::Barrier(b) = &message {
            let new_epoch = b.epoch.curr;
            let stale = last_epoch
                .map(|last_epoch| last_epoch > new_epoch)
                .unwrap_or(false);

            if stale {
                panic!(
                    "epoch check failed on {}: last epoch is {:?}, while the epoch of incoming barrier is {}.\nstale barrier: {:?}",
                    info.identity, last_epoch, new_epoch, b
                );
            }

            if let Some(last_epoch) = last_epoch
                && !b.is_with_stop_mutation()
            {
                assert_eq!(
                    b.epoch.prev, last_epoch,
                    "missing barrier: last barrier's epoch = {}, while current barrier prev={} curr={}",
                    last_epoch, b.epoch.prev, b.epoch.curr
                );
            }

            last_epoch = Some(new_epoch);
        } else if last_epoch.is_none() && !info.identity.contains("BatchQuery") {
            panic!(
                "epoch check failed on {}: the first message must be a barrier",
                info.identity
            )
        }

        yield message;
    }
}

#[cfg(test)]
mod tests {
    use assert_matches::assert_matches;
    use futures::pin_mut;
    use risingwave_common::array::StreamChunk;
    use risingwave_common::util::epoch::test_epoch;

    use super::*;
    use crate::executor::test_utils::MockSource;

    #[tokio::test]
    async fn test_epoch_ok() {
        let (mut tx, source) = MockSource::channel();
        let source = source.into_executor(Default::default(), vec![]);
        tx.push_barrier(test_epoch(1), false);
        tx.push_chunk(StreamChunk::default());
        tx.push_barrier(test_epoch(2), false);
        tx.push_barrier(test_epoch(3), false);
        tx.push_barrier(test_epoch(4), false);

        let checked = epoch_check(source.info().clone().into(), source.execute());
        pin_mut!(checked);

        assert_matches!(checked.next().await.unwrap().unwrap(), Message::Barrier(b) if b.epoch.curr == test_epoch(1));
        assert_matches!(checked.next().await.unwrap().unwrap(), Message::Chunk(_));
        assert_matches!(checked.next().await.unwrap().unwrap(), Message::Barrier(b) if b.epoch.curr == test_epoch(2));
        assert_matches!(checked.next().await.unwrap().unwrap(), Message::Barrier(b) if b.epoch.curr == test_epoch(3));
        assert_matches!(checked.next().await.unwrap().unwrap(), Message::Barrier(b) if b.epoch.curr == test_epoch(4));
    }

    #[should_panic]
    #[tokio::test]
    async fn test_epoch_bad() {
        let (mut tx, source) = MockSource::channel();
        let source = source.into_executor(Default::default(), vec![]);
        tx.push_barrier(test_epoch(100), false);
        tx.push_chunk(StreamChunk::default());
        tx.push_barrier(test_epoch(514), false);
        tx.push_barrier(test_epoch(514), false);
        tx.push_barrier(test_epoch(114), false);

        let checked = epoch_check(source.info().clone().into(), source.execute());
        pin_mut!(checked);

        assert_matches!(checked.next().await.unwrap().unwrap(), Message::Barrier(b) if b.epoch.curr == test_epoch(100));
        assert_matches!(checked.next().await.unwrap().unwrap(), Message::Chunk(_));
        assert_matches!(checked.next().await.unwrap().unwrap(), Message::Barrier(b) if b.epoch.curr == test_epoch(514));
        assert_matches!(checked.next().await.unwrap().unwrap(), Message::Barrier(b) if b.epoch.curr == test_epoch(514));

        checked.next().await.unwrap().unwrap(); // should panic
    }

    #[should_panic]
    #[tokio::test]
    async fn test_epoch_first_not_barrier() {
        let (mut tx, source) = MockSource::channel();
        let source = source.into_executor(Default::default(), vec![]);
        tx.push_chunk(StreamChunk::default());
        tx.push_barrier(test_epoch(114), false);

        let checked = epoch_check(source.info().clone().into(), source.execute());
        pin_mut!(checked);

        checked.next().await.unwrap().unwrap(); // should panic
    }

    #[tokio::test]
    async fn test_empty() {
        let (_, source) = MockSource::channel();
        let source = source
            .stop_on_finish(false)
            .into_executor(Default::default(), vec![]);
        let checked = epoch_check(source.info().clone().into(), source.execute());
        pin_mut!(checked);

        assert!(checked.next().await.transpose().unwrap().is_none());
    }
}

```

## High-Level Overview

This file (`epoch_check.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 147
- Total characters: 5786
- Identifiers found: 47

### Extracted Identifiers

The following 47 identifiers were extracted from this file:

- `Barrier`
- `BatchQuery`
- `Chunk`
- `ExecutorInfo`
- `MessageStream`
- `MockSource`
- `RisingWave`
- `Some`
- `StreamChunk`
- `StreamExecutorError`
- `StreamExt`
- `assert_eq`
- `assert_matches`
- `cfg`
- `channel`
- `clone`
- `contains`
- `default`
- `epoch_check`
- `execute`
- `futures_async_stream`
- `info`
- `into`
- `into_executor`
- `is_none`
- `is_with_stop_mutation`
- `last_epoch`
- `let`
- `map`
- `new_epoch`
- `next`
- `pin_mut`
- `push_barrier`
- `push_chunk`
- `risingwave_common`
- `should_panic`
- `stop_on_finish`
- `test_empty`
- `test_epoch`
- `test_epoch_bad`
- `test_epoch_first_not_barrier`
- `test_epoch_ok`
- `test_utils`
- `transpose`
- `try_stream`
- `unwrap`
- `unwrap_or`

## Code Structure

### Functions/Methods (5 found)

- `epoch_check()`
- `test_epoch_ok()`
- `test_epoch_bad()`
- `test_epoch_first_not_barrier()`
- `test_empty()`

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

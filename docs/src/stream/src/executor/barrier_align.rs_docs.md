# Documentation: barrier_align.rs

## File Metadata
- **Path:** `src/stream/src/executor/barrier_align.rs`
- **Type:** .rs
- **Size:** 9833 characters, 256 lines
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
use std::time::Instant;

use anyhow::Context;
use enum_as_inner::EnumAsInner;
use futures::StreamExt;
use futures::future::{Either, select};
use futures_async_stream::try_stream;
use risingwave_common::bail;

use super::error::StreamExecutorError;
use super::{Barrier, BoxedMessageStream, Message, StreamChunk, StreamExecutorResult, Watermark};
use crate::executor::monitor::StreamingMetrics;
use crate::task::{ActorId, FragmentId};

pub type AlignedMessageStreamItem = StreamExecutorResult<AlignedMessage>;
pub trait AlignedMessageStream = futures::Stream<Item = AlignedMessageStreamItem> + Send;

#[derive(Debug, EnumAsInner, PartialEq)]
pub enum AlignedMessage {
    Barrier(Barrier),
    WatermarkLeft(Watermark),
    WatermarkRight(Watermark),
    Left(StreamChunk),
    Right(StreamChunk),
}

#[try_stream(ok = AlignedMessage, error = StreamExecutorError)]
pub async fn barrier_align(
    mut left: BoxedMessageStream,
    mut right: BoxedMessageStream,
    actor_id: ActorId,
    fragment_id: FragmentId,
    metrics: Arc<StreamingMetrics>,
    executor_name: &str,
) {
    let actor_id = actor_id.to_string();
    let fragment_id = fragment_id.to_string();
    let left_barrier_align_duration = metrics.barrier_align_duration.with_guarded_label_values(&[
        actor_id.as_str(),
        fragment_id.as_str(),
        "left",
        executor_name,
    ]);
    let right_barrier_align_duration = metrics.barrier_align_duration.with_guarded_label_values(&[
        actor_id.as_str(),
        fragment_id.as_str(),
        "right",
        executor_name,
    ]);
    loop {
        let prefer_left: bool = rand::random();
        let select_result = if prefer_left {
            select(left.next(), right.next()).await
        } else {
            match select(right.next(), left.next()).await {
                Either::Left(x) => Either::Right(x),
                Either::Right(x) => Either::Left(x),
            }
        };
        match select_result {
            Either::Left((None, _)) => {
                // left stream end, passthrough right chunks
                while let Some(msg) = right.next().await {
                    match msg? {
                        Message::Watermark(watermark) => {
                            yield AlignedMessage::WatermarkRight(watermark)
                        }
                        Message::Chunk(chunk) => yield AlignedMessage::Right(chunk),
                        Message::Barrier(_) => {
                            bail!("right barrier received while left stream end");
                        }
                    }
                }
                break;
            }
            Either::Right((None, _)) => {
                // right stream end, passthrough left chunks
                while let Some(msg) = left.next().await {
                    match msg? {
                        Message::Watermark(watermark) => {
                            yield AlignedMessage::WatermarkLeft(watermark)
                        }
                        Message::Chunk(chunk) => yield AlignedMessage::Left(chunk),
                        Message::Barrier(_) => {
                            bail!("left barrier received while right stream end");
                        }
                    }
                }
                break;
            }
            Either::Left((Some(msg), _)) => match msg? {
                Message::Watermark(watermark) => yield AlignedMessage::WatermarkLeft(watermark),
                Message::Chunk(chunk) => yield AlignedMessage::Left(chunk),
                Message::Barrier(_) => loop {
                    let start_time = Instant::now();
                    // received left barrier, waiting for right barrier
                    match right
                        .next()
                        .await
                        .context("failed to poll right message, stream closed unexpectedly")??
                    {
                        Message::Watermark(watermark) => {
                            yield AlignedMessage::WatermarkRight(watermark)
                        }
                        Message::Chunk(chunk) => yield AlignedMessage::Right(chunk),
                        Message::Barrier(barrier) => {
                            yield AlignedMessage::Barrier(barrier);
                            right_barrier_align_duration
                                .inc_by(start_time.elapsed().as_nanos() as u64);
                            break;
                        }
                    }
                },
            },
            Either::Right((Some(msg), _)) => match msg? {
                Message::Watermark(watermark) => yield AlignedMessage::WatermarkRight(watermark),
                Message::Chunk(chunk) => yield AlignedMessage::Right(chunk),
                Message::Barrier(_) => loop {
                    let start_time = Instant::now();
                    // received right barrier, waiting for left barrier
                    match left
                        .next()
                        .await
                        .context("failed to poll left message, stream closed unexpectedly")??
                    {
                        Message::Watermark(watermark) => {
                            yield AlignedMessage::WatermarkLeft(watermark)
                        }
                        Message::Chunk(chunk) => yield AlignedMessage::Left(chunk),
                        Message::Barrier(barrier) => {
                            yield AlignedMessage::Barrier(barrier);
                            left_barrier_align_duration
                                .inc_by(start_time.elapsed().as_nanos() as u64);
                            break;
                        }
                    }
                },
            },
        }
    }
}

#[cfg(test)]
mod tests {
    use std::time::Duration;

    use async_stream::try_stream;
    use futures::{Stream, TryStreamExt};
    use risingwave_common::array::stream_chunk::StreamChunkTestExt;
    use risingwave_common::util::epoch::test_epoch;
    use tokio::time::sleep;

    use super::*;

    fn barrier_align_for_test(
        left: BoxedMessageStream,
        right: BoxedMessageStream,
    ) -> impl Stream<Item = Result<AlignedMessage, StreamExecutorError>> {
        barrier_align(
            left,
            right,
            0,
            0,
            Arc::new(StreamingMetrics::unused()),
            "dummy_executor",
        )
    }

    #[tokio::test]
    async fn test_barrier_align() {
        let left = try_stream! {
            yield Message::Chunk(StreamChunk::from_pretty("I\n + 1"));
            yield Message::Barrier(Barrier::new_test_barrier(test_epoch(1)));
            yield Message::Chunk(StreamChunk::from_pretty("I\n + 2"));
            yield Message::Barrier(Barrier::new_test_barrier(test_epoch(2)));
        }
        .boxed();
        let right = try_stream! {
            sleep(Duration::from_millis(1)).await;
            yield Message::Chunk(StreamChunk::from_pretty("I\n + 1"));
            yield Message::Barrier(Barrier::new_test_barrier(test_epoch(1)));
            yield Message::Barrier(Barrier::new_test_barrier(test_epoch(2)));
            yield Message::Chunk(StreamChunk::from_pretty("I\n + 3"));
        }
        .boxed();
        let output: Vec<_> = barrier_align_for_test(left, right)
            .try_collect()
            .await
            .unwrap();
        assert_eq!(
            output,
            vec![
                AlignedMessage::Left(StreamChunk::from_pretty("I\n + 1")),
                AlignedMessage::Right(StreamChunk::from_pretty("I\n + 1")),
                AlignedMessage::Barrier(Barrier::new_test_barrier(test_epoch(1))),
                AlignedMessage::Left(StreamChunk::from_pretty("I\n + 2")),
                AlignedMessage::Barrier(Barrier::new_test_barrier(2 * test_epoch(1))),
                AlignedMessage::Right(StreamChunk::from_pretty("I\n + 3")),
            ]
        );
    }

    #[tokio::test]
    #[should_panic]
    async fn left_barrier_right_end_1() {
        let left = try_stream! {
            sleep(Duration::from_millis(1)).await;
            yield Message::Chunk(StreamChunk::from_pretty("I\n + 1"));
            yield Message::Barrier(Barrier::new_test_barrier(test_epoch(1)));
        }
        .boxed();
        let right = try_stream! {
            yield Message::Chunk(StreamChunk::from_pretty("I\n + 1"));
        }
        .boxed();
        let _output: Vec<_> = barrier_align_for_test(left, right)
            .try_collect()
            .await
            .unwrap();
    }

    #[tokio::test]
    #[should_panic]
    async fn left_barrier_right_end_2() {
        let left = try_stream! {
            yield Message::Chunk(StreamChunk::from_pretty("I\n + 1"));
            yield Message::Barrier(Barrier::new_test_barrier(test_epoch(1)));
        }
        .boxed();
        let right = try_stream! {
            sleep(Duration::from_millis(1)).await;
            yield Message::Chunk(StreamChunk::from_pretty("I\n + 1"));
        }
        .boxed();
        let _output: Vec<_> = barrier_align_for_test(left, right)
            .try_collect()
            .await
            .unwrap();
    }
}

```

## High-Level Overview

This file (`barrier_align.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 256
- Total characters: 9833
- Identifiers found: 70

### Extracted Identifiers

The following 70 identifiers were extracted from this file:

- `ActorId`
- `AlignedMessage`
- `AlignedMessageStream`
- `AlignedMessageStreamItem`
- `Barrier`
- `BoxedMessageStream`
- `Chunk`
- `EnumAsInner`
- `FragmentId`
- `Left`
- `PartialEq`
- `Right`
- `RisingWave`
- `Some`
- `StreamChunk`
- `StreamChunkTestExt`
- `StreamExecutorError`
- `StreamExecutorResult`
- `StreamExt`
- `StreamingMetrics`
- `TryStreamExt`
- `Watermark`
- `WatermarkLeft`
- `WatermarkRight`
- `actor_id`
- `as_nanos`
- `as_str`
- `assert_eq`
- `async_stream`
- `barrier_align`
- `barrier_align_duration`
- `barrier_align_for_test`
- `boxed`
- `cfg`
- `context`
- `derive`
- `dummy_executor`
- `elapsed`
- `enum_as_inner`
- `executor_name`
- `fragment_id`
- `from_millis`
- `from_pretty`
- `futures_async_stream`
- `inc_by`
- `left_barrier_align_duration`
- `left_barrier_right_end_1`
- `left_barrier_right_end_2`
- `new`
- `new_test_barrier`

_(... and 20 more)_

## Code Structure

### Functions/Methods (5 found)

- `barrier_align()`
- `barrier_align_for_test()`
- `test_barrier_align()`
- `left_barrier_right_end_1()`
- `left_barrier_right_end_2()`

### Types/Classes (2 found)

- `AlignedMessageStream`
- `AlignedMessage`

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

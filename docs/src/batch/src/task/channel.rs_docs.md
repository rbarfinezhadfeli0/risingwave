# Documentation: channel.rs

## File Metadata
- **Path:** `src/batch/src/task/channel.rs`
- **Type:** .rs
- **Size:** 4741 characters, 117 lines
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

use risingwave_common::array::DataChunk;
use risingwave_pb::batch_plan::ExchangeInfo;
use risingwave_pb::batch_plan::exchange_info::DistributionMode as ShuffleDistributionMode;

use crate::error::{BatchError, Result, SharedResult};
use crate::task::broadcast_channel::{BroadcastReceiver, BroadcastSender, new_broadcast_channel};
use crate::task::consistent_hash_shuffle_channel::{
    ConsistentHashShuffleReceiver, ConsistentHashShuffleSender, new_consistent_shuffle_channel,
};
use crate::task::data_chunk_in_channel::DataChunkInChannel;
use crate::task::fifo_channel::{FifoReceiver, FifoSender, new_fifo_channel};
use crate::task::hash_shuffle_channel::{
    HashShuffleReceiver, HashShuffleSender, new_hash_shuffle_channel,
};

pub(super) trait ChanSender: Send {
    /// This function will block until there's enough resource to process the chunk.
    /// Currently, it will only be called from single thread.
    /// `None` is sent as a mark of the ending of channel.
    async fn send(&mut self, chunk: DataChunk) -> Result<()>;

    /// Close this data channel.
    ///
    /// If finished correctly, we should pass `None`, otherwise we should pass `BatchError`. In
    /// either case we should stop sending more data.
    async fn close(self, error: Option<Arc<BatchError>>) -> Result<()>;
}

#[derive(Debug, Clone)]
pub enum ChanSenderImpl {
    HashShuffle(HashShuffleSender),
    ConsistentHashShuffle(ConsistentHashShuffleSender),
    Fifo(FifoSender),
    Broadcast(BroadcastSender),
}

impl ChanSenderImpl {
    pub(super) async fn send(&mut self, chunk: DataChunk) -> Result<()> {
        match self {
            Self::HashShuffle(sender) => sender.send(chunk).await,
            Self::ConsistentHashShuffle(sender) => sender.send(chunk).await,
            Self::Fifo(sender) => sender.send(chunk).await,
            Self::Broadcast(sender) => sender.send(chunk).await,
        }
    }

    pub(super) async fn close(self, error: Option<Arc<BatchError>>) -> Result<()> {
        match self {
            Self::HashShuffle(sender) => sender.close(error).await,
            Self::ConsistentHashShuffle(sender) => sender.close(error).await,
            Self::Fifo(sender) => sender.close(error).await,
            Self::Broadcast(sender) => sender.close(error).await,
        }
    }
}

pub(super) trait ChanReceiver: Send {
    /// Returns `None` if there's no more data to read.
    /// Otherwise it will wait until there's data.
    async fn recv(&mut self) -> SharedResult<Option<DataChunkInChannel>>;
}

pub enum ChanReceiverImpl {
    HashShuffle(HashShuffleReceiver),
    ConsistentHashShuffle(ConsistentHashShuffleReceiver),
    Fifo(FifoReceiver),
    Broadcast(BroadcastReceiver),
}

impl ChanReceiverImpl {
    pub(super) async fn recv(&mut self) -> SharedResult<Option<DataChunkInChannel>> {
        match self {
            Self::HashShuffle(receiver) => receiver.recv().await,
            Self::ConsistentHashShuffle(receiver) => receiver.recv().await,
            Self::Broadcast(receiver) => receiver.recv().await,
            Self::Fifo(receiver) => receiver.recv().await,
        }
    }
}

/// Output-channel is a synchronous, bounded single-producer-multiple-consumer queue.
/// The producer is the local task executor, the consumer is
/// [`ExchangeService`](risingwave_pb::task_service::exchange_service_server::ExchangeService).
/// The implementation depends on the shuffling strategy.
pub fn create_output_channel(
    shuffle: &ExchangeInfo,
    output_channel_size: usize,
) -> Result<(ChanSenderImpl, Vec<ChanReceiverImpl>)> {
    match shuffle.get_mode()? {
        ShuffleDistributionMode::Single => Ok(new_fifo_channel(output_channel_size)),
        ShuffleDistributionMode::Hash => Ok(new_hash_shuffle_channel(shuffle, output_channel_size)),
        ShuffleDistributionMode::ConsistentHash => {
            Ok(new_consistent_shuffle_channel(shuffle, output_channel_size))
        }
        ShuffleDistributionMode::Broadcast => {
            Ok(new_broadcast_channel(shuffle, output_channel_size))
        }
        ShuffleDistributionMode::Unspecified => unreachable!(),
    }
}

```

## High-Level Overview

This file (`channel.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 117
- Total characters: 4741
- Identifiers found: 50

### Extracted Identifiers

The following 50 identifiers were extracted from this file:

- `BatchError`
- `Broadcast`
- `BroadcastReceiver`
- `BroadcastSender`
- `ChanReceiver`
- `ChanReceiverImpl`
- `ChanSender`
- `ChanSenderImpl`
- `ConsistentHash`
- `ConsistentHashShuffle`
- `ConsistentHashShuffleReceiver`
- `ConsistentHashShuffleSender`
- `DataChunk`
- `DataChunkInChannel`
- `DistributionMode`
- `ExchangeInfo`
- `ExchangeService`
- `Fifo`
- `FifoReceiver`
- `FifoSender`
- `HashShuffle`
- `HashShuffleReceiver`
- `HashShuffleSender`
- `RisingWave`
- `SharedResult`
- `ShuffleDistributionMode`
- `batch_plan`
- `broadcast_channel`
- `close`
- `consistent_hash_shuffle_channel`
- `create_output_channel`
- `data_chunk_in_channel`
- `derive`
- `exchange_info`
- `exchange_service_server`
- `fifo_channel`
- `get_mode`
- `hash_shuffle_channel`
- `new_broadcast_channel`
- `new_consistent_shuffle_channel`
- `new_fifo_channel`
- `new_hash_shuffle_channel`
- `output_channel_size`
- `pub`
- `recv`
- `risingwave_common`
- `risingwave_pb`
- `send`
- `task_service`
- `will`

## Code Structure

### Functions/Methods (7 found)

- `send()`
- `close()`
- `send()`
- `close()`
- `recv()`
- `recv()`
- `create_output_channel()`

### Types/Classes (4 found)

- `ChanSender`
- `ChanSenderImpl`
- `ChanReceiver`
- `ChanReceiverImpl`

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

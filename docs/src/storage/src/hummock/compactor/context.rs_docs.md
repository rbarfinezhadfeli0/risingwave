# Documentation: context.rs

## File Metadata
- **Path:** `src/storage/src/hummock/compactor/context.rs`
- **Type:** .rs
- **Size:** 3088 characters, 96 lines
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

use super::task_progress::TaskProgressManagerRef;
use crate::hummock::MemoryLimiter;
use crate::hummock::compactor::CompactionExecutor;
use crate::hummock::sstable_store::SstableStoreRef;
use crate::monitor::CompactorMetrics;
use crate::opts::StorageOpts;

pub type CompactionAwaitTreeRegRef = await_tree::Registry;

pub fn new_compaction_await_tree_reg_ref(config: await_tree::Config) -> CompactionAwaitTreeRegRef {
    await_tree::Registry::new(config)
}

pub mod await_tree_key {
    /// Await-tree key type for compaction tasks.
    #[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
    pub enum Compaction {
        CompactRunner { task_id: u64, split_index: usize },
        CompactSharedBuffer { id: usize },
        SpawnUploadTask { id: usize },
        MergingTask { id: usize },
    }

    pub use Compaction::*;
}

/// A `CompactorContext` describes the context of a compactor.
#[derive(Clone)]
pub struct CompactorContext {
    /// Storage options.
    pub storage_opts: Arc<StorageOpts>,

    /// Sstable store that manages the sstables.
    pub sstable_store: SstableStoreRef,

    /// Statistics.
    pub compactor_metrics: Arc<CompactorMetrics>,

    /// True if it is a memory compaction (from shared buffer).
    pub is_share_buffer_compact: bool,

    pub compaction_executor: Arc<CompactionExecutor>,

    pub memory_limiter: Arc<MemoryLimiter>,

    pub task_progress_manager: TaskProgressManagerRef,

    pub await_tree_reg: Option<CompactionAwaitTreeRegRef>,
}

impl CompactorContext {
    pub fn new_local_compact_context(
        storage_opts: Arc<StorageOpts>,
        sstable_store: SstableStoreRef,
        compactor_metrics: Arc<CompactorMetrics>,
        await_tree_reg: Option<CompactionAwaitTreeRegRef>,
    ) -> Self {
        let compaction_executor = if storage_opts.share_buffer_compaction_worker_threads_number == 0
        {
            Arc::new(CompactionExecutor::new(None))
        } else {
            Arc::new(CompactionExecutor::new(Some(
                storage_opts.share_buffer_compaction_worker_threads_number as usize,
            )))
        };

        // not limit memory for local compact
        Self {
            storage_opts,
            sstable_store,
            compactor_metrics,
            is_share_buffer_compact: true,
            compaction_executor,
            memory_limiter: MemoryLimiter::unlimit(),
            task_progress_manager: Default::default(),
            await_tree_reg,
        }
    }
}

```

## High-Level Overview

This file (`context.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 96
- Total characters: 3088
- Identifiers found: 38

### Extracted Identifiers

The following 38 identifiers were extracted from this file:

- `CompactRunner`
- `CompactSharedBuffer`
- `Compaction`
- `CompactionAwaitTreeRegRef`
- `CompactionExecutor`
- `CompactorContext`
- `CompactorMetrics`
- `MemoryLimiter`
- `MergingTask`
- `PartialEq`
- `RisingWave`
- `Some`
- `SpawnUploadTask`
- `SstableStoreRef`
- `StorageOpts`
- `TaskProgressManagerRef`
- `await_tree`
- `await_tree_key`
- `await_tree_reg`
- `compaction`
- `compaction_executor`
- `compactor_metrics`
- `default`
- `derive`
- `for`
- `is_share_buffer_compact`
- `memory_limiter`
- `new`
- `new_compaction_await_tree_reg_ref`
- `new_local_compact_context`
- `share_buffer_compaction_worker_threads_number`
- `split_index`
- `sstable_store`
- `storage_opts`
- `task_id`
- `task_progress`
- `task_progress_manager`
- `unlimit`

## Code Structure

### Functions/Methods (2 found)

- `new_compaction_await_tree_reg_ref()`
- `new_local_compact_context()`

### Types/Classes (2 found)

- `Compaction`
- `CompactorContext`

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

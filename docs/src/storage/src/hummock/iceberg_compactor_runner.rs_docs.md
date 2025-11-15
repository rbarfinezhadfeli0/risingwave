# Documentation: iceberg_compactor_runner.rs

## File Metadata
- **Path:** `src/storage/src/hummock/iceberg_compactor_runner.rs`
- **Type:** .rs
- **Size:** 4731 characters, 123 lines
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

use std::collections::BTreeMap;
use std::sync::Arc;

use bergloom_core::CompactionConfig;
use bergloom_core::compaction::{Compaction, CompactionType};
use iceberg::{Catalog, TableIdent};
use risingwave_connector::sink::iceberg::IcebergConfig;
use risingwave_pb::iceberg_compaction::IcebergCompactionTask;
use thiserror_ext::AsReport;
use tokio::sync::oneshot::Receiver;

use super::HummockResult;
use crate::hummock::HummockError;

const MAX_SIZE_PER_PARTITION: u32 = 1024 * 1024 * 1024; // 1GB

pub struct IcebergCompactorRunner {
    pub task_id: u64,
    pub catalog: Arc<dyn Catalog>,
    pub table_ident: TableIdent,
}

impl IcebergCompactorRunner {
    pub async fn new(iceberg_compaction_task: IcebergCompactionTask) -> HummockResult<Self> {
        let IcebergCompactionTask { task_id, props } = iceberg_compaction_task;
        let config = IcebergConfig::from_btreemap(BTreeMap::from_iter(props.into_iter()))
            .map_err(|e| HummockError::compaction_executor(e.as_report()))?;
        let catalog = config
            .create_catalog()
            .await
            .map_err(|e| HummockError::compaction_executor(e.as_report()))?;
        let table_ident = config
            .full_table_name()
            .map_err(|e| HummockError::compaction_executor(e.as_report()))?;
        Ok(Self {
            task_id,
            catalog,
            table_ident,
        })
    }

    pub async fn calculate_task_parallelism(&self) -> HummockResult<u32> {
        let table = self
            .catalog
            .load_table(&self.table_ident)
            .await
            .map_err(|e| HummockError::compaction_executor(e.as_report()))?;
        let manifest_list = table
            .metadata()
            .current_snapshot()
            .ok_or_else(|| HummockError::compaction_executor("Don't find current_snapshot"))?
            .load_manifest_list(table.file_io(), table.metadata())
            .await
            .map_err(|e| HummockError::compaction_executor(e.as_report()))?;

        let mut all_data_file_size: u32 = 0;
        for manifest_file in manifest_list.entries() {
            let manifest = manifest_file
                .load_manifest(table.file_io())
                .await
                .map_err(|e| HummockError::compaction_executor(e.as_report()))?;
            let (entry, _) = manifest.into_parts();
            for i in entry {
                match i.content_type() {
                    iceberg::spec::DataContentType::Data => {
                        all_data_file_size += i.data_file().file_size_in_bytes() as u32;
                    }
                    iceberg::spec::DataContentType::EqualityDeletes => {}
                    iceberg::spec::DataContentType::PositionDeletes => {}
                }
            }
        }

        Ok(all_data_file_size.div_ceil(MAX_SIZE_PER_PARTITION))
    }

    pub async fn compact_iceberg(self, shutdown_rx: Receiver<()>, parallelism: usize) {
        // Todo:  consider target_file_size
        let compact = async move {
            let compaction_config = Arc::new(CompactionConfig {
                batch_parallelism: Some(parallelism),
                target_partitions: Some(parallelism),
                data_file_prefix: None,
            });
            let compaction = Compaction::new(compaction_config, self.catalog);
            compaction
                .compact(CompactionType::Full(self.table_ident))
                .await
                .map_err(|e| HummockError::compaction_executor(e.as_report()))?;
            Ok::<(), HummockError>(())
        };
        tokio::select! {
            _ = shutdown_rx => {
                tracing::info!("Iceberg compaction task {} cancelled", self.task_id);
            }
            result = compact => {
                if let Err(e) = result {
                    tracing::warn!(
                        error = %e.as_report(),
                        "Compaction task {} failed with error",
                        self.task_id,
                    );
                }
            }
        }
        tracing::info!("Iceberg compaction task {} finished", self.task_id);
    }
}

```

## High-Level Overview

This file (`iceberg_compactor_runner.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 123
- Total characters: 4731
- Identifiers found: 59

### Extracted Identifiers

The following 59 identifiers were extracted from this file:

- `AsReport`
- `CompactionConfig`
- `CompactionType`
- `DataContentType`
- `EqualityDeletes`
- `Err`
- `Full`
- `HummockError`
- `HummockResult`
- `IcebergCompactionTask`
- `IcebergCompactorRunner`
- `IcebergConfig`
- `PositionDeletes`
- `RisingWave`
- `Some`
- `TableIdent`
- `all_data_file_size`
- `as_report`
- `batch_parallelism`
- `bergloom_core`
- `calculate_task_parallelism`
- `compact`
- `compact_iceberg`
- `compaction_config`
- `compaction_executor`
- `content_type`
- `create_catalog`
- `current_snapshot`
- `data_file`
- `data_file_prefix`
- `div_ceil`
- `entries`
- `file_io`
- `file_size_in_bytes`
- `from_btreemap`
- `from_iter`
- `full_table_name`
- `iceberg_compaction`
- `iceberg_compaction_task`
- `into_iter`
- `into_parts`
- `let`
- `load_manifest`
- `load_manifest_list`
- `load_table`
- `manifest_file`
- `manifest_list`
- `map_err`
- `metadata`
- `new`

_(... and 9 more)_

## Code Structure

### Functions/Methods (3 found)

- `new()`
- `calculate_task_parallelism()`
- `compact_iceberg()`

### Types/Classes (1 found)

- `IcebergCompactorRunner`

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

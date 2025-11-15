# Documentation: scan.rs

## File Metadata
- **Path:** `src/ctl/src/cmd_impl/table/scan.rs`
- **Type:** .rs
- **Size:** 4758 characters, 152 lines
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

use anyhow::{Result, anyhow};
use futures::{StreamExt, pin_mut};
use risingwave_common::bitmap::Bitmap;
use risingwave_frontend::TableCatalog;
use risingwave_hummock_sdk::HummockReadEpoch;
use risingwave_rpc_client::MetaClient;
use risingwave_storage::StateStore;
use risingwave_storage::hummock::HummockStorage;
use risingwave_storage::monitor::MonitoredStateStore;
use risingwave_storage::store::PrefetchOptions;
use risingwave_storage::table::TableDistribution;
use risingwave_storage::table::batch_table::BatchTable;
use risingwave_stream::common::table::state_table::StateTable;

use crate::CtlContext;
use crate::common::HummockServiceOpts;

pub async fn get_table_catalog(meta: MetaClient, mv_name: String) -> Result<TableCatalog> {
    let mvs = meta.risectl_list_state_tables().await?;
    let mv = mvs
        .iter()
        .find(|x| x.name == mv_name)
        .ok_or_else(|| anyhow!("mv not found"))?
        .clone();
    Ok(TableCatalog::from(&mv))
}

pub async fn get_table_catalog_by_id(meta: MetaClient, table_id: u32) -> Result<TableCatalog> {
    let mvs = meta.risectl_list_state_tables().await?;
    let mv = mvs
        .iter()
        .find(|x| x.id == table_id)
        .ok_or_else(|| anyhow!("mv not found"))?
        .clone();
    Ok(TableCatalog::from(&mv))
}

pub fn print_table_catalog(table: &TableCatalog) {
    println!("{:#?}", table);
}

// TODO: shall we work on `TableDesc` instead?
pub async fn make_state_table<S: StateStore>(hummock: S, table: &TableCatalog) -> StateTable<S> {
    StateTable::from_table_catalog(
        &table.to_internal_table_prost(),
        hummock,
        Some(
            // scan all vnodes
            TableDistribution::all(table.distribution_key().to_vec(), table.vnode_count())
                .vnodes()
                .clone(),
        ),
    )
    .await
}

// TODO: shall we work on `TableDesc` instead?
pub fn make_storage_table<S: StateStore>(
    hummock: S,
    table: &TableCatalog,
) -> Result<BatchTable<S>> {
    let output_columns_ids = table
        .columns()
        .iter()
        .map(|x| x.column_desc.column_id)
        .collect();
    Ok(BatchTable::new_partial(
        hummock,
        output_columns_ids,
        Some(Bitmap::ones(table.vnode_count()).into()),
        &table.table_desc().try_to_protobuf()?,
    ))
}

pub async fn scan(
    context: &CtlContext,
    mv_name: String,
    data_dir: Option<String>,
    use_new_object_prefix_strategy: bool,
) -> Result<()> {
    let meta_client = context.meta_client().await?;
    let hummock = context
        .hummock_store(HummockServiceOpts::from_env(
            data_dir,
            use_new_object_prefix_strategy,
        )?)
        .await?;
    let table = get_table_catalog(meta_client, mv_name).await?;
    do_scan(table, hummock).await
}

pub async fn scan_id(
    context: &CtlContext,
    table_id: u32,
    data_dir: Option<String>,
    use_new_object_prefix_strategy: bool,
) -> Result<()> {
    let meta_client = context.meta_client().await?;
    let hummock = context
        .hummock_store(HummockServiceOpts::from_env(
            data_dir,
            use_new_object_prefix_strategy,
        )?)
        .await?;
    let table = get_table_catalog_by_id(meta_client, table_id).await?;
    do_scan(table, hummock).await
}

async fn do_scan(table: TableCatalog, hummock: MonitoredStateStore<HummockStorage>) -> Result<()> {
    print_table_catalog(&table);

    println!("Rows:");
    let read_epoch = hummock
        .inner()
        .get_pinned_version()
        .table_committed_epoch(table.id);
    let Some(read_epoch) = read_epoch else {
        println!(
            "table {} with id {} not exist in the latest version",
            table.name, table.id
        );
        return Ok(());
    };
    let storage_table = make_storage_table(hummock, &table)?;
    let stream = storage_table
        .batch_iter(
            HummockReadEpoch::Committed(read_epoch),
            true,
            PrefetchOptions::prefetch_for_large_range_scan(),
        )
        .await?;
    pin_mut!(stream);
    while let Some(item) = stream.next().await {
        println!("{:?}", item?);
    }
    Ok(())
}

```

## High-Level Overview

This file (`scan.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 152
- Total characters: 4758
- Identifiers found: 73

### Extracted Identifiers

The following 73 identifiers were extracted from this file:

- `BatchTable`
- `Committed`
- `CtlContext`
- `HummockReadEpoch`
- `HummockServiceOpts`
- `HummockStorage`
- `MetaClient`
- `MonitoredStateStore`
- `PrefetchOptions`
- `RisingWave`
- `Some`
- `StateStore`
- `StateTable`
- `StreamExt`
- `TableCatalog`
- `TableDesc`
- `TableDistribution`
- `all`
- `batch_iter`
- `batch_table`
- `clone`
- `collect`
- `column_desc`
- `column_id`
- `columns`
- `data_dir`
- `distribution_key`
- `do_scan`
- `find`
- `from`
- `from_env`
- `from_table_catalog`
- `get_pinned_version`
- `get_table_catalog`
- `get_table_catalog_by_id`
- `hummock_store`
- `inner`
- `into`
- `iter`
- `make_state_table`
- `make_storage_table`
- `map`
- `meta_client`
- `mv_name`
- `new_partial`
- `next`
- `ok_or_else`
- `ones`
- `output_columns_ids`
- `pin_mut`

_(... and 23 more)_

## Code Structure

### Functions/Methods (8 found)

- `get_table_catalog()`
- `get_table_catalog_by_id()`
- `print_table_catalog()`
- `make_state_table()`
- `make_storage_table()`
- `scan()`
- `scan_id()`
- `do_scan()`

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

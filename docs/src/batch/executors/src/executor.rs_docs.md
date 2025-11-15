# Documentation: executor.rs

## File Metadata
- **Path:** `src/batch/executors/src/executor.rs`
- **Type:** .rs
- **Size:** 4059 characters, 125 lines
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

pub use risingwave_batch::executor::*;

pub mod aggregation;
mod azblob_file_scan;
mod delete;
mod expand;
mod filter;
mod gcs_file_scan;
mod generic_exchange;
mod group_top_n;
mod hash_agg;
mod hop_window;
mod iceberg_scan;
mod insert;
mod join;
mod limit;
mod log_row_seq_scan;
mod max_one_row;
mod merge_sort;
mod merge_sort_exchange;
mod mysql_query;
mod order_by;
mod postgres_query;
mod project;
mod project_set;
mod row_seq_scan;
mod s3_file_scan;
mod sort_agg;
mod sort_over_window;
mod source;
mod sys_row_seq_scan;
mod table_function;
pub mod test_utils;
mod top_n;
mod union;
mod update;
mod utils;
mod values;

use azblob_file_scan::AzblobFileScanExecutorBuilder;
pub use delete::*;
pub use expand::*;
pub use filter::*;
use gcs_file_scan::GcsFileScanExecutorBuilder;
pub use generic_exchange::*;
pub use group_top_n::*;
pub use hash_agg::*;
pub use hop_window::*;
pub use iceberg_scan::*;
pub use insert::*;
pub use join::*;
pub use limit::*;
pub use max_one_row::*;
pub use merge_sort::*;
pub use merge_sort_exchange::*;
pub use mysql_query::*;
pub use order_by::*;
pub use postgres_query::*;
pub use project::*;
pub use project_set::*;
pub use row_seq_scan::*;
use s3_file_scan::FileScanExecutorBuilder;
pub use sort_agg::*;
pub use sort_over_window::SortOverWindowExecutor;
pub use source::*;
use sys_row_seq_scan::SysRowSeqScanExecutorBuilder;
pub use table_function::*;
pub use top_n::TopNExecutor;
pub use union::*;
pub use update::*;
pub use utils::*;
pub use values::*;

use self::log_row_seq_scan::LogStoreRowSeqScanExecutorBuilder;

register_executor!(RowSeqScan, RowSeqScanExecutorBuilder);
register_executor!(Insert, InsertExecutor);
register_executor!(Delete, DeleteExecutor);
register_executor!(Exchange, GenericExchangeExecutorBuilder);
register_executor!(Update, UpdateExecutor);
register_executor!(Filter, FilterExecutor);
register_executor!(Project, ProjectExecutor);
register_executor!(SortAgg, SortAggExecutor);
register_executor!(Sort, SortExecutor);
register_executor!(TopN, TopNExecutor);
register_executor!(GroupTopN, GroupTopNExecutorBuilder);
register_executor!(Limit, LimitExecutor);
register_executor!(Values, ValuesExecutor);
register_executor!(NestedLoopJoin, NestedLoopJoinExecutor);
register_executor!(HashJoin, HashJoinExecutor<()>);
register_executor!(HashAgg, HashAggExecutorBuilder);
register_executor!(MergeSortExchange, MergeSortExchangeExecutorBuilder);
register_executor!(TableFunction, TableFunctionExecutorBuilder);
register_executor!(HopWindow, HopWindowExecutor);
register_executor!(SysRowSeqScan, SysRowSeqScanExecutorBuilder);
register_executor!(Expand, ExpandExecutor);
register_executor!(LocalLookupJoin, LocalLookupJoinExecutorBuilder);
register_executor!(DistributedLookupJoin, DistributedLookupJoinExecutorBuilder);
register_executor!(ProjectSet, ProjectSetExecutor);
register_executor!(Union, UnionExecutor);
register_executor!(Source, SourceExecutor);
register_executor!(SortOverWindow, SortOverWindowExecutor);
register_executor!(MaxOneRow, MaxOneRowExecutor);
register_executor!(FileScan, FileScanExecutorBuilder);
register_executor!(GcsFileScan, GcsFileScanExecutorBuilder);
register_executor!(AzblobFileScan, AzblobFileScanExecutorBuilder);
register_executor!(IcebergScan, IcebergScanExecutorBuilder);
register_executor!(PostgresQuery, PostgresQueryExecutorBuilder);
register_executor!(MysqlQuery, MySqlQueryExecutorBuilder);
register_executor!(LogRowSeqScan, LogStoreRowSeqScanExecutorBuilder);

```

## High-Level Overview

This file (`executor.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 125
- Total characters: 4059
- Identifiers found: 79

### Extracted Identifiers

The following 79 identifiers were extracted from this file:

- `AzblobFileScan`
- `AzblobFileScanExecutorBuilder`
- `DeleteExecutor`
- `DistributedLookupJoin`
- `DistributedLookupJoinExecutorBuilder`
- `ExpandExecutor`
- `FileScan`
- `FileScanExecutorBuilder`
- `FilterExecutor`
- `GcsFileScan`
- `GcsFileScanExecutorBuilder`
- `GenericExchangeExecutorBuilder`
- `HashAgg`
- `HashAggExecutorBuilder`
- `HashJoin`
- `HashJoinExecutor`
- `HopWindow`
- `HopWindowExecutor`
- `IcebergScan`
- `IcebergScanExecutorBuilder`
- `InsertExecutor`
- `LimitExecutor`
- `LocalLookupJoin`
- `LocalLookupJoinExecutorBuilder`
- `LogRowSeqScan`
- `LogStoreRowSeqScanExecutorBuilder`
- `MaxOneRow`
- `MaxOneRowExecutor`
- `MergeSortExchange`
- `MergeSortExchangeExecutorBuilder`
- `MySqlQueryExecutorBuilder`
- `MysqlQuery`
- `NestedLoopJoin`
- `NestedLoopJoinExecutor`
- `PostgresQuery`
- `PostgresQueryExecutorBuilder`
- `ProjectExecutor`
- `ProjectSet`
- `ProjectSetExecutor`
- `RisingWave`
- `RowSeqScan`
- `RowSeqScanExecutorBuilder`
- `SortAgg`
- `SortAggExecutor`
- `SortExecutor`
- `SortOverWindow`
- `SortOverWindowExecutor`
- `SourceExecutor`
- `SysRowSeqScan`
- `SysRowSeqScanExecutorBuilder`

_(... and 29 more)_

## Code Structure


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

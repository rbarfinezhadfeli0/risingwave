# Documentation: m20240630_131430_remove_parallel_unit.rs

## File Metadata
- **Path:** `src/meta/model/migration/src/m20240630_131430_remove_parallel_unit.rs`
- **Type:** .rs
- **Size:** 4672 characters, 166 lines
- **Language:** RS

## Original Source

```rs
use sea_orm_migration::prelude::*;
use serde::{Deserialize, Serialize};

use crate::sea_orm::{FromJsonQueryResult, FromQueryResult, Statement};
use crate::utils::ColumnDefExt;

#[derive(DeriveMigrationName)]
pub struct Migration;

#[async_trait::async_trait]
impl MigrationTrait for Migration {
    async fn up(&self, manager: &SchemaManager) -> Result<(), DbErr> {
        manager
            .alter_table(
                Table::alter()
                    .table(WorkerProperty::Table)
                    .add_column(ColumnDef::new(WorkerProperty::Parallelism).integer())
                    .to_owned(),
            )
            .await?;

        set_worker_parallelism(manager).await?;

        manager
            .alter_table(
                Table::alter()
                    .table(WorkerProperty::Table)
                    .drop_column(WorkerProperty::ParallelUnitIds)
                    .to_owned(),
            )
            .await?;

        manager
            .alter_table(
                Table::alter()
                    .table(Fragment::Table)
                    .drop_column(Fragment::VnodeMapping)
                    .to_owned(),
            )
            .await?;

        manager
            .alter_table(
                Table::alter()
                    .table(Actor::Table)
                    .drop_column(Actor::ParallelUnitId)
                    .to_owned(),
            )
            .await
    }

    async fn down(&self, manager: &SchemaManager) -> Result<(), DbErr> {
        manager
            .alter_table(
                Table::alter()
                    .table(WorkerProperty::Table)
                    .drop_column(WorkerProperty::Parallelism)
                    .to_owned(),
            )
            .await?;

        manager
            .alter_table(
                Table::alter()
                    .table(WorkerProperty::Table)
                    .add_column(
                        ColumnDef::new(WorkerProperty::ParallelUnitIds)
                            .json_binary()
                            .not_null(),
                    )
                    .to_owned(),
            )
            .await?;

        manager
            .alter_table(
                Table::alter()
                    .table(Fragment::Table)
                    .add_column(
                        ColumnDef::new(Fragment::VnodeMapping)
                            .rw_binary(manager)
                            .not_null(),
                    )
                    .to_owned(),
            )
            .await?;

        manager
            .alter_table(
                Table::alter()
                    .table(Actor::Table)
                    .add_column(ColumnDef::new(Actor::ParallelUnitId).integer().not_null())
                    .to_owned(),
            )
            .await
    }
}

// Set worker parallelism based on the number of parallel unit ids
async fn set_worker_parallelism(manager: &SchemaManager<'_>) -> Result<(), DbErr> {
    let connection = manager.get_connection();

    let database_backend = connection.get_database_backend();

    let (sql, values) = Query::select()
        .columns([
            (WorkerProperty::Table, WorkerProperty::WorkerId),
            (WorkerProperty::Table, WorkerProperty::ParallelUnitIds),
        ])
        .from(WorkerProperty::Table)
        .to_owned()
        .build_any(&*database_backend.get_query_builder());

    let stmt = Statement::from_sql_and_values(database_backend, sql, values);

    for WorkerPropertyParallelUnitIds {
        worker_id,
        parallel_unit_ids,
    } in WorkerPropertyParallelUnitIds::find_by_statement(stmt)
        .all(connection)
        .await?
    {
        manager
            .exec_stmt(
                Query::update()
                    .table(WorkerProperty::Table)
                    .value(
                        WorkerProperty::Parallelism,
                        Expr::value(parallel_unit_ids.0.len() as i32),
                    )
                    .and_where(Expr::col(WorkerProperty::WorkerId).eq(worker_id))
                    .to_owned(),
            )
            .await?;
    }
    Ok(())
}
#[derive(Clone, Debug, PartialEq, FromJsonQueryResult, Serialize, Deserialize, Default)]
pub struct I32Array(pub Vec<i32>);

#[derive(Debug, FromQueryResult)]
pub struct WorkerPropertyParallelUnitIds {
    worker_id: i32,
    parallel_unit_ids: I32Array,
}

#[derive(DeriveIden)]
enum WorkerProperty {
    Table,
    WorkerId,
    Parallelism,
    ParallelUnitIds,
}

#[derive(DeriveIden)]
enum Fragment {
    Table,
    VnodeMapping,
}

#[derive(DeriveIden)]
enum Actor {
    Table,
    ParallelUnitId,
}

```

## High-Level Overview

This file (`m20240630_131430_remove_parallel_unit.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 166
- Total characters: 4672
- Identifiers found: 57

### Extracted Identifiers

The following 57 identifiers were extracted from this file:

- `Actor`
- `ColumnDef`
- `ColumnDefExt`
- `DbErr`
- `DeriveIden`
- `DeriveMigrationName`
- `Fragment`
- `FromJsonQueryResult`
- `FromQueryResult`
- `I32Array`
- `Migration`
- `MigrationTrait`
- `ParallelUnitId`
- `ParallelUnitIds`
- `PartialEq`
- `SchemaManager`
- `VnodeMapping`
- `WorkerId`
- `WorkerProperty`
- `WorkerPropertyParallelUnitIds`
- `add_column`
- `all`
- `alter`
- `alter_table`
- `and_where`
- `async_trait`
- `build_any`
- `col`
- `columns`
- `database_backend`
- `derive`
- `down`
- `drop_column`
- `exec_stmt`
- `find_by_statement`
- `from`
- `from_sql_and_values`
- `get_connection`
- `get_database_backend`
- `get_query_builder`
- `integer`
- `json_binary`
- `len`
- `let`
- `new`
- `not_null`
- `parallel_unit_ids`
- `rw_binary`
- `sea_orm`
- `sea_orm_migration`

_(... and 7 more)_

## Code Structure

### Functions/Methods (3 found)

- `up()`
- `down()`
- `set_worker_parallelism()`

### Types/Classes (6 found)

- `Migration`
- `I32Array`
- `WorkerPropertyParallelUnitIds`
- `WorkerProperty`
- `Fragment`
- `Actor`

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

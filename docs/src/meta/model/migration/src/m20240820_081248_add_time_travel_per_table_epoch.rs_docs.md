# Documentation: m20240820_081248_add_time_travel_per_table_epoch.rs

## File Metadata
- **Path:** `src/meta/model/migration/src/m20240820_081248_add_time_travel_per_table_epoch.rs`
- **Type:** .rs
- **Size:** 7825 characters, 198 lines
- **Language:** RS

## Original Source

```rs
use sea_orm_migration::prelude::*;

#[derive(DeriveMigrationName)]
pub struct Migration;

const TABLE_NAME: &str = "hummock_epoch_to_version";

#[async_trait::async_trait]
impl MigrationTrait for Migration {
    async fn up(&self, manager: &SchemaManager) -> Result<(), DbErr> {
        // modify PK
        match manager.get_database_backend() {
            sea_orm::DatabaseBackend::MySql => {
                manager
                    .alter_table(
                        Table::alter()
                            .table(HummockEpochToVersion::Table)
                            .add_column(
                                ColumnDef::new(HummockEpochToVersion::TableId).big_integer(),
                            )
                            .to_owned(),
                    )
                    .await?;
                manager
                    .get_connection()
                    .execute(sea_orm::Statement::from_string(
                        sea_orm::DatabaseBackend::MySql,
                        format!("ALTER TABLE {TABLE_NAME} DROP PRIMARY KEY, ADD PRIMARY KEY (epoch, table_id)"),
                    ))
                    .await?;
            }
            sea_orm::DatabaseBackend::Postgres => {
                manager
                    .alter_table(
                        Table::alter()
                            .table(HummockEpochToVersion::Table)
                            .add_column(
                                ColumnDef::new(HummockEpochToVersion::TableId).big_integer(),
                            )
                            .to_owned(),
                    )
                    .await?;
                manager
                    .get_connection()
                    .execute(sea_orm::Statement::from_string(
                        sea_orm::DatabaseBackend::Postgres,
                        format!("ALTER TABLE {TABLE_NAME} DROP CONSTRAINT {TABLE_NAME}_pkey"),
                    ))
                    .await?;
                manager
                    .get_connection()
                    .execute(sea_orm::Statement::from_string(
                        sea_orm::DatabaseBackend::Postgres,
                        format!("ALTER TABLE {TABLE_NAME} ADD PRIMARY KEY (epoch, table_id)"),
                    ))
                    .await?;
            }
            sea_orm::DatabaseBackend::Sqlite => {
                // sqlite is not for prod usage, so recreating the table is fine.
                manager
                    .drop_table(
                        sea_orm_migration::prelude::Table::drop()
                            .table(HummockEpochToVersion::Table)
                            .if_exists()
                            .cascade()
                            .to_owned(),
                    )
                    .await?;

                manager
                    .create_table(
                        Table::create()
                            .table(HummockEpochToVersion::Table)
                            .if_not_exists()
                            .col(
                                ColumnDef::new(HummockEpochToVersion::Epoch)
                                    .big_integer()
                                    .not_null(),
                            )
                            .col(
                                ColumnDef::new(HummockEpochToVersion::TableId)
                                    .big_integer()
                                    .not_null(),
                            )
                            .col(
                                ColumnDef::new(HummockEpochToVersion::VersionId)
                                    .big_integer()
                                    .not_null(),
                            )
                            .primary_key(
                                Index::create()
                                    .col(HummockEpochToVersion::Epoch)
                                    .col(HummockEpochToVersion::TableId),
                            )
                            .to_owned(),
                    )
                    .await?;
            }
        }
        Ok(())
    }

    async fn down(&self, manager: &SchemaManager) -> Result<(), DbErr> {
        // The downgrade for MySql and Postgres may not work due to PK confliction.
        match manager.get_database_backend() {
            sea_orm::DatabaseBackend::MySql => {
                manager
                    .get_connection()
                    .execute(sea_orm::Statement::from_string(
                        sea_orm::DatabaseBackend::MySql,
                        format!("ALTER TABLE {TABLE_NAME} DROP PRIMARY KEY"),
                    ))
                    .await?;
                manager
                    .alter_table(
                        Table::alter()
                            .table(HummockEpochToVersion::Table)
                            .drop_column(HummockEpochToVersion::TableId)
                            .to_owned(),
                    )
                    .await?;
                manager
                    .get_connection()
                    .execute(sea_orm::Statement::from_string(
                        sea_orm::DatabaseBackend::MySql,
                        format!("ALTER TABLE {TABLE_NAME} ADD PRIMARY KEY (epoch)"),
                    ))
                    .await?;
            }
            sea_orm::DatabaseBackend::Postgres => {
                manager
                    .get_connection()
                    .execute(sea_orm::Statement::from_string(
                        sea_orm::DatabaseBackend::Postgres,
                        format!("ALTER TABLE {TABLE_NAME} DROP CONSTRAINT {TABLE_NAME}_pkey"),
                    ))
                    .await?;
                manager
                    .alter_table(
                        Table::alter()
                            .table(HummockEpochToVersion::Table)
                            .drop_column(HummockEpochToVersion::TableId)
                            .to_owned(),
                    )
                    .await?;
                manager
                    .get_connection()
                    .execute(sea_orm::Statement::from_string(
                        sea_orm::DatabaseBackend::Postgres,
                        format!("ALTER TABLE {TABLE_NAME} ADD PRIMARY KEY (epoch)"),
                    ))
                    .await?;
            }
            sea_orm::DatabaseBackend::Sqlite => {
                manager
                    .drop_table(
                        sea_orm_migration::prelude::Table::drop()
                            .table(HummockEpochToVersion::Table)
                            .if_exists()
                            .cascade()
                            .to_owned(),
                    )
                    .await?;

                manager
                    .create_table(
                        Table::create()
                            .table(HummockEpochToVersion::Table)
                            .if_not_exists()
                            .col(
                                ColumnDef::new(HummockEpochToVersion::Epoch)
                                    .big_integer()
                                    .not_null()
                                    .primary_key(),
                            )
                            .col(
                                ColumnDef::new(HummockEpochToVersion::VersionId)
                                    .big_integer()
                                    .not_null(),
                            )
                            .to_owned(),
                    )
                    .await?;
            }
        }

        Ok(())
    }
}

#[derive(DeriveIden)]
enum HummockEpochToVersion {
    Table,
    Epoch,
    TableId,
    VersionId,
}

```

## High-Level Overview

This file (`m20240820_081248_add_time_travel_per_table_epoch.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 198
- Total characters: 7825
- Identifiers found: 42

### Extracted Identifiers

The following 42 identifiers were extracted from this file:

- `ColumnDef`
- `DatabaseBackend`
- `DbErr`
- `DeriveIden`
- `DeriveMigrationName`
- `HummockEpochToVersion`
- `KEY`
- `Migration`
- `MigrationTrait`
- `MySql`
- `SchemaManager`
- `TableId`
- `VersionId`
- `add_column`
- `alter`
- `alter_table`
- `async_trait`
- `big_integer`
- `cascade`
- `col`
- `create`
- `create_table`
- `derive`
- `down`
- `drop`
- `drop_column`
- `drop_table`
- `execute`
- `from_string`
- `get_connection`
- `get_database_backend`
- `hummock_epoch_to_version`
- `if_exists`
- `if_not_exists`
- `new`
- `not_null`
- `primary_key`
- `sea_orm`
- `sea_orm_migration`
- `table`
- `table_id`
- `to_owned`

## Code Structure

### Functions/Methods (2 found)

- `up()`
- `down()`

### Types/Classes (2 found)

- `Migration`
- `HummockEpochToVersion`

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

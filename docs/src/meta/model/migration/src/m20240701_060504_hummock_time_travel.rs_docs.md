# Documentation: m20240701_060504_hummock_time_travel.rs

## File Metadata
- **Path:** `src/meta/model/migration/src/m20240701_060504_hummock_time_travel.rs`
- **Type:** .rs
- **Size:** 3961 characters, 140 lines
- **Language:** RS

## Original Source

```rs
use sea_orm_migration::prelude::*;

use crate::drop_tables;
use crate::utils::ColumnDefExt;

#[derive(DeriveMigrationName)]
pub struct Migration;

#[async_trait::async_trait]
impl MigrationTrait for Migration {
    async fn up(&self, manager: &SchemaManager) -> Result<(), DbErr> {
        manager
            .create_table(
                Table::create()
                    .table(HummockSstableInfo::Table)
                    .if_not_exists()
                    .col(
                        ColumnDef::new(HummockSstableInfo::SstId)
                            .big_integer()
                            .not_null()
                            .primary_key(),
                    )
                    .col(
                        ColumnDef::new(HummockSstableInfo::ObjectId)
                            .big_integer()
                            .not_null(),
                    )
                    .col(
                        ColumnDef::new(HummockSstableInfo::SstableInfo)
                            .rw_binary(manager)
                            .null(),
                    )
                    .to_owned(),
            )
            .await?;

        manager
            .create_table(
                Table::create()
                    .table(HummockTimeTravelVersion::Table)
                    .if_not_exists()
                    .col(
                        ColumnDef::new(HummockTimeTravelVersion::VersionId)
                            .big_integer()
                            .not_null()
                            .primary_key(),
                    )
                    .col(
                        ColumnDef::new(HummockTimeTravelVersion::Version)
                            .rw_binary(manager)
                            .null(),
                    )
                    .to_owned(),
            )
            .await?;

        manager
            .create_table(
                Table::create()
                    .table(HummockTimeTravelDelta::Table)
                    .if_not_exists()
                    .col(
                        ColumnDef::new(HummockTimeTravelDelta::VersionId)
                            .big_integer()
                            .not_null()
                            .primary_key(),
                    )
                    .col(
                        ColumnDef::new(HummockTimeTravelDelta::VersionDelta)
                            .rw_binary(manager)
                            .null(),
                    )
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

        Ok(())
    }

    async fn down(&self, manager: &SchemaManager) -> Result<(), DbErr> {
        drop_tables!(
            manager,
            HummockSstableInfo,
            HummockTimeTravelVersion,
            HummockTimeTravelDelta,
            HummockEpochToVersion
        );
        Ok(())
    }
}

#[derive(DeriveIden)]
pub(crate) enum HummockSstableInfo {
    Table,
    SstId,
    ObjectId,
    SstableInfo,
}

#[derive(DeriveIden)]
enum HummockTimeTravelVersion {
    Table,
    VersionId,
    Version,
}

#[derive(DeriveIden)]
enum HummockTimeTravelDelta {
    Table,
    VersionId,
    VersionDelta,
}

#[derive(DeriveIden)]
enum HummockEpochToVersion {
    Table,
    Epoch,
    VersionId,
}

```

## High-Level Overview

This file (`m20240701_060504_hummock_time_travel.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 140
- Total characters: 3961
- Identifiers found: 35

### Extracted Identifiers

The following 35 identifiers were extracted from this file:

- `ColumnDef`
- `ColumnDefExt`
- `DbErr`
- `DeriveIden`
- `DeriveMigrationName`
- `HummockEpochToVersion`
- `HummockSstableInfo`
- `HummockTimeTravelDelta`
- `HummockTimeTravelVersion`
- `Migration`
- `MigrationTrait`
- `ObjectId`
- `SchemaManager`
- `SstId`
- `SstableInfo`
- `VersionDelta`
- `VersionId`
- `async_trait`
- `big_integer`
- `col`
- `create`
- `create_table`
- `derive`
- `down`
- `drop_tables`
- `if_not_exists`
- `new`
- `not_null`
- `null`
- `primary_key`
- `pub`
- `rw_binary`
- `sea_orm_migration`
- `table`
- `to_owned`

## Code Structure

### Functions/Methods (2 found)

- `up()`
- `down()`

### Types/Classes (5 found)

- `Migration`
- `HummockSstableInfo`
- `HummockTimeTravelVersion`
- `HummockTimeTravelDelta`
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

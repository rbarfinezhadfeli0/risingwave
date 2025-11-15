# Documentation: m20240506_112555_subscription_partial_ckpt.rs

## File Metadata
- **Path:** `src/meta/model/migration/src/m20240506_112555_subscription_partial_ckpt.rs`
- **Type:** .rs
- **Size:** 5129 characters, 142 lines
- **Language:** RS

## Original Source

```rs
use sea_orm_migration::prelude::{Table as MigrationTable, *};

use crate::drop_tables;
use crate::utils::ColumnDefExt;

#[derive(DeriveMigrationName)]
pub struct Migration;

#[async_trait::async_trait]
impl MigrationTrait for Migration {
    async fn up(&self, manager: &SchemaManager) -> Result<(), DbErr> {
        // drop tables cascade.
        drop_tables!(manager, Subscription);
        manager
            .create_table(
                MigrationTable::create()
                    .table(Subscription::Table)
                    .col(
                        ColumnDef::new(Subscription::SubscriptionId)
                            .integer()
                            .primary_key(),
                    )
                    .col(ColumnDef::new(Subscription::Name).string().not_null())
                    .col(
                        ColumnDef::new(Subscription::Definition)
                            .rw_long_text(manager)
                            .not_null(),
                    )
                    .col(
                        ColumnDef::new(Subscription::RetentionSeconds)
                            .string()
                            .big_integer(),
                    )
                    .col(
                        ColumnDef::new(Subscription::SubscriptionState)
                            .string()
                            .integer(),
                    )
                    .col(
                        ColumnDef::new(Subscription::DependentTableId)
                            .integer()
                            .not_null(),
                    )
                    .foreign_key(
                        &mut ForeignKey::create()
                            .name("FK_subscription_object_id")
                            .from(Subscription::Table, Subscription::SubscriptionId)
                            .to(
                                crate::m20230908_072257_init::Object::Table,
                                crate::m20230908_072257_init::Object::Oid,
                            )
                            .on_delete(ForeignKeyAction::Cascade)
                            .to_owned(),
                    )
                    .to_owned(),
            )
            .await?;
        Ok(())
    }

    async fn down(&self, manager: &SchemaManager) -> Result<(), DbErr> {
        // drop tables cascade.
        drop_tables!(manager, Subscription);
        manager
            .create_table(
                MigrationTable::create()
                    .table(Subscription::Table)
                    .col(
                        ColumnDef::new(Subscription::SubscriptionId)
                            .integer()
                            .primary_key(),
                    )
                    .col(ColumnDef::new(Subscription::Name).string().not_null())
                    .col(
                        ColumnDef::new(Subscription::Definition)
                            .rw_long_text(manager)
                            .not_null(),
                    )
                    .col(
                        ColumnDef::new(Subscription::Columns)
                            .rw_binary(manager)
                            .not_null(),
                    )
                    .col(
                        ColumnDef::new(Subscription::PlanPk)
                            .rw_binary(manager)
                            .not_null(),
                    )
                    .col(
                        ColumnDef::new(Subscription::DistributionKey)
                            .json_binary()
                            .not_null(),
                    )
                    .col(
                        ColumnDef::new(Subscription::Properties)
                            .json_binary()
                            .not_null(),
                    )
                    .col(
                        ColumnDef::new(Subscription::SubscriptionFromName)
                            .string()
                            .not_null(),
                    )
                    .col(ColumnDef::new(Subscription::SubscriptionInternalTableName).string())
                    .foreign_key(
                        &mut ForeignKey::create()
                            .name("FK_subscription_object_id")
                            .from(Subscription::Table, Subscription::SubscriptionId)
                            .to(
                                crate::m20230908_072257_init::Object::Table,
                                crate::m20230908_072257_init::Object::Oid,
                            )
                            .on_delete(ForeignKeyAction::Cascade)
                            .to_owned(),
                    )
                    .to_owned(),
            )
            .await?;
        Ok(())
    }
}

#[derive(DeriveIden)]
enum Subscription {
    Table,
    // common
    SubscriptionId,
    Name,
    Definition,
    // before
    Columns,
    PlanPk,
    DistributionKey,
    Properties,
    SubscriptionFromName,
    SubscriptionInternalTableName,
    // after
    RetentionSeconds,
    SubscriptionState,
    DependentTableId,
}

```

## High-Level Overview

This file (`m20240506_112555_subscription_partial_ckpt.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 142
- Total characters: 5129
- Identifiers found: 43

### Extracted Identifiers

The following 43 identifiers were extracted from this file:

- `ColumnDef`
- `ColumnDefExt`
- `DbErr`
- `DependentTableId`
- `DeriveIden`
- `DeriveMigrationName`
- `DistributionKey`
- `ForeignKey`
- `ForeignKeyAction`
- `Migration`
- `MigrationTable`
- `MigrationTrait`
- `PlanPk`
- `RetentionSeconds`
- `SchemaManager`
- `Subscription`
- `SubscriptionFromName`
- `SubscriptionId`
- `SubscriptionInternalTableName`
- `SubscriptionState`
- `async_trait`
- `big_integer`
- `col`
- `create`
- `create_table`
- `derive`
- `down`
- `drop_tables`
- `foreign_key`
- `from`
- `integer`
- `json_binary`
- `name`
- `new`
- `not_null`
- `on_delete`
- `primary_key`
- `rw_binary`
- `rw_long_text`
- `sea_orm_migration`
- `string`
- `table`
- `to_owned`

## Code Structure

### Functions/Methods (2 found)

- `up()`
- `down()`

### Types/Classes (2 found)

- `Migration`
- `Subscription`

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

# Documentation: m20250106_072104_fragment_relation.rs

## File Metadata
- **Path:** `src/meta/model/migration/src/m20250106_072104_fragment_relation.rs`
- **Type:** .rs
- **Size:** 6379 characters, 198 lines
- **Language:** RS

## Original Source

```rs
use sea_orm::{FromJsonQueryResult, FromQueryResult, Statement};
use sea_orm_migration::prelude::*;
use serde::{Deserialize, Serialize};

use crate::drop_tables;

#[derive(DeriveMigrationName)]
pub struct Migration;

#[async_trait::async_trait]
impl MigrationTrait for Migration {
    async fn up(&self, manager: &SchemaManager) -> Result<(), DbErr> {
        manager
            .create_table(
                Table::create()
                    .table(FragmentRelation::Table)
                    .col(
                        ColumnDef::new(FragmentRelation::SourceFragmentId)
                            .integer()
                            .not_null(),
                    )
                    .col(
                        ColumnDef::new(FragmentRelation::TargetFragmentId)
                            .integer()
                            .not_null(),
                    )
                    .col(
                        ColumnDef::new(FragmentRelation::DispatcherType)
                            .string()
                            .not_null(),
                    )
                    .col(
                        ColumnDef::new(FragmentRelation::DistKeyIndices)
                            .json_binary()
                            .not_null(),
                    )
                    .col(
                        ColumnDef::new(FragmentRelation::OutputIndices)
                            .json_binary()
                            .not_null(),
                    )
                    .primary_key(
                        Index::create()
                            .col(FragmentRelation::SourceFragmentId)
                            .col(FragmentRelation::TargetFragmentId),
                    )
                    .foreign_key(
                        &mut ForeignKey::create()
                            .name("FK_fragment_relation_source_oid")
                            .from(FragmentRelation::Table, FragmentRelation::SourceFragmentId)
                            .to(Fragment::Table, Fragment::FragmentId)
                            .on_delete(ForeignKeyAction::Cascade)
                            .to_owned(),
                    )
                    .foreign_key(
                        &mut ForeignKey::create()
                            .name("FK_fragment_relation_target_oid")
                            .from(FragmentRelation::Table, FragmentRelation::TargetFragmentId)
                            .to(Fragment::Table, Fragment::FragmentId)
                            .on_delete(ForeignKeyAction::Cascade)
                            .to_owned(),
                    )
                    .to_owned(),
            )
            .await?;

        fulfill_fragment_relation(manager).await?;

        Ok(())
    }

    async fn down(&self, manager: &SchemaManager) -> Result<(), DbErr> {
        drop_tables!(manager, FragmentRelation);
        Ok(())
    }
}

// Fulfill the FragmentRelation table with data from the Actor and ActorDispatcher tables
async fn fulfill_fragment_relation(manager: &SchemaManager<'_>) -> Result<(), DbErr> {
    let connection = manager.get_connection();

    let database_backend = connection.get_database_backend();

    let (sql, values) = Query::select()
        // as sqlite does not support `distinct on` yet, we have to use `distinct` here
        .distinct()
        .expr_as(
            Expr::col((Actor::Table, Actor::FragmentId)),
            FragmentRelation::SourceFragmentId,
        )
        .expr_as(
            Expr::col((ActorDispatcher::Table, ActorDispatcher::DispatcherId)),
            FragmentRelation::TargetFragmentId,
        )
        .columns([
            (ActorDispatcher::Table, ActorDispatcher::DispatcherType),
            (ActorDispatcher::Table, ActorDispatcher::DistKeyIndices),
            (ActorDispatcher::Table, ActorDispatcher::OutputIndices),
        ])
        .from(Actor::Table)
        .join(
            JoinType::InnerJoin,
            ActorDispatcher::Table,
            Expr::col((Actor::Table, Actor::ActorId))
                .equals((ActorDispatcher::Table, ActorDispatcher::ActorId)),
        )
        .to_owned()
        .build_any(&*database_backend.get_query_builder());

    let rows = connection
        .query_all(Statement::from_sql_and_values(
            database_backend,
            sql,
            values,
        ))
        .await?;

    for row in rows {
        let FragmentRelationEntity {
            source_fragment_id,
            target_fragment_id,
            dispatcher_type,
            dist_key_indices,
            output_indices,
        } = FragmentRelationEntity::from_query_result(&row, "")?;

        manager
            .exec_stmt(
                Query::insert()
                    .into_table(FragmentRelation::Table)
                    .columns([
                        FragmentRelation::SourceFragmentId,
                        FragmentRelation::TargetFragmentId,
                        FragmentRelation::DispatcherType,
                        FragmentRelation::DistKeyIndices,
                        FragmentRelation::OutputIndices,
                    ])
                    .values_panic([
                        source_fragment_id.into(),
                        target_fragment_id.into(),
                        dispatcher_type.into(),
                        dist_key_indices.into(),
                        output_indices.into(),
                    ])
                    .to_owned(),
            )
            .await?;
    }

    Ok(())
}

#[derive(Clone, Debug, PartialEq, FromJsonQueryResult, Serialize, Deserialize, Default)]
pub struct I32Array(pub Vec<i32>);

#[derive(Debug, FromQueryResult)]
#[sea_orm(entity = "FragmentRelation")]
pub struct FragmentRelationEntity {
    source_fragment_id: i32,
    target_fragment_id: i32,
    dispatcher_type: String,
    dist_key_indices: I32Array,
    output_indices: I32Array,
}

#[derive(DeriveIden)]
enum FragmentRelation {
    Table,
    SourceFragmentId,
    TargetFragmentId,
    DispatcherType,
    DistKeyIndices,
    OutputIndices,
}

#[derive(DeriveIden)]
enum Fragment {
    Table,
    FragmentId,
}

#[derive(DeriveIden)]
enum Actor {
    Table,
    ActorId,
    FragmentId,
}

#[derive(DeriveIden)]
enum ActorDispatcher {
    Table,
    ActorId,
    DispatcherType,
    DistKeyIndices,
    OutputIndices,
    DispatcherId,
}

```

## High-Level Overview

This file (`m20250106_072104_fragment_relation.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 198
- Total characters: 6379
- Identifiers found: 75

### Extracted Identifiers

The following 75 identifiers were extracted from this file:

- `Actor`
- `ActorDispatcher`
- `ActorId`
- `ColumnDef`
- `DbErr`
- `DeriveIden`
- `DeriveMigrationName`
- `DispatcherId`
- `DispatcherType`
- `DistKeyIndices`
- `ForeignKey`
- `ForeignKeyAction`
- `Fragment`
- `FragmentId`
- `FragmentRelation`
- `FragmentRelationEntity`
- `FromJsonQueryResult`
- `FromQueryResult`
- `I32Array`
- `InnerJoin`
- `JoinType`
- `Migration`
- `MigrationTrait`
- `OutputIndices`
- `PartialEq`
- `SchemaManager`
- `SourceFragmentId`
- `TargetFragmentId`
- `async_trait`
- `build_any`
- `col`
- `columns`
- `create`
- `create_table`
- `database_backend`
- `derive`
- `dispatcher_type`
- `dist_key_indices`
- `distinct`
- `down`
- `drop_tables`
- `equals`
- `exec_stmt`
- `expr_as`
- `foreign_key`
- `from`
- `from_query_result`
- `from_sql_and_values`
- `fulfill_fragment_relation`
- `get_connection`

_(... and 25 more)_

## Code Structure

### Functions/Methods (3 found)

- `up()`
- `down()`
- `fulfill_fragment_relation()`

### Types/Classes (7 found)

- `Migration`
- `I32Array`
- `FragmentRelationEntity`
- `FragmentRelation`
- `Fragment`
- `Actor`
- `ActorDispatcher`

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

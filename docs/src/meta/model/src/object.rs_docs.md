# Documentation: object.rs

## File Metadata
- **Path:** `src/meta/model/src/object.rs`
- **Type:** .rs
- **Size:** 6106 characters, 227 lines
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

use sea_orm::entity::prelude::*;
use serde::{Deserialize, Serialize};

use crate::{DatabaseId, ObjectId, SchemaId, UserId};

#[derive(Clone, Debug, PartialEq, Eq, Copy, EnumIter, DeriveActiveEnum, Serialize, Deserialize)]
#[sea_orm(rs_type = "String", db_type = "string(None)")]
pub enum ObjectType {
    #[sea_orm(string_value = "DATABASE")]
    Database,
    #[sea_orm(string_value = "SCHEMA")]
    Schema,
    #[sea_orm(string_value = "TABLE")]
    Table,
    #[sea_orm(string_value = "SOURCE")]
    Source,
    #[sea_orm(string_value = "SINK")]
    Sink,
    #[sea_orm(string_value = "VIEW")]
    View,
    #[sea_orm(string_value = "INDEX")]
    Index,
    #[sea_orm(string_value = "FUNCTION")]
    Function,
    #[sea_orm(string_value = "CONNECTION")]
    Connection,
    #[sea_orm(string_value = "SUBSCRIPTION")]
    Subscription,
    #[sea_orm(string_value = "SECRET")]
    Secret,
}

impl ObjectType {
    pub fn as_str(&self) -> &'static str {
        match self {
            ObjectType::Database => "database",
            ObjectType::Schema => "schema",
            ObjectType::Table => "table",
            ObjectType::Source => "source",
            ObjectType::Sink => "sink",
            ObjectType::View => "view",
            ObjectType::Index => "index",
            ObjectType::Function => "function",
            ObjectType::Connection => "connection",
            ObjectType::Subscription => "subscription",
            ObjectType::Secret => "secret",
        }
    }
}

#[derive(Clone, Debug, PartialEq, DeriveEntityModel, Eq, Serialize, Deserialize)]
#[sea_orm(table_name = "object")]
pub struct Model {
    #[sea_orm(primary_key)]
    pub oid: ObjectId,
    pub obj_type: ObjectType,
    pub owner_id: UserId,
    pub schema_id: Option<SchemaId>,
    pub database_id: Option<DatabaseId>,
    pub initialized_at: DateTime,
    pub created_at: DateTime,
    pub initialized_at_cluster_version: Option<String>,
    pub created_at_cluster_version: Option<String>,
}

#[derive(Copy, Clone, Debug, EnumIter, DeriveRelation)]
pub enum Relation {
    #[sea_orm(has_many = "super::connection::Entity")]
    Connection,
    #[sea_orm(has_many = "super::database::Entity")]
    Database,
    #[sea_orm(has_many = "super::fragment::Entity")]
    Fragment,
    #[sea_orm(has_many = "super::function::Entity")]
    Function,
    #[sea_orm(has_many = "super::index::Entity")]
    Index,
    #[sea_orm(
        belongs_to = "Entity",
        from = "Column::DatabaseId",
        to = "Column::Oid",
        on_update = "NoAction",
        on_delete = "Cascade"
    )]
    SelfRef2,
    #[sea_orm(
        belongs_to = "Entity",
        from = "Column::SchemaId",
        to = "Column::Oid",
        on_update = "NoAction",
        on_delete = "Cascade"
    )]
    SelfRef1,
    #[sea_orm(
        belongs_to = "super::database::Entity",
        from = "Column::DatabaseId",
        to = "super::database::Column::DatabaseId",
        on_update = "NoAction",
        on_delete = "NoAction"
    )]
    Database2,
    #[sea_orm(has_many = "super::schema::Entity")]
    Schema,
    #[sea_orm(has_many = "super::sink::Entity")]
    Sink,
    #[sea_orm(has_many = "super::subscription::Entity")]
    Subscription,
    #[sea_orm(has_many = "super::source::Entity")]
    Source,
    #[sea_orm(has_many = "super::table::Entity")]
    Table,
    #[sea_orm(has_many = "super::streaming_job::Entity")]
    StreamingJob,
    #[sea_orm(
        belongs_to = "super::user::Entity",
        from = "Column::OwnerId",
        to = "super::user::Column::UserId",
        on_update = "NoAction",
        on_delete = "Cascade"
    )]
    User,
    #[sea_orm(has_many = "super::user_privilege::Entity")]
    UserPrivilege,
    #[sea_orm(has_many = "super::view::Entity")]
    View,
}

impl Related<super::connection::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::Connection.def()
    }
}

impl Related<super::database::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::Database.def()
    }
}

impl Related<super::fragment::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::Fragment.def()
    }
}

impl Related<super::function::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::Function.def()
    }
}

impl Related<super::index::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::Index.def()
    }
}

impl Related<super::schema::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::Schema.def()
    }
}

impl Related<super::sink::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::Sink.def()
    }
}

impl Related<super::subscription::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::Subscription.def()
    }
}

impl Related<super::source::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::Source.def()
    }
}

impl Related<super::table::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::Table.def()
    }
}

impl Related<super::streaming_job::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::StreamingJob.def()
    }
}

impl Related<super::user::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::User.def()
    }
}

impl Related<super::user_privilege::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::UserPrivilege.def()
    }
}

impl Related<super::view::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::View.def()
    }
}

impl ActiveModelBehavior for ActiveModel {}

```

## High-Level Overview

This file (`object.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 227
- Total characters: 6106
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `ActiveModel`
- `ActiveModelBehavior`
- `DatabaseId`
- `DateTime`
- `DeriveActiveEnum`
- `DeriveEntityModel`
- `DeriveRelation`
- `EnumIter`
- `Model`
- `NoAction`
- `ObjectId`
- `ObjectType`
- `OwnerId`
- `PartialEq`
- `Relation`
- `RelationDef`
- `RisingWave`
- `SchemaId`
- `StreamingJob`
- `UserId`
- `UserPrivilege`
- `as_str`
- `belongs_to`
- `created_at`
- `created_at_cluster_version`
- `database_id`
- `db_type`
- `def`
- `derive`
- `has_many`
- `initialized_at`
- `initialized_at_cluster_version`
- `obj_type`
- `on_delete`
- `on_update`
- `owner_id`
- `primary_key`
- `rs_type`
- `schema_id`
- `sea_orm`
- `streaming_job`
- `string`
- `string_value`
- `table_name`
- `user_privilege`

## Code Structure

### Functions/Methods (15 found)

- `as_str()`
- `to()`
- `to()`
- `to()`
- `to()`
- `to()`
- `to()`
- `to()`
- `to()`
- `to()`
- `to()`
- `to()`
- `to()`
- `to()`
- `to()`

### Types/Classes (3 found)

- `ObjectType`
- `Model`
- `Relation`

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

# Documentation: fragment.rs

## File Metadata
- **Path:** `src/meta/model/src/fragment.rs`
- **Type:** .rs
- **Size:** 3029 characters, 93 lines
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

use risingwave_pb::meta::table_fragments::fragment::PbFragmentDistributionType;
use sea_orm::entity::prelude::*;
use serde::{Deserialize, Serialize};

use crate::{FragmentId, I32Array, ObjectId, StreamNode};

#[derive(Clone, Debug, PartialEq, DeriveEntityModel, Eq, Serialize, Deserialize)]
#[sea_orm(table_name = "fragment")]
pub struct Model {
    #[sea_orm(primary_key)]
    pub fragment_id: FragmentId,
    pub job_id: ObjectId,
    pub fragment_type_mask: i32,
    pub distribution_type: DistributionType,
    /// Note: the `StreamNode` is different from the final plan node used by actors.
    /// Specifically, `Merge` nodes' `upstream_actor_id` will be filled. (See `compose_fragment`)
    pub stream_node: StreamNode,
    pub state_table_ids: I32Array,
    #[deprecated]
    pub upstream_fragment_id: I32Array,
    pub vnode_count: i32,
}

#[derive(Copy, Clone, Debug, PartialEq, Eq, EnumIter, DeriveActiveEnum, Serialize, Deserialize)]
#[sea_orm(rs_type = "String", db_type = "string(None)")]
pub enum DistributionType {
    #[sea_orm(string_value = "SINGLE")]
    Single,
    #[sea_orm(string_value = "HASH")]
    Hash,
}

impl From<DistributionType> for PbFragmentDistributionType {
    fn from(val: DistributionType) -> Self {
        match val {
            DistributionType::Single => PbFragmentDistributionType::Single,
            DistributionType::Hash => PbFragmentDistributionType::Hash,
        }
    }
}

impl From<PbFragmentDistributionType> for DistributionType {
    fn from(val: PbFragmentDistributionType) -> Self {
        match val {
            PbFragmentDistributionType::Unspecified => unreachable!(),
            PbFragmentDistributionType::Single => DistributionType::Single,
            PbFragmentDistributionType::Hash => DistributionType::Hash,
        }
    }
}

#[derive(Copy, Clone, Debug, EnumIter, DeriveRelation)]
pub enum Relation {
    #[sea_orm(has_many = "super::actor::Entity")]
    Actor,
    #[sea_orm(
        belongs_to = "super::object::Entity",
        from = "Column::JobId",
        to = "super::object::Column::Oid",
        on_update = "NoAction",
        on_delete = "Cascade"
    )]
    Object,
}

impl Related<super::actor::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::Actor.def()
    }
}

impl Related<super::object::Entity> for Entity {
    fn to() -> RelationDef {
        Relation::Object.def()
    }
}

impl ActiveModelBehavior for ActiveModel {}

```

## High-Level Overview

This file (`fragment.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 93
- Total characters: 3029
- Identifiers found: 44

### Extracted Identifiers

The following 44 identifiers were extracted from this file:

- `ActiveModel`
- `ActiveModelBehavior`
- `DeriveActiveEnum`
- `DeriveEntityModel`
- `DeriveRelation`
- `DistributionType`
- `EnumIter`
- `FragmentId`
- `JobId`
- `Model`
- `NoAction`
- `ObjectId`
- `PartialEq`
- `PbFragmentDistributionType`
- `Relation`
- `RelationDef`
- `RisingWave`
- `StreamNode`
- `belongs_to`
- `compose_fragment`
- `db_type`
- `def`
- `derive`
- `distribution_type`
- `fragment_id`
- `fragment_type_mask`
- `from`
- `has_many`
- `job_id`
- `on_delete`
- `on_update`
- `primary_key`
- `risingwave_pb`
- `rs_type`
- `sea_orm`
- `state_table_ids`
- `stream_node`
- `string`
- `string_value`
- `table_fragments`
- `table_name`
- `upstream_actor_id`
- `upstream_fragment_id`
- `vnode_count`

## Code Structure

### Functions/Methods (4 found)

- `from()`
- `from()`
- `to()`
- `to()`

### Types/Classes (3 found)

- `Model`
- `DistributionType`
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

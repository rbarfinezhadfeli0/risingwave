# Documentation: mod.rs

## File Metadata
- **Path:** `src/stream/src/executor/join/mod.rs`
- **Type:** .rs
- **Size:** 5884 characters, 169 lines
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

use risingwave_expr::bail;
use risingwave_pb::plan_common::{AsOfJoinDesc, AsOfJoinInequalityType};

use crate::error::StreamResult;

pub mod builder;
pub mod hash_join;
pub mod join_row_set;
pub mod row;

pub(crate) type JoinOpPrimitive = bool;

#[allow(non_snake_case, non_upper_case_globals)]
pub(crate) mod JoinOp {
    use super::JoinOpPrimitive;

    pub const Insert: JoinOpPrimitive = true;
    pub const Delete: JoinOpPrimitive = false;
}

/// The `JoinType` and `SideType` are to mimic a enum, because currently
/// enum is not supported in const generic.
// TODO: Use enum to replace this once [feature(adt_const_params)](https://github.com/rust-lang/rust/issues/95174) get completed.
pub type JoinTypePrimitive = u8;

#[allow(non_snake_case, non_upper_case_globals)]
pub mod JoinType {
    use super::JoinTypePrimitive;
    pub const Inner: JoinTypePrimitive = 0;
    pub const LeftOuter: JoinTypePrimitive = 1;
    pub const RightOuter: JoinTypePrimitive = 2;
    pub const FullOuter: JoinTypePrimitive = 3;
    pub const LeftSemi: JoinTypePrimitive = 4;
    pub const LeftAnti: JoinTypePrimitive = 5;
    pub const RightSemi: JoinTypePrimitive = 6;
    pub const RightAnti: JoinTypePrimitive = 7;
}

pub type AsOfJoinTypePrimitive = u8;

#[allow(non_snake_case, non_upper_case_globals)]
pub mod AsOfJoinType {
    use super::AsOfJoinTypePrimitive;
    pub const Inner: AsOfJoinTypePrimitive = 0;
    pub const LeftOuter: AsOfJoinTypePrimitive = 1;
}

pub type SideTypePrimitive = u8;
#[allow(non_snake_case, non_upper_case_globals)]
pub mod SideType {
    use super::SideTypePrimitive;
    pub const Left: SideTypePrimitive = 0;
    pub const Right: SideTypePrimitive = 1;
}

pub enum AsOfInequalityType {
    Le,
    Lt,
    Ge,
    Gt,
}

pub struct AsOfDesc {
    pub left_idx: usize,
    pub right_idx: usize,
    pub inequality_type: AsOfInequalityType,
}

impl AsOfDesc {
    pub fn from_protobuf(desc_proto: &AsOfJoinDesc) -> StreamResult<Self> {
        let typ = match desc_proto.inequality_type() {
            AsOfJoinInequalityType::AsOfInequalityTypeLt => AsOfInequalityType::Lt,
            AsOfJoinInequalityType::AsOfInequalityTypeLe => AsOfInequalityType::Le,
            AsOfJoinInequalityType::AsOfInequalityTypeGt => AsOfInequalityType::Gt,
            AsOfJoinInequalityType::AsOfInequalityTypeGe => AsOfInequalityType::Ge,
            AsOfJoinInequalityType::AsOfInequalityTypeUnspecified => {
                bail!("unspecified AsOf join inequality type")
            }
        };
        Ok(Self {
            left_idx: desc_proto.left_idx as usize,
            right_idx: desc_proto.right_idx as usize,
            inequality_type: typ,
        })
    }
}

pub const fn is_outer_side(join_type: JoinTypePrimitive, side_type: SideTypePrimitive) -> bool {
    join_type == JoinType::FullOuter
        || (join_type == JoinType::LeftOuter && side_type == SideType::Left)
        || (join_type == JoinType::RightOuter && side_type == SideType::Right)
}

pub const fn outer_side_null(join_type: JoinTypePrimitive, side_type: SideTypePrimitive) -> bool {
    join_type == JoinType::FullOuter
        || (join_type == JoinType::LeftOuter && side_type == SideType::Right)
        || (join_type == JoinType::RightOuter && side_type == SideType::Left)
}

/// Send the update only once if the join type is semi/anti and the update is the same side as the
/// join
pub const fn forward_exactly_once(
    join_type: JoinTypePrimitive,
    side_type: SideTypePrimitive,
) -> bool {
    ((join_type == JoinType::LeftSemi || join_type == JoinType::LeftAnti)
        && side_type == SideType::Left)
        || ((join_type == JoinType::RightSemi || join_type == JoinType::RightAnti)
            && side_type == SideType::Right)
}

pub const fn only_forward_matched_side(
    join_type: JoinTypePrimitive,
    side_type: SideTypePrimitive,
) -> bool {
    ((join_type == JoinType::LeftSemi || join_type == JoinType::LeftAnti)
        && side_type == SideType::Right)
        || ((join_type == JoinType::RightSemi || join_type == JoinType::RightAnti)
            && side_type == SideType::Left)
}

pub const fn is_semi(join_type: JoinTypePrimitive) -> bool {
    join_type == JoinType::LeftSemi || join_type == JoinType::RightSemi
}

pub const fn is_anti(join_type: JoinTypePrimitive) -> bool {
    join_type == JoinType::LeftAnti || join_type == JoinType::RightAnti
}

pub const fn is_left_semi_or_anti(join_type: JoinTypePrimitive) -> bool {
    join_type == JoinType::LeftSemi || join_type == JoinType::LeftAnti
}

pub const fn is_right_semi_or_anti(join_type: JoinTypePrimitive) -> bool {
    join_type == JoinType::RightSemi || join_type == JoinType::RightAnti
}

pub const fn need_left_degree(join_type: JoinTypePrimitive) -> bool {
    join_type == JoinType::FullOuter
        || join_type == JoinType::LeftOuter
        || join_type == JoinType::LeftAnti
        || join_type == JoinType::LeftSemi
}

pub const fn need_right_degree(join_type: JoinTypePrimitive) -> bool {
    join_type == JoinType::FullOuter
        || join_type == JoinType::RightOuter
        || join_type == JoinType::RightAnti
        || join_type == JoinType::RightSemi
}

pub const fn is_as_of_left_outer(join_type: AsOfJoinTypePrimitive) -> bool {
    join_type == AsOfJoinType::LeftOuter
}

```

## High-Level Overview

This file (`mod.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 169
- Total characters: 5884
- Identifiers found: 56

### Extracted Identifiers

The following 56 identifiers were extracted from this file:

- `AsOf`
- `AsOfDesc`
- `AsOfInequalityType`
- `AsOfInequalityTypeGe`
- `AsOfInequalityTypeGt`
- `AsOfInequalityTypeLe`
- `AsOfInequalityTypeLt`
- `AsOfInequalityTypeUnspecified`
- `AsOfJoinDesc`
- `AsOfJoinInequalityType`
- `AsOfJoinType`
- `AsOfJoinTypePrimitive`
- `FullOuter`
- `JoinOp`
- `JoinOpPrimitive`
- `JoinType`
- `JoinTypePrimitive`
- `LeftAnti`
- `LeftOuter`
- `LeftSemi`
- `RightAnti`
- `RightOuter`
- `RightSemi`
- `RisingWave`
- `SideType`
- `SideTypePrimitive`
- `StreamResult`
- `adt_const_params`
- `allow`
- `desc_proto`
- `feature`
- `forward_exactly_once`
- `from_protobuf`
- `hash_join`
- `inequality_type`
- `is_anti`
- `is_as_of_left_outer`
- `is_left_semi_or_anti`
- `is_outer_side`
- `is_right_semi_or_anti`
- `is_semi`
- `join_row_set`
- `join_type`
- `left_idx`
- `need_left_degree`
- `need_right_degree`
- `non_snake_case`
- `non_upper_case_globals`
- `only_forward_matched_side`
- `outer_side_null`

_(... and 6 more)_

## Code Structure

### Functions/Methods (12 found)

- `from_protobuf()`
- `is_outer_side()`
- `outer_side_null()`
- `forward_exactly_once()`
- `only_forward_matched_side()`
- `is_semi()`
- `is_anti()`
- `is_left_semi_or_anti()`
- `is_right_semi_or_anti()`
- `need_left_degree()`
- `need_right_degree()`
- `is_as_of_left_outer()`

### Types/Classes (4 found)

- `is`
- `to`
- `AsOfInequalityType`
- `AsOfDesc`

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

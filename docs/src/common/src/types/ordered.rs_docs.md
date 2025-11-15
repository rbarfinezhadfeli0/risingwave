# Documentation: ordered.rs

## File Metadata
- **Path:** `src/common/src/types/ordered.rs`
- **Type:** .rs
- **Size:** 4296 characters, 148 lines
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

//! `ScalarImpl` and `Datum` wrappers that implement `PartialOrd` and `Ord` with default order type.

use std::cmp::Ordering;
use std::ops::Deref;

use risingwave_common_estimate_size::EstimateSize;

use crate::dispatch_scalar_ref_variants;
use crate::types::{Datum, DatumRef, ScalarImpl, ScalarRefImpl};
use crate::util::sort_util::{OrderType, cmp_datum, partial_cmp_datum};

pub fn default_partial_cmp_scalar_ref_impl(
    lhs: ScalarRefImpl<'_>,
    rhs: ScalarRefImpl<'_>,
) -> Option<Ordering> {
    dispatch_scalar_ref_variants!(lhs, lhs, [S = ScalarRef], {
        let rhs: S<'_> = rhs.try_into().ok()?;
        #[allow(clippy::needless_borrow)] // false positive
        Some(lhs.cmp(&rhs))
    })
}

pub trait DefaultPartialOrd: PartialEq {
    fn default_partial_cmp(&self, other: &Self) -> Option<Ordering>;
}

/// Variant of [`Ord`] that compares with default order.
pub trait DefaultOrd: DefaultPartialOrd + Eq {
    fn default_cmp(&self, other: &Self) -> Ordering;
}

impl DefaultPartialOrd for ScalarImpl {
    fn default_partial_cmp(&self, other: &Self) -> Option<Ordering> {
        self.as_scalar_ref_impl()
            .default_partial_cmp(&other.as_scalar_ref_impl())
    }
}

impl DefaultOrd for ScalarImpl {
    fn default_cmp(&self, other: &Self) -> Ordering {
        self.as_scalar_ref_impl()
            .default_cmp(&other.as_scalar_ref_impl())
    }
}

impl DefaultPartialOrd for ScalarRefImpl<'_> {
    fn default_partial_cmp(&self, other: &Self) -> Option<Ordering> {
        default_partial_cmp_scalar_ref_impl(*self, *other)
    }
}

impl DefaultOrd for ScalarRefImpl<'_> {
    fn default_cmp(&self, other: &Self) -> Ordering {
        self.default_partial_cmp(other)
            .unwrap_or_else(|| panic!("cannot compare {self:?} with {other:?}"))
    }
}

impl DefaultPartialOrd for Datum {
    fn default_partial_cmp(&self, other: &Self) -> Option<Ordering> {
        partial_cmp_datum(self, other, OrderType::default())
    }
}

impl DefaultOrd for Datum {
    fn default_cmp(&self, other: &Self) -> Ordering {
        cmp_datum(self, other, OrderType::default())
    }
}

impl DefaultPartialOrd for DatumRef<'_> {
    fn default_partial_cmp(&self, other: &Self) -> Option<Ordering> {
        partial_cmp_datum(*self, *other, OrderType::default())
    }
}

impl DefaultOrd for DatumRef<'_> {
    fn default_cmp(&self, other: &Self) -> Ordering {
        cmp_datum(*self, *other, OrderType::default())
    }
}

/// Wrapper that delegates [`PartialOrd`] and [`Ord`] to the [`DefaultPartialOrd`] and
/// [`DefaultOrd`] implementations of inner type.
#[derive(Debug, Clone, Copy, Hash, PartialEq, Eq)]
pub struct DefaultOrdered<T: DefaultOrd>(pub T);

impl<T: DefaultOrd + EstimateSize> EstimateSize for DefaultOrdered<T> {
    fn estimated_heap_size(&self) -> usize {
        self.0.estimated_heap_size()
    }
}

impl<T: DefaultOrd> DefaultOrdered<T> {
    pub fn new(inner: T) -> Self {
        Self(inner)
    }

    pub fn into_inner(self) -> T {
        self.0
    }

    pub fn as_inner(&self) -> &T {
        &self.0
    }
}

impl<T: DefaultOrd> Deref for DefaultOrdered<T> {
    type Target = T;

    fn deref(&self) -> &Self::Target {
        self.as_inner()
    }
}

impl<T: DefaultOrd> From<T> for DefaultOrdered<T> {
    fn from(inner: T) -> Self {
        Self::new(inner)
    }
}

#[allow(clippy::non_canonical_partial_ord_impl)]
impl<T: DefaultOrd> PartialOrd for DefaultOrdered<T> {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        self.0.default_partial_cmp(other.as_inner())
    }
}

impl<T: DefaultOrd> Ord for DefaultOrdered<T> {
    fn cmp(&self, other: &Self) -> Ordering {
        self.0.default_cmp(other.as_inner())
    }
}

```

## High-Level Overview

This file (`ordered.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 148
- Total characters: 4296
- Identifiers found: 39

### Extracted Identifiers

The following 39 identifiers were extracted from this file:

- `DatumRef`
- `DefaultOrd`
- `DefaultOrdered`
- `DefaultPartialOrd`
- `EstimateSize`
- `OrderType`
- `PartialEq`
- `PartialOrd`
- `RisingWave`
- `ScalarImpl`
- `ScalarRef`
- `ScalarRefImpl`
- `Self`
- `Some`
- `Target`
- `allow`
- `as_inner`
- `as_scalar_ref_impl`
- `cmp`
- `cmp_datum`
- `default`
- `default_cmp`
- `default_partial_cmp`
- `default_partial_cmp_scalar_ref_impl`
- `deref`
- `derive`
- `dispatch_scalar_ref_variants`
- `estimated_heap_size`
- `from`
- `into_inner`
- `needless_borrow`
- `new`
- `non_canonical_partial_ord_impl`
- `partial_cmp`
- `partial_cmp_datum`
- `risingwave_common_estimate_size`
- `sort_util`
- `try_into`
- `unwrap_or_else`

## Code Structure

### Functions/Methods (19 found)

- `default_partial_cmp_scalar_ref_impl()`
- `default_partial_cmp()`
- `default_cmp()`
- `default_partial_cmp()`
- `default_cmp()`
- `default_partial_cmp()`
- `default_cmp()`
- `default_partial_cmp()`
- `default_cmp()`
- `default_partial_cmp()`
- `default_cmp()`
- `estimated_heap_size()`
- `new()`
- `into_inner()`
- `as_inner()`
- `deref()`
- `from()`
- `partial_cmp()`
- `cmp()`

### Types/Classes (3 found)

- `DefaultPartialOrd`
- `DefaultOrd`
- `DefaultOrdered`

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

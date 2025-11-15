# Documentation: prost_key_range.rs

## File Metadata
- **Path:** `src/storage/hummock_sdk/src/prost_key_range.rs`
- **Type:** .rs
- **Size:** 5394 characters, 162 lines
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

use std::cmp;

use risingwave_pb::hummock::KeyRange;

use crate::key_range::KeyRangeCommon;
use crate::{KeyComparator, impl_key_range_common, key_range_cmp};

impl_key_range_common!(KeyRange);

pub trait KeyRangeExt {
    fn inf() -> Self;
    fn new(left: Vec<u8>, right: Vec<u8>) -> Self;
    fn compare(&self, other: &Self) -> cmp::Ordering;
    fn start_bound_inf(&self) -> bool;
    fn end_bound_inf(&self) -> bool;
}

impl KeyRangeExt for KeyRange {
    fn inf() -> Self {
        Self {
            left: vec![],
            right: vec![],
            right_exclusive: false,
        }
    }

    fn new(left: Vec<u8>, right: Vec<u8>) -> Self {
        Self {
            left,
            right,
            right_exclusive: false,
        }
    }

    fn compare(&self, other: &Self) -> cmp::Ordering {
        key_range_cmp!(self, other)
    }

    #[inline]
    fn start_bound_inf(&self) -> bool {
        self.left.is_empty()
    }

    #[inline]
    fn end_bound_inf(&self) -> bool {
        self.right.is_empty()
    }
}

#[cfg(test)]
mod tests {
    use std::cmp;

    use risingwave_pb::hummock::KeyRange;

    use crate::key::key_with_epoch;
    use crate::key_range::KeyRangeCommon;
    use crate::prost_key_range::KeyRangeExt;

    #[test]
    fn test_cmp() {
        let a1 = key_with_epoch(Vec::from("a"), 1);
        let a2 = key_with_epoch(Vec::from("a"), 2);
        let b1 = key_with_epoch(Vec::from("b"), 1);

        assert_eq!(a1.cmp(&a1), cmp::Ordering::Equal);
        assert_eq!(a2.cmp(&a2), cmp::Ordering::Equal);
        assert_eq!(b1.cmp(&b1), cmp::Ordering::Equal);
        assert_eq!(a1.cmp(&a2), cmp::Ordering::Less);
        assert_eq!(a2.cmp(&a1), cmp::Ordering::Greater);
        assert_eq!(a1.cmp(&b1), cmp::Ordering::Less);
        assert_eq!(b1.cmp(&a1), cmp::Ordering::Greater);
        assert_eq!(a2.cmp(&b1), cmp::Ordering::Less);
        assert_eq!(b1.cmp(&a2), cmp::Ordering::Greater);

        let kr1 = KeyRange::new(a2.clone(), a1.clone());
        let kr2 = KeyRange::new(a2, b1.clone());
        let kr3 = KeyRange::new(a1, b1);
        assert_eq!(kr1.compare(&kr1), cmp::Ordering::Equal);
        assert_eq!(kr2.compare(&kr2), cmp::Ordering::Equal);
        assert_eq!(kr3.compare(&kr3), cmp::Ordering::Equal);
        assert_eq!(kr1.compare(&kr2), cmp::Ordering::Less);
        assert_eq!(kr1.compare(&kr3), cmp::Ordering::Less);
        assert_eq!(kr2.compare(&kr3), cmp::Ordering::Less);
        assert_eq!(kr2.compare(&kr1), cmp::Ordering::Greater);
        assert_eq!(kr3.compare(&kr1), cmp::Ordering::Greater);
        assert_eq!(kr3.compare(&kr2), cmp::Ordering::Greater);

        let kr_inf = KeyRange::inf();
        assert_eq!(kr_inf.compare(&kr_inf), cmp::Ordering::Equal);
        assert_eq!(kr1.compare(&kr_inf), cmp::Ordering::Greater);
    }

    #[test]
    fn test_full_key_overlap() {
        let a1 = key_with_epoch(Vec::from("a"), 1);
        let a2 = key_with_epoch(Vec::from("a"), 2);
        let b1 = key_with_epoch(Vec::from("b"), 1);
        let b2 = key_with_epoch(Vec::from("b"), 2);

        let kr1 = KeyRange::new(a2.clone(), a1.clone());
        let kr2 = KeyRange::new(a2, b1.clone());
        let kr3 = KeyRange::new(a1.clone(), b2.clone());
        let kr4 = KeyRange::new(a1, b1.clone());
        let kr5 = KeyRange::new(b2, b1);

        assert!(kr1.full_key_overlap(&kr2));
        assert!(kr1.full_key_overlap(&kr3));
        assert!(kr1.full_key_overlap(&kr4));
        assert!(kr2.full_key_overlap(&kr3));
        assert!(kr2.full_key_overlap(&kr4));
        assert!(kr3.full_key_overlap(&kr4));
        assert!(!kr1.full_key_overlap(&kr5));
        assert!(kr2.full_key_overlap(&kr5));
        assert!(kr3.full_key_overlap(&kr5));
        assert!(kr4.full_key_overlap(&kr5));

        let kr_inf = KeyRange::inf();
        assert!(kr_inf.full_key_overlap(&kr_inf));
        assert!(kr1.full_key_overlap(&kr_inf));
    }

    #[test]
    fn full_key_extend() {
        let a1 = key_with_epoch(Vec::from("a"), 1);
        let a2 = key_with_epoch(Vec::from("a"), 2);
        let b1 = key_with_epoch(Vec::from("b"), 1);
        let b2 = key_with_epoch(Vec::from("b"), 2);

        let kr1 = KeyRange::new(a2.clone(), a1.clone());
        let kr2 = KeyRange::new(a2.clone(), b2);
        let kr3 = KeyRange::new(a1, b1.clone());

        let mut kr = kr1;
        kr.full_key_extend(&kr2);
        assert_eq!(kr.compare(&kr2), cmp::Ordering::Equal);
        kr.full_key_extend(&kr3);
        assert_eq!(kr.compare(&KeyRange::new(a2, b1)), cmp::Ordering::Equal);

        let kr_inf = KeyRange::inf();
        kr.full_key_extend(&kr_inf);
        assert_eq!(kr.compare(&kr_inf), cmp::Ordering::Equal);

        kr.full_key_extend(&kr_inf);
        assert_eq!(kr.compare(&kr_inf), cmp::Ordering::Equal);
    }
}

```

## High-Level Overview

This file (`prost_key_range.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 162
- Total characters: 5394
- Identifiers found: 28

### Extracted Identifiers

The following 28 identifiers were extracted from this file:

- `KeyComparator`
- `KeyRange`
- `KeyRangeCommon`
- `KeyRangeExt`
- `RisingWave`
- `assert_eq`
- `cfg`
- `clone`
- `cmp`
- `compare`
- `end_bound_inf`
- `from`
- `full_key_extend`
- `full_key_overlap`
- `impl_key_range_common`
- `inf`
- `is_empty`
- `key_range`
- `key_range_cmp`
- `key_with_epoch`
- `kr_inf`
- `new`
- `prost_key_range`
- `right_exclusive`
- `risingwave_pb`
- `start_bound_inf`
- `test_cmp`
- `test_full_key_overlap`

## Code Structure

### Functions/Methods (13 found)

- `inf()`
- `new()`
- `compare()`
- `start_bound_inf()`
- `end_bound_inf()`
- `inf()`
- `new()`
- `compare()`
- `start_bound_inf()`
- `end_bound_inf()`
- `test_cmp()`
- `test_full_key_overlap()`
- `full_key_extend()`

### Types/Classes (1 found)

- `KeyRangeExt`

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

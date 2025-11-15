# Documentation: data_chunk_iter.rs

## File Metadata
- **Path:** `src/common/src/array/data_chunk_iter.rs`
- **Type:** .rs
- **Size:** 7542 characters, 282 lines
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

use std::hash::Hash;
use std::iter::{FusedIterator, TrustedLen};
use std::ops::Range;

use super::ArrayRef;
use crate::array::DataChunk;
use crate::row::Row;
use crate::types::DatumRef;

impl DataChunk {
    /// Get an iterator for visible rows.
    pub fn rows(&self) -> DataChunkRefIter<'_> {
        self.rows_in(0..self.capacity())
    }

    /// Get an iterator for visible rows in range.
    pub fn rows_in(&self, range: Range<usize>) -> DataChunkRefIter<'_> {
        DataChunkRefIter {
            chunk: self,
            idx: range,
        }
    }

    /// Get an iterator for all rows in the chunk, and a `None` represents an invisible row.
    pub fn rows_with_holes(&self) -> DataChunkRefIterWithHoles<'_> {
        DataChunkRefIterWithHoles {
            chunk: self,
            idx: 0,
        }
    }
}

pub struct DataChunkRefIter<'a> {
    chunk: &'a DataChunk,
    idx: Range<usize>,
}

impl<'a> Iterator for DataChunkRefIter<'a> {
    type Item = RowRef<'a>;

    fn next(&mut self) -> Option<Self::Item> {
        if self.idx.start == self.idx.end {
            return None;
        }
        match self.chunk.next_visible_row_idx(self.idx.start) {
            Some(idx) if idx < self.idx.end => {
                self.idx.start = idx + 1;
                Some(RowRef::new(self.chunk, idx))
            }
            _ => {
                self.idx.start = self.idx.end;
                None
            }
        }
    }

    fn size_hint(&self) -> (usize, Option<usize>) {
        if self.idx.start != self.idx.end {
            (
                // if all following rows are invisible
                0,
                // if all following rows are visible
                Some(std::cmp::min(
                    self.idx.end - self.idx.start,
                    self.chunk.cardinality(),
                )),
            )
        } else {
            (0, Some(0))
        }
    }
}

impl FusedIterator for DataChunkRefIter<'_> {}

pub struct DataChunkRefIterWithHoles<'a> {
    chunk: &'a DataChunk,
    idx: usize,
}

impl<'a> Iterator for DataChunkRefIterWithHoles<'a> {
    type Item = Option<RowRef<'a>>;

    fn next(&mut self) -> Option<Self::Item> {
        let len = self.chunk.capacity();
        let vis = self.chunk.visibility();
        if self.idx == len {
            None
        } else {
            let ret = Some(if !vis.is_set(self.idx) {
                None
            } else {
                Some(RowRef::new(self.chunk, self.idx))
            });
            self.idx += 1;
            ret
        }
    }

    fn size_hint(&self) -> (usize, Option<usize>) {
        let size = self.chunk.capacity() - self.idx;
        (size, Some(size))
    }
}

impl ExactSizeIterator for DataChunkRefIterWithHoles<'_> {}
unsafe impl TrustedLen for DataChunkRefIterWithHoles<'_> {}

// Deliberately making `RowRef` and `RowRefIter` defined in a private module to ensure
// the checks in the constructors are always performed.
mod row_ref {
    use super::*;

    #[derive(Clone, Copy)]
    pub struct RowRef<'a> {
        columns: &'a [ArrayRef],

        idx: usize,
    }

    impl std::fmt::Debug for RowRef<'_> {
        fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
            f.debug_list().entries(self.iter()).finish()
        }
    }

    impl<'a> RowRef<'a> {
        pub fn new(chunk: &'a DataChunk, idx: usize) -> Self {
            assert!(
                idx < chunk.capacity(),
                "index {idx} out of bound {}",
                chunk.capacity()
            );

            Self {
                columns: chunk.columns(),
                idx,
            }
        }

        pub fn with_columns(columns: &'a [ArrayRef], idx: usize) -> Self {
            for column in columns {
                assert!(
                    idx < column.len(),
                    "index {idx} out of bound {}",
                    column.len()
                );
            }

            Self { columns, idx }
        }

        /// Get the index of this row in the data chunk.
        #[must_use]
        pub fn index(&self) -> usize {
            self.idx
        }
    }

    impl PartialEq for RowRef<'_> {
        fn eq(&self, other: &Self) -> bool {
            self.iter().eq(other.iter())
        }
    }
    impl Eq for RowRef<'_> {}

    impl Hash for RowRef<'_> {
        fn hash<H: std::hash::Hasher>(&self, state: &mut H) {
            self.hash_datums_into(state)
        }
    }

    impl Row for RowRef<'_> {
        fn datum_at(&self, index: usize) -> DatumRef<'_> {
            // SAFETY: `self.idx` is already checked in `new` or `with_columns`.
            unsafe { self.columns[index].value_at_unchecked(self.idx) }
        }

        unsafe fn datum_at_unchecked(&self, index: usize) -> DatumRef<'_> {
            unsafe {
                self.columns
                    .get_unchecked(index)
                    .value_at_unchecked(self.idx)
            }
        }

        fn len(&self) -> usize {
            self.columns.len()
        }

        fn iter(&self) -> impl ExactSizeIterator<Item = DatumRef<'_>> {
            RowRefIter {
                columns: self.columns.iter(),
                row_idx: self.idx,
            }
        }
    }

    #[derive(Clone)]
    pub struct RowRefIter<'a> {
        columns: std::slice::Iter<'a, ArrayRef>,
        row_idx: usize,
    }

    impl<'a> Iterator for RowRefIter<'a> {
        type Item = DatumRef<'a>;

        fn next(&mut self) -> Option<Self::Item> {
            // SAFETY: `self.row_idx` is already checked in `new` or `with_columns` of `RowRef`.
            unsafe {
                self.columns
                    .next()
                    .map(|col| col.value_at_unchecked(self.row_idx))
            }
        }

        fn size_hint(&self) -> (usize, Option<usize>) {
            self.columns.size_hint()
        }
    }

    impl ExactSizeIterator for RowRefIter<'_> {}
    unsafe impl TrustedLen for RowRefIter<'_> {}
}

pub use row_ref::{RowRef, RowRefIter};

#[cfg(test)]
mod tests {
    use std::collections::HashSet;

    use crate::array::StreamChunk;
    use crate::test_prelude::StreamChunkTestExt;

    #[test]
    fn test_row_ref_hash() {
        let mut set = HashSet::new();
        let chunk1 = StreamChunk::from_pretty(
            " I I I
            + 2 5 1
            + 4 9 2
            - 2 5 1",
        );
        for (_, row) in chunk1.rows() {
            set.insert(row);
        }
        assert_eq!(set.len(), 2);

        let chunk2 = StreamChunk::from_pretty(
            " I I I
            - 4 9 2",
        );
        for (_, row) in chunk2.rows() {
            set.insert(row);
        }
        assert_eq!(set.len(), 2);

        let chunk3 = StreamChunk::from_pretty(
            " I I I
            + 1 2 3",
        );
        for (_, row) in chunk3.rows() {
            set.insert(row);
        }
        assert_eq!(set.len(), 3);
    }
}

```

## High-Level Overview

This file (`data_chunk_iter.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 282
- Total characters: 7542
- Identifiers found: 56

### Extracted Identifiers

The following 56 identifiers were extracted from this file:

- `ArrayRef`
- `DataChunk`
- `DataChunkRefIter`
- `DataChunkRefIterWithHoles`
- `DatumRef`
- `ExactSizeIterator`
- `FusedIterator`
- `HashSet`
- `Item`
- `PartialEq`
- `RisingWave`
- `RowRef`
- `RowRefIter`
- `Some`
- `StreamChunk`
- `StreamChunkTestExt`
- `TrustedLen`
- `assert_eq`
- `capacity`
- `cardinality`
- `cfg`
- `columns`
- `datum_at`
- `datum_at_unchecked`
- `debug_list`
- `derive`
- `entries`
- `finish`
- `fmt`
- `for`
- `from_pretty`
- `get_unchecked`
- `hash`
- `hash_datums_into`
- `index`
- `insert`
- `is_set`
- `iter`
- `len`
- `map`
- `min`
- `must_use`
- `new`
- `next`
- `next_visible_row_idx`
- `row_idx`
- `row_ref`
- `rows`
- `rows_in`
- `rows_with_holes`

_(... and 6 more)_

## Code Structure

### Functions/Methods (20 found)

- `rows()`
- `rows_in()`
- `rows_with_holes()`
- `next()`
- `size_hint()`
- `next()`
- `size_hint()`
- `fmt()`
- `new()`
- `with_columns()`
- `index()`
- `eq()`
- `hash()`
- `datum_at()`
- `datum_at_unchecked()`
- `len()`
- `iter()`
- `next()`
- `size_hint()`
- `test_row_ref_hash()`

### Types/Classes (4 found)

- `DataChunkRefIter`
- `DataChunkRefIterWithHoles`
- `RowRef`
- `RowRefIter`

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

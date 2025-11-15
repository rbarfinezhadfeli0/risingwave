# Documentation: block_iterator.rs

## File Metadata
- **Path:** `src/storage/src/hummock/sstable/block_iterator.rs`
- **Type:** .rs
- **Size:** 16015 characters, 498 lines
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

use std::cmp::Ordering;
use std::ops::Range;

use bytes::BytesMut;
use risingwave_common::catalog::TableId;
use risingwave_hummock_sdk::key::FullKey;

use super::{Block, KeyPrefix, LenType, RestartPoint};
use crate::hummock::BlockHolder;
use crate::monitor::LocalHitmap;

/// [`BlockIterator`] is used to read kv pairs in a block.
pub struct BlockIterator {
    /// Block that iterates on.
    block: BlockHolder,
    /// Current restart point index.
    restart_point_index: usize,
    /// Current offset.
    offset: usize,
    /// Current key.
    key: BytesMut,
    /// Current value.
    value_range: Range<usize>,
    /// Current entry len.
    entry_len: usize,

    last_key_len_type: LenType,
    last_value_len_type: LenType,

    /// NOTE:
    ///
    /// - `hitmap` is supposed to be updated each time accessing the block data in a new position.
    /// - `hitmap` must be reported to the block hitmap before drop.
    hitmap: LocalHitmap<{ Block::HITMAP_ELEMS }>,
}

impl Drop for BlockIterator {
    fn drop(&mut self) {
        self.block.hitmap().report(&mut self.hitmap);
    }
}

impl BlockIterator {
    pub fn new(block: BlockHolder) -> Self {
        let hitmap = LocalHitmap::default();
        Self {
            block,
            offset: usize::MAX,
            restart_point_index: usize::MAX,
            key: BytesMut::default(),
            value_range: 0..0,
            entry_len: 0,
            last_key_len_type: LenType::u8,
            last_value_len_type: LenType::u8,
            hitmap,
        }
    }

    pub fn next(&mut self) {
        assert!(self.is_valid());
        self.next_inner();
    }

    pub fn try_next(&mut self) -> bool {
        assert!(self.is_valid());
        self.try_next_inner()
    }

    pub fn prev(&mut self) {
        assert!(self.is_valid());
        self.prev_inner();
    }

    pub fn try_prev(&mut self) -> bool {
        assert!(self.is_valid());
        self.try_prev_inner()
    }

    pub fn table_id(&self) -> TableId {
        self.block.table_id()
    }

    pub fn key(&self) -> FullKey<&[u8]> {
        assert!(self.is_valid());
        FullKey::from_slice_without_table_id(self.table_id(), &self.key[..])
    }

    pub fn value(&self) -> &[u8] {
        assert!(self.is_valid());
        &self.block.data()[self.value_range.clone()]
    }

    pub fn is_valid(&self) -> bool {
        self.offset < self.block.len()
    }

    pub fn seek_to_first(&mut self) {
        self.seek_restart_point_by_index(0);
    }

    pub fn seek_to_last(&mut self) {
        self.seek_restart_point_by_index(self.block.restart_point_len() - 1);
        self.next_until_prev_offset(self.block.len());
    }

    pub fn seek(&mut self, key: FullKey<&[u8]>) {
        self.seek_restart_point_by_key(key);
        self.next_until_key(key);
    }

    pub fn seek_le(&mut self, key: FullKey<&[u8]>) {
        self.seek_restart_point_by_key(key);
        self.next_until_key(key);
        if !self.is_valid() {
            self.seek_to_last();
        }
        self.prev_until_key(key);
    }
}

impl BlockIterator {
    /// Invalidates current state after reaching a invalid state.
    fn invalidate(&mut self) {
        self.offset = self.block.len();
        self.restart_point_index = self.block.restart_point_len();
        self.key.clear();
        self.value_range = 0..0;
        self.entry_len = 0;
    }

    /// Moving to the next entry
    ///
    /// Note: The current state may be invalid if there is no more data to read
    fn next_inner(&mut self) {
        if !self.try_next_inner() {
            self.invalidate();
        }
    }

    /// Try moving to the next entry.
    ///
    /// The current state will still be valid if there is no more data to read.
    ///
    /// Return: true is the iterator is advanced and false otherwise.
    fn try_next_inner(&mut self) -> bool {
        let offset = self.offset + self.entry_len;
        if offset >= self.block.len() {
            return false;
        }

        // after seek, offset meet a new restart point we need to update it
        if self.restart_point_index + 1 < self.block.restart_point_len()
            && offset
                >= self
                    .block
                    .restart_point(self.restart_point_index + 1)
                    .offset as usize
        {
            let new_restart_point_index = self.restart_point_index + 1;
            self.update_restart_point(new_restart_point_index);
        }

        let prefix =
            self.decode_prefix_at(offset, self.last_key_len_type, self.last_value_len_type);
        self.key.truncate(prefix.overlap_len());
        self.key
            .extend_from_slice(&self.block.data()[prefix.diff_key_range()]);

        self.value_range = prefix.value_range();
        self.offset = offset;
        self.entry_len = prefix.entry_len();

        self.hitmap
            .fill_with_range(self.offset, self.value_range.end, self.block.len());

        true
    }

    /// Moves forward until reaching the first that equals or larger than the given `key`.
    fn next_until_key(&mut self, key: FullKey<&[u8]>) {
        while self.is_valid() && self.key().cmp(&key) == Ordering::Less {
            self.next_inner();
        }
    }

    /// Moves backward until reaching the first key that equals or smaller than the given `key`.
    fn prev_until_key(&mut self, key: FullKey<&[u8]>) {
        while self.is_valid() && self.key().cmp(&key) == Ordering::Greater {
            self.prev_inner();
        }
    }

    /// Moves forward until the position reaches the previous position of the given `next_offset` or
    /// the last valid position if exists.
    fn next_until_prev_offset(&mut self, offset: usize) {
        while self.offset + self.entry_len < std::cmp::min(self.block.len(), offset) {
            self.next_inner();
        }
    }

    /// Moving to the previous entry
    ///
    /// Note: The current state may be invalid if there is no more data to read
    fn prev_inner(&mut self) {
        if !self.try_prev_inner() {
            self.invalidate();
        }
    }

    /// Try moving to the previous entry.
    ///
    /// The current state will still be valid if there is no more data to read.
    ///
    /// Return: true is the iterator is advanced and false otherwise.
    fn try_prev_inner(&mut self) -> bool {
        if self.offset == 0 {
            return false;
        }

        if self.block.restart_point(self.restart_point_index).offset as usize == self.offset {
            self.restart_point_index -= 1;
        }
        let origin_offset = self.offset;
        self.seek_restart_point_by_index(self.restart_point_index);
        self.next_until_prev_offset(origin_offset);
        true
    }

    /// Decodes [`KeyPrefix`] at given offset.
    fn decode_prefix_at(
        &self,
        offset: usize,
        key_len_type: LenType,
        value_len_type: LenType,
    ) -> KeyPrefix {
        KeyPrefix::decode(
            &mut &self.block.data()[offset..],
            offset,
            key_len_type,
            value_len_type,
        )
    }

    /// Searches the restart point index that the given `key` belongs to.
    fn search_restart_point_index_by_key(&mut self, key: FullKey<&[u8]>) -> usize {
        // Find the largest restart point that restart key equals or less than the given key.

        self.block
            .search_restart_partition_point(
                |&RestartPoint {
                     offset: probe,
                     key_len_type,
                     value_len_type,
                 }| {
                    let probe = probe as usize;
                    let prefix = KeyPrefix::decode(
                        &mut &self.block.data()[probe..],
                        probe,
                        key_len_type,
                        value_len_type,
                    );
                    let probe_key = &self.block.data()[prefix.diff_key_range()];
                    let full_probe_key =
                        FullKey::from_slice_without_table_id(self.block.table_id(), probe_key);
                    self.hitmap.fill_with_range(
                        probe,
                        prefix.diff_key_range().end,
                        self.block.len(),
                    );
                    match full_probe_key.cmp(&key) {
                        Ordering::Less | Ordering::Equal => true,
                        Ordering::Greater => false,
                    }
                },
            )
            // Prevent from underflowing when given is smaller than the first.
            .saturating_sub(1)
    }

    /// Seeks to the restart point that the given `key` belongs to.
    fn seek_restart_point_by_key(&mut self, key: FullKey<&[u8]>) {
        let index = self.search_restart_point_index_by_key(key);
        self.seek_restart_point_by_index(index)
    }

    /// Seeks to the restart point by given restart point index.
    fn seek_restart_point_by_index(&mut self, index: usize) {
        let restart_point = self.block.restart_point(index);
        let offset = restart_point.offset as usize;
        let prefix = self.decode_prefix_at(
            offset,
            restart_point.key_len_type,
            restart_point.value_len_type,
        );

        self.key = BytesMut::from(&self.block.data()[prefix.diff_key_range()]);
        self.value_range = prefix.value_range();
        self.offset = offset;
        self.entry_len = prefix.entry_len();
        self.update_restart_point(index);

        self.hitmap
            .fill_with_range(self.offset, self.value_range.end, self.block.len());
    }

    fn update_restart_point(&mut self, index: usize) {
        self.restart_point_index = index;
        let restart_point = self.block.restart_point(index);

        self.last_key_len_type = restart_point.key_len_type;
        self.last_value_len_type = restart_point.value_len_type;
    }
}

#[cfg(test)]
mod tests {
    use risingwave_common::util::epoch::test_epoch;

    use super::*;
    use crate::hummock::{BlockBuilder, BlockBuilderOptions};

    fn build_iterator_for_test() -> BlockIterator {
        let options = BlockBuilderOptions::default();
        let mut builder = BlockBuilder::new(options);
        builder.add_for_test(construct_full_key_struct_for_test(0, b"k01", 1), b"v01");
        builder.add_for_test(construct_full_key_struct_for_test(0, b"k02", 2), b"v02");
        builder.add_for_test(construct_full_key_struct_for_test(0, b"k04", 4), b"v04");
        builder.add_for_test(construct_full_key_struct_for_test(0, b"k05", 5), b"v05");
        let capacity = builder.uncompressed_block_size();
        let buf = builder.build().to_vec();
        BlockIterator::new(BlockHolder::from_owned_block(Box::new(
            Block::decode(buf.into(), capacity).unwrap(),
        )))
    }

    #[test]
    fn test_seek_first() {
        let mut it = build_iterator_for_test();
        it.seek_to_first();
        assert!(it.is_valid());
        assert_eq!(construct_full_key_struct_for_test(0, b"k01", 1), it.key());
        assert_eq!(b"v01", it.value());
    }

    #[test]
    fn test_seek_last() {
        let mut it = build_iterator_for_test();
        it.seek_to_last();
        assert!(it.is_valid());
        assert_eq!(construct_full_key_struct_for_test(0, b"k05", 5), it.key());
        assert_eq!(b"v05", it.value());
    }

    #[test]
    fn test_seek_none_front() {
        let mut it = build_iterator_for_test();
        it.seek(construct_full_key_struct_for_test(0, b"k00", 0));
        assert!(it.is_valid());
        assert_eq!(construct_full_key_struct_for_test(0, b"k01", 1), it.key());
        assert_eq!(b"v01", it.value());

        let mut it = build_iterator_for_test();

        it.seek_le(construct_full_key_struct_for_test(0, b"k00", 0));
        assert!(!it.is_valid());
    }

    #[test]
    fn test_seek_none_back() {
        let mut it = build_iterator_for_test();
        it.seek(construct_full_key_struct_for_test(0, b"k06", 6));
        assert!(!it.is_valid());

        let mut it = build_iterator_for_test();
        it.seek_le(construct_full_key_struct_for_test(0, b"k06", 6));
        assert!(it.is_valid());
        assert_eq!(construct_full_key_struct_for_test(0, b"k05", 5), it.key());
        assert_eq!(b"v05", it.value());
    }

    #[test]
    fn bi_direction_seek() {
        let mut it = build_iterator_for_test();
        it.seek(construct_full_key_struct_for_test(0, b"k03", 3));
        assert_eq!(
            construct_full_key_struct_for_test(0, format!("k{:02}", 4).as_bytes(), 4),
            it.key()
        );

        it.seek_le(construct_full_key_struct_for_test(0, b"k03", 3));
        assert_eq!(
            construct_full_key_struct_for_test(0, format!("k{:02}", 2).as_bytes(), 2),
            it.key()
        );
    }

    #[test]
    fn test_forward_iterate() {
        let mut it = build_iterator_for_test();

        it.seek_to_first();
        assert!(it.is_valid());
        assert_eq!(construct_full_key_struct_for_test(0, b"k01", 1), it.key());
        assert_eq!(b"v01", it.value());

        it.next();
        assert!(it.is_valid());
        assert_eq!(construct_full_key_struct_for_test(0, b"k02", 2), it.key());
        assert_eq!(b"v02", it.value());

        it.next();
        assert!(it.is_valid());
        assert_eq!(construct_full_key_struct_for_test(0, b"k04", 4), it.key());
        assert_eq!(b"v04", it.value());

        it.next();
        assert!(it.is_valid());
        assert_eq!(construct_full_key_struct_for_test(0, b"k05", 5), it.key());
        assert_eq!(b"v05", it.value());

        it.next();
        assert!(!it.is_valid());
    }

    #[test]
    fn test_backward_iterate() {
        let mut it = build_iterator_for_test();

        it.seek_to_last();
        assert!(it.is_valid());
        assert_eq!(construct_full_key_struct_for_test(0, b"k05", 5), it.key());
        assert_eq!(b"v05", it.value());

        it.prev();
        assert!(it.is_valid());
        assert_eq!(construct_full_key_struct_for_test(0, b"k04", 4), it.key());
        assert_eq!(b"v04", it.value());

        it.prev();
        assert!(it.is_valid());
        assert_eq!(construct_full_key_struct_for_test(0, b"k02", 2), it.key());
        assert_eq!(b"v02", it.value());

        it.prev();
        assert!(it.is_valid());
        assert_eq!(construct_full_key_struct_for_test(0, b"k01", 1), it.key());
        assert_eq!(b"v01", it.value());

        it.prev();
        assert!(!it.is_valid());
    }

    #[test]
    fn test_seek_forward_backward_iterate() {
        let mut it = build_iterator_for_test();

        it.seek(construct_full_key_struct_for_test(0, b"k03", 3));
        assert_eq!(
            construct_full_key_struct_for_test(0, format!("k{:02}", 4).as_bytes(), 4),
            it.key()
        );

        it.prev();
        assert_eq!(
            construct_full_key_struct_for_test(0, format!("k{:02}", 2).as_bytes(), 2),
            it.key()
        );

        it.next();
        assert_eq!(
            construct_full_key_struct_for_test(0, format!("k{:02}", 4).as_bytes(), 4),
            it.key()
        );
    }

    pub fn construct_full_key_struct_for_test(
        table_id: u32,
        table_key: &[u8],
        epoch: u64,
    ) -> FullKey<&[u8]> {
        FullKey::for_test(TableId::new(table_id), table_key, test_epoch(epoch))
    }
}

```

## High-Level Overview

This file (`block_iterator.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 498
- Total characters: 16015
- Identifiers found: 97

### Extracted Identifiers

The following 97 identifiers were extracted from this file:

- `BlockBuilder`
- `BlockBuilderOptions`
- `BlockHolder`
- `BlockIterator`
- `BytesMut`
- `FullKey`
- `KeyPrefix`
- `LenType`
- `LocalHitmap`
- `RestartPoint`
- `RisingWave`
- `TableId`
- `add_for_test`
- `as_bytes`
- `assert_eq`
- `bi_direction_seek`
- `build`
- `build_iterator_for_test`
- `cfg`
- `clear`
- `clone`
- `cmp`
- `construct_full_key_struct_for_test`
- `data`
- `decode`
- `decode_prefix_at`
- `default`
- `diff_key_range`
- `drop`
- `entry_len`
- `extend_from_slice`
- `fill_with_range`
- `for_test`
- `from`
- `from_owned_block`
- `from_slice_without_table_id`
- `full_probe_key`
- `hitmap`
- `into`
- `invalidate`
- `is_valid`
- `key`
- `key_len_type`
- `last_key_len_type`
- `last_value_len_type`
- `len`
- `min`
- `new`
- `new_restart_point_index`
- `next`

_(... and 47 more)_

## Code Structure

### Functions/Methods (37 found)

- `drop()`
- `new()`
- `next()`
- `try_next()`
- `prev()`
- `try_prev()`
- `table_id()`
- `key()`
- `value()`
- `is_valid()`
- `seek_to_first()`
- `seek_to_last()`
- `seek()`
- `seek_le()`
- `invalidate()`
- `next_inner()`
- `try_next_inner()`
- `next_until_key()`
- `prev_until_key()`
- `next_until_prev_offset()`
- `prev_inner()`
- `try_prev_inner()`
- `decode_prefix_at()`
- `search_restart_point_index_by_key()`
- `seek_restart_point_by_key()`
- `seek_restart_point_by_index()`
- `update_restart_point()`
- `build_iterator_for_test()`
- `test_seek_first()`
- `test_seek_last()`

_(... and 7 more)_

### Types/Classes (1 found)

- `BlockIterator`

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

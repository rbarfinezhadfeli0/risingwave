# Documentation: merge_sort.rs

## File Metadata
- **Path:** `src/storage/src/table/merge_sort.rs`
- **Type:** .rs
- **Size:** 4785 characters, 154 lines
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

use std::collections::BinaryHeap;
use std::collections::binary_heap::PeekMut;
use std::error::Error;

use futures::{Stream, StreamExt};
use futures_async_stream::try_stream;

use super::{KeyedChangeLogRow, KeyedRow};

pub trait NodePeek {
    fn vnode_key(&self) -> &[u8];
}

impl<K: AsRef<[u8]>> NodePeek for KeyedRow<K> {
    fn vnode_key(&self) -> &[u8] {
        self.key()
    }
}

impl<K: AsRef<[u8]>> NodePeek for KeyedChangeLogRow<K> {
    fn vnode_key(&self) -> &[u8] {
        self.key()
    }
}

struct Node<S, R: NodePeek> {
    stream: S,

    /// The next item polled from `stream` previously. Since the `eq` and `cmp` must be synchronous
    /// functions, we need to implement peeking manually.
    peeked: R,
}

impl<S, R: NodePeek> PartialEq for Node<S, R> {
    fn eq(&self, other: &Self) -> bool {
        match self.peeked.vnode_key() == other.peeked.vnode_key() {
            true => unreachable!("primary key from different iters should be unique"),
            false => false,
        }
    }
}
impl<S, R: NodePeek> Eq for Node<S, R> {}

impl<S, R: NodePeek> PartialOrd for Node<S, R> {
    fn partial_cmp(&self, other: &Self) -> Option<std::cmp::Ordering> {
        Some(self.cmp(other))
    }
}

impl<S, R: NodePeek> Ord for Node<S, R> {
    fn cmp(&self, other: &Self) -> std::cmp::Ordering {
        // The heap is a max heap, so we need to reverse the order.
        self.peeked
            .vnode_key()
            .cmp(other.peeked.vnode_key())
            .reverse()
    }
}

#[try_stream(ok=KO, error=E)]
pub async fn merge_sort<E, KO, R>(streams: impl IntoIterator<Item = R>)
where
    KO: NodePeek + Send + Sync,
    E: Error,
    R: Stream<Item = Result<KO, E>> + Unpin,
{
    let mut heap = BinaryHeap::new();
    for mut stream in streams {
        if let Some(peeked) = stream.next().await.transpose()? {
            heap.push(Node { stream, peeked });
        }
    }
    while let Some(mut node) = heap.peek_mut() {
        // Note: If the `next` returns `Err`, we'll fail to yield the previous item.
        yield match node.stream.next().await.transpose()? {
            // There still remains data in the stream, take and update the peeked value.
            Some(new_peeked) => std::mem::replace(&mut node.peeked, new_peeked),
            // This stream is exhausted, remove it from the heap.
            None => PeekMut::pop(node).peeked,
        };
    }
}

#[cfg(test)]
mod tests {
    use futures_async_stream::for_await;
    use rand::random_range;
    use risingwave_common::hash::VirtualNode;
    use risingwave_common::row::OwnedRow;
    use risingwave_common::types::ScalarImpl;
    use risingwave_hummock_sdk::key::TableKey;

    use super::*;
    use crate::error::StorageResult;

    fn gen_pk_and_row(i: u8) -> StorageResult<KeyedRow<Vec<u8>>> {
        let vnode = VirtualNode::from_index(random_range(..VirtualNode::COUNT_FOR_TEST));
        let mut key = vnode.to_be_bytes().to_vec();
        key.extend(vec![i]);
        Ok(KeyedRow::new(
            TableKey(key),
            OwnedRow::new(vec![Some(ScalarImpl::Int64(i as _))]),
        ))
    }

    #[tokio::test]
    async fn test_merge_sort() {
        let streams = vec![
            futures::stream::iter(vec![
                gen_pk_and_row(0),
                gen_pk_and_row(3),
                gen_pk_and_row(6),
                gen_pk_and_row(9),
            ]),
            futures::stream::iter(vec![
                gen_pk_and_row(1),
                gen_pk_and_row(4),
                gen_pk_and_row(7),
                gen_pk_and_row(10),
            ]),
            futures::stream::iter(vec![
                gen_pk_and_row(2),
                gen_pk_and_row(5),
                gen_pk_and_row(8),
            ]),
            futures::stream::iter(vec![]), // empty stream
        ];

        let merge_sorted = merge_sort(streams);

        #[for_await]
        for (i, result) in merge_sorted.enumerate() {
            let expected = gen_pk_and_row(i as u8).unwrap();
            let actual = result.unwrap();
            assert_eq!(actual.key(), expected.key());
            assert_eq!(actual.into_owned_row(), expected.into_owned_row());
        }
    }
}

```

## High-Level Overview

This file (`merge_sort.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 154
- Total characters: 4785
- Identifiers found: 54

### Extracted Identifiers

The following 54 identifiers were extracted from this file:

- `AsRef`
- `BinaryHeap`
- `Int64`
- `IntoIterator`
- `KeyedChangeLogRow`
- `KeyedRow`
- `Node`
- `NodePeek`
- `OwnedRow`
- `PartialEq`
- `PartialOrd`
- `PeekMut`
- `RisingWave`
- `ScalarImpl`
- `Some`
- `StorageResult`
- `StreamExt`
- `TableKey`
- `VirtualNode`
- `assert_eq`
- `binary_heap`
- `cfg`
- `cmp`
- `enumerate`
- `extend`
- `for`
- `for_await`
- `from_index`
- `futures_async_stream`
- `gen_pk_and_row`
- `into_owned_row`
- `iter`
- `key`
- `merge_sort`
- `merge_sorted`
- `new`
- `new_peeked`
- `next`
- `partial_cmp`
- `peek_mut`
- `pop`
- `push`
- `random_range`
- `replace`
- `reverse`
- `risingwave_common`
- `risingwave_hummock_sdk`
- `test_merge_sort`
- `to_be_bytes`
- `to_vec`

_(... and 4 more)_

## Code Structure

### Functions/Methods (9 found)

- `vnode_key()`
- `vnode_key()`
- `vnode_key()`
- `eq()`
- `partial_cmp()`
- `cmp()`
- `merge_sort()`
- `gen_pk_and_row()`
- `test_merge_sort()`

### Types/Classes (2 found)

- `NodePeek`
- `Node`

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

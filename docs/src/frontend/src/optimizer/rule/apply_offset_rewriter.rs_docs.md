# Documentation: apply_offset_rewriter.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/rule/apply_offset_rewriter.rs`
- **Type:** .rs
- **Size:** 3056 characters, 92 lines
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

use itertools::Itertools;

use crate::expr::{CorrelatedId, CorrelatedInputRef, Expr, ExprImpl, ExprRewriter, InputRef};
use crate::utils::ColIndexMapping;

/// Convert `CorrelatedInputRef` to `InputRef` and shift `InputRef` with offset.
pub struct ApplyOffsetRewriter {
    offset: usize,
    index_mapping: ColIndexMapping,
    has_correlated_input_ref: bool,
    correlated_id: CorrelatedId,
}

impl ExprRewriter for ApplyOffsetRewriter {
    fn rewrite_correlated_input_ref(
        &mut self,
        correlated_input_ref: CorrelatedInputRef,
    ) -> ExprImpl {
        let found = correlated_input_ref.correlated_id() == self.correlated_id;
        self.has_correlated_input_ref |= found;
        if found {
            InputRef::new(
                self.index_mapping.map(correlated_input_ref.index()),
                correlated_input_ref.return_type(),
            )
            .into()
        } else {
            correlated_input_ref.into()
        }
    }

    fn rewrite_input_ref(&mut self, input_ref: InputRef) -> ExprImpl {
        InputRef::new(input_ref.index() + self.offset, input_ref.return_type()).into()
    }
}

impl ApplyOffsetRewriter {
    pub fn new(offset: usize, correlated_indices: &[usize], correlated_id: CorrelatedId) -> Self {
        Self {
            offset,
            index_mapping: ApplyCorrelatedIndicesConverter::convert_to_index_mapping(
                correlated_indices,
            ),
            has_correlated_input_ref: false,
            correlated_id,
        }
    }

    pub fn has_correlated_input_ref(&self) -> bool {
        self.has_correlated_input_ref
    }

    pub fn reset_state(&mut self) {
        self.has_correlated_input_ref = false;
    }
}

pub struct ApplyCorrelatedIndicesConverter {}

impl ApplyCorrelatedIndicesConverter {
    pub fn convert_to_index_mapping(correlated_indices: &[usize]) -> ColIndexMapping {
        // Inverse anyway.
        let target_size = match correlated_indices.iter().max_by_key(|&&x| x) {
            Some(target_max) => target_max + 1,
            None => 0,
        };
        let col_mapping = ColIndexMapping::new(
            correlated_indices.iter().copied().map(Some).collect_vec(),
            target_size,
        );
        let mut map = vec![None; col_mapping.target_size()];
        for (src, dst) in col_mapping.mapping_pairs() {
            map[dst] = Some(src);
        }
        ColIndexMapping::new(map, col_mapping.source_size())
    }
}

```

## High-Level Overview

This file (`apply_offset_rewriter.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 92
- Total characters: 3056
- Identifiers found: 35

### Extracted Identifiers

The following 35 identifiers were extracted from this file:

- `ApplyCorrelatedIndicesConverter`
- `ApplyOffsetRewriter`
- `ColIndexMapping`
- `CorrelatedId`
- `CorrelatedInputRef`
- `ExprImpl`
- `ExprRewriter`
- `InputRef`
- `RisingWave`
- `Some`
- `col_mapping`
- `collect_vec`
- `convert_to_index_mapping`
- `copied`
- `correlated_id`
- `correlated_indices`
- `correlated_input_ref`
- `for`
- `has_correlated_input_ref`
- `index`
- `index_mapping`
- `input_ref`
- `into`
- `iter`
- `map`
- `mapping_pairs`
- `max_by_key`
- `new`
- `reset_state`
- `return_type`
- `rewrite_correlated_input_ref`
- `rewrite_input_ref`
- `source_size`
- `target_max`
- `target_size`

## Code Structure

### Functions/Methods (6 found)

- `rewrite_correlated_input_ref()`
- `rewrite_input_ref()`
- `new()`
- `has_correlated_input_ref()`
- `reset_state()`
- `convert_to_index_mapping()`

### Types/Classes (2 found)

- `ApplyOffsetRewriter`
- `ApplyCorrelatedIndicesConverter`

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

# Documentation: bytes.rs

## File Metadata
- **Path:** `src/connector/src/sink/encoder/bytes.rs`
- **Type:** .rs
- **Size:** 3220 characters, 102 lines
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

use risingwave_common::catalog::Schema;
use risingwave_common::types::DataType;

use super::RowEncoder;

pub struct BytesEncoder {
    pub schema: Schema,
    // the column must contain only one element
    pub col_index: usize,
}

impl BytesEncoder {
    pub fn new(schema: Schema, col_index: usize) -> Self {
        Self { schema, col_index }
    }
}

impl RowEncoder for BytesEncoder {
    type Output = Vec<u8>;

    fn schema(&self) -> &risingwave_common::catalog::Schema {
        &self.schema
    }

    fn col_indices(&self) -> Option<&[usize]> {
        Some(std::slice::from_ref(&self.col_index))
    }

    fn encode_cols(
        &self,
        row: impl risingwave_common::row::Row,
        col_indices: impl Iterator<Item = usize>,
    ) -> crate::sink::Result<Self::Output> {
        // It is guaranteed by the caller that col_indices contains only one element
        let mut result = Vec::new();
        for col_index in col_indices {
            let datum = row.datum_at(col_index);
            let data_type = &self.schema.fields[col_index].data_type;
            if data_type == &DataType::Bytea {
                if let Some(scalar_impl) = datum {
                    result = scalar_impl.into_bytea().to_vec();
                } else {
                    result = vec![];
                }
            } else {
                return Err(crate::sink::SinkError::Encode(format!(
                    "Unsupported data type: expected bytea, got {}",
                    data_type
                )));
            }
        }

        Ok(result)
    }
}

#[cfg(test)]
mod test {
    use risingwave_common::catalog::Field;
    use risingwave_common::row::OwnedRow;
    use risingwave_common::types::ScalarImpl;

    use super::*;

    #[test]
    fn test_bytes_encoder_ser_bytes() {
        let schema = Schema::new(vec![Field::with_name(DataType::Bytea, "col1")]);
        let encoder = BytesEncoder::new(schema, 0);

        let row = OwnedRow::new(vec![Some(ScalarImpl::Bytea(b"some_bytes".to_vec().into()))]);
        assert_eq!(
            encoder.encode_cols(&row, std::iter::once(0)).unwrap(),
            b"some_bytes".to_vec()
        );

        let row = OwnedRow::new(vec![None]);
        assert_eq!(
            encoder.encode_cols(&row, std::iter::once(0)).unwrap(),
            Vec::<u8>::new()
        );

        let schema = Schema::new(vec![Field::with_name(DataType::Int16, "col1")]);
        let encoder = BytesEncoder::new(schema, 0);
        let row = OwnedRow::new(vec![Some(ScalarImpl::Int16(123))]);
        assert!(encoder.encode_cols(&row, std::iter::once(0)).is_err());
    }
}

```

## High-Level Overview

This file (`bytes.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 102
- Total characters: 3220
- Identifiers found: 34

### Extracted Identifiers

The following 34 identifiers were extracted from this file:

- `Bytea`
- `BytesEncoder`
- `DataType`
- `Encode`
- `Err`
- `Int16`
- `Output`
- `OwnedRow`
- `RisingWave`
- `RowEncoder`
- `ScalarImpl`
- `SinkError`
- `Some`
- `assert_eq`
- `cfg`
- `col_index`
- `col_indices`
- `data_type`
- `datum_at`
- `encode_cols`
- `from_ref`
- `into`
- `into_bytea`
- `is_err`
- `new`
- `once`
- `risingwave_common`
- `scalar_impl`
- `schema`
- `some_bytes`
- `test_bytes_encoder_ser_bytes`
- `to_vec`
- `unwrap`
- `with_name`

## Code Structure

### Functions/Methods (5 found)

- `new()`
- `schema()`
- `col_indices()`
- `encode_cols()`
- `test_bytes_encoder_ser_bytes()`

### Types/Classes (1 found)

- `BytesEncoder`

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

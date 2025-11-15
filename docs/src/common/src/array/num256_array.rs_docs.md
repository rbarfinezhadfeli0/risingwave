# Documentation: num256_array.rs

## File Metadata
- **Path:** `src/common/src/array/num256_array.rs`
- **Type:** .rs
- **Size:** 6872 characters, 215 lines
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

use std::io::{Cursor, Read};

use ethnum::I256;
use risingwave_common_estimate_size::EstimateSize;
use risingwave_pb::common::Buffer;
use risingwave_pb::common::buffer::CompressionType;
use risingwave_pb::data::PbArray;

use crate::array::{Array, ArrayBuilder, ArrayImpl, ArrayResult};
use crate::bitmap::{Bitmap, BitmapBuilder};
use crate::types::{DataType, Int256, Int256Ref, Scalar};

#[derive(Debug, Clone, EstimateSize)]
pub struct Int256ArrayBuilder {
    bitmap: BitmapBuilder,
    data: Vec<I256>,
}

#[derive(Debug, Clone, PartialEq, EstimateSize)]
pub struct Int256Array {
    bitmap: Bitmap,
    data: Box<[I256]>,
}

#[rustfmt::skip]
macro_rules! impl_array_for_num256 {
    (
        $array:ty,
        $array_builder:ty,
        $scalar:ident,
        $scalar_ref:ident < $gen:tt > ,
        $variant_name:ident
    ) => {
        impl Array for $array {
            type Builder = $array_builder;
            type OwnedItem = $scalar;
            type RefItem<$gen> = $scalar_ref<$gen>;

            unsafe fn raw_value_at_unchecked(&self, idx: usize) -> Self::RefItem<'_> { unsafe {
                $scalar_ref(self.data.get_unchecked(idx))
            }}

            fn len(&self) -> usize {
                self.data.len()
            }

            fn to_protobuf(&self) -> PbArray {
                let mut output_buffer = Vec::<u8>::with_capacity(self.len() * $scalar::size());

                for v in self.iter() {
                    v.map(|node| node.to_protobuf(&mut output_buffer));
                }

                let buffer = Buffer {
                    compression: CompressionType::None as i32,
                    body: output_buffer,
                };

                PbArray {
                    null_bitmap: Some(self.null_bitmap().to_protobuf()),
                    values: vec![buffer],
                    array_type: $scalar::array_type() as i32,
                    struct_array_data: None,
                    list_array_data: None,
                }
            }

            fn null_bitmap(&self) -> &Bitmap {
                &self.bitmap
            }

            fn into_null_bitmap(self) -> Bitmap {
                self.bitmap
            }

            fn set_bitmap(&mut self, bitmap: Bitmap) {
                self.bitmap = bitmap;
            }

            fn data_type(&self) -> DataType {
                DataType::$variant_name
            }
        }

        impl ArrayBuilder for $array_builder {
            type ArrayType = $array;

            fn new(capacity: usize) -> Self {
                Self {
                    bitmap: BitmapBuilder::with_capacity(capacity),
                    data: Vec::with_capacity(capacity),
                }
            }

            fn with_type(capacity: usize, ty: DataType) -> Self {
                assert_eq!(ty, DataType::$variant_name);
                Self::new(capacity)
            }

            fn append_n(
                &mut self,
                n: usize,
                value: Option<<Self::ArrayType as Array>::RefItem<'_>>,
            ) {
                match value {
                    Some(x) => {
                        self.bitmap.append_n(n, true);
                        self.data
                            .extend(std::iter::repeat(x).take(n).map(|x| x.0.clone()));
                    }
                    None => {
                        self.bitmap.append_n(n, false);
                        self.data
                            .extend(std::iter::repeat($scalar::default().into_inner()).take(n));
                    }
                }
            }

            fn append_array(&mut self, other: &Self::ArrayType) {
                for bit in other.bitmap.iter() {
                    self.bitmap.append(bit);
                }
                self.data.extend_from_slice(&other.data);
            }

            fn pop(&mut self) -> Option<()> {
                self.data.pop().map(|_| self.bitmap.pop().unwrap())
            }

            fn len(&self) -> usize {
                self.bitmap.len()
            }

            fn finish(self) -> Self::ArrayType {
                Self::ArrayType {
                    bitmap: self.bitmap.finish(),
                    data: self.data.into(),
                }
            }
        }

        impl<$gen> FromIterator<Option<$scalar_ref<$gen>>> for $array {
            fn from_iter<T: IntoIterator<Item = Option<$scalar_ref<$gen>>>>(iter: T) -> Self {
                let iter = iter.into_iter();
                let mut builder = <Self as Array>::Builder::new(iter.size_hint().0);
                for i in iter {
                    builder.append(i);
                }
                builder.finish()
            }
        }

        impl $array {
            pub fn from_protobuf(array: &PbArray, cardinality: usize) -> ArrayResult<ArrayImpl> {
                ensure!(
                    array.get_values().len() == 1,
                    "Must have only 1 buffer in array"
                );

                let buf = array.get_values()[0].get_body().as_slice();

                let mut builder = <$array_builder>::new(cardinality);
                let bitmap: Bitmap = array.get_null_bitmap()?.into();
                let mut cursor = Cursor::new(buf);
                for not_null in bitmap.iter() {
                    if not_null {
                        let mut buf = [0u8; $scalar::size()];
                        cursor.read_exact(&mut buf)?;
                        let item = <$scalar>::from_be_bytes(buf);
                        builder.append(Some(item.as_scalar_ref()));
                    } else {
                        builder.append(None);
                    }
                }
                let arr = builder.finish();
                ensure_eq!(arr.len(), cardinality);

                Ok(arr.into())
            }
        }
    };
}

impl_array_for_num256!(
    Int256Array,
    Int256ArrayBuilder,
    Int256,
    Int256Ref<'a>,
    Int256
);

impl FromIterator<Int256> for Int256Array {
    fn from_iter<I: IntoIterator<Item = Int256>>(iter: I) -> Self {
        let data: Box<[I256]> = iter.into_iter().map(|i| *i.0).collect();
        Int256Array {
            bitmap: Bitmap::ones(data.len()),
            data,
        }
    }
}

```

## High-Level Overview

This file (`num256_array.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 215
- Total characters: 6872
- Identifiers found: 74

### Extracted Identifiers

The following 74 identifiers were extracted from this file:

- `ArrayBuilder`
- `ArrayImpl`
- `ArrayResult`
- `ArrayType`
- `BitmapBuilder`
- `Builder`
- `CompressionType`
- `DataType`
- `EstimateSize`
- `FromIterator`
- `Int256Array`
- `Int256ArrayBuilder`
- `IntoIterator`
- `OwnedItem`
- `PartialEq`
- `PbArray`
- `RefItem`
- `RisingWave`
- `Some`
- `append`
- `append_array`
- `append_n`
- `array_builder`
- `array_type`
- `as_scalar_ref`
- `as_slice`
- `assert_eq`
- `clone`
- `collect`
- `data_type`
- `default`
- `derive`
- `ensure_eq`
- `extend`
- `extend_from_slice`
- `finish`
- `from_be_bytes`
- `from_iter`
- `from_protobuf`
- `get_body`
- `get_null_bitmap`
- `get_unchecked`
- `get_values`
- `into`
- `into_inner`
- `into_iter`
- `into_null_bitmap`
- `iter`
- `len`
- `list_array_data`

_(... and 24 more)_

## Code Structure

### Functions/Methods (17 found)

- `raw_value_at_unchecked()`
- `len()`
- `to_protobuf()`
- `null_bitmap()`
- `into_null_bitmap()`
- `set_bitmap()`
- `data_type()`
- `new()`
- `with_type()`
- `append_n()`
- `append_array()`
- `pop()`
- `len()`
- `finish()`
- `from_iter()`
- `from_protobuf()`
- `from_iter()`

### Types/Classes (2 found)

- `Int256ArrayBuilder`
- `Int256Array`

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

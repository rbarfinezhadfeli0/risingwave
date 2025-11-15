# Documentation: read.rs

## File Metadata
- **Path:** `src/storage/hummock_trace/src/read.rs`
- **Type:** .rs
- **Size:** 6947 characters, 221 lines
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

use std::io::Read;

use bincode::{config, decode_from_std_read};
use byteorder::{BigEndian, ReadBytesExt};
#[cfg(test)]
use mockall::automock;

use crate::error::{Result, TraceError};
use crate::{MAGIC_BYTES, Record};
#[cfg_attr(test, automock)]
pub trait TraceReader {
    fn read(&mut self) -> Result<Record>;
    fn read_n(&mut self, n: usize) -> Result<Vec<Record>> {
        let mut ops = Vec::with_capacity(n);
        for _ in 0..n {
            let op = self.read()?;
            ops.push(op);
        }
        Ok(ops)
    }
}
/// Deserializer decodes a record from memory
#[cfg_attr(test, automock)]
pub trait Deserializer<R: Read> {
    /// consumes the reader and deserialize a record
    fn deserialize(&self, reader: &mut R) -> Result<Record>;
}

/// Decodes bincode format serialized data
pub struct BincodeDeserializer;

impl<R: Read> Deserializer<R> for BincodeDeserializer {
    fn deserialize(&self, reader: &mut R) -> Result<Record> {
        let record = decode_from_std_read(reader, config::standard())?;
        Ok(record)
    }
}

pub struct TraceReaderImpl<R: Read, D: Deserializer<R>> {
    reader: R,
    deserializer: D,
}

impl<R: Read, D: Deserializer<R>> TraceReaderImpl<R, D> {
    pub fn try_new(mut reader: R, deserializer: D) -> Result<Self> {
        // Read the 32-bit unsigned integer from the reader using the BigEndian byte order.
        let magic_bytes = reader.read_u32::<BigEndian>()?;

        // Check if the magic bytes match the expected value.
        if magic_bytes != MAGIC_BYTES {
            Err(TraceError::MagicBytes {
                expected: MAGIC_BYTES,
                found: magic_bytes,
            })
        } else {
            // Return the TraceReaderImpl instance containing the reader and deserializer.
            Ok(Self {
                reader,
                deserializer,
            })
        }
    }
}

impl<R: Read> TraceReaderImpl<R, BincodeDeserializer> {
    pub fn new_bincode(reader: R) -> Result<Self> {
        let deserializer = BincodeDeserializer {};
        Self::try_new(reader, deserializer)
    }
}

impl<R: Read, D: Deserializer<R>> TraceReader for TraceReaderImpl<R, D> {
    fn read(&mut self) -> Result<Record> {
        self.deserializer.deserialize(&mut self.reader)
    }
}

#[cfg(test)]
mod test {
    use std::io::{Cursor, Read, Result, Write};
    use std::mem::size_of;

    use bincode::config::{self};
    use bincode::encode_to_vec;
    use bytes::Bytes;
    use mockall::mock;
    use risingwave_pb::common::Status;
    use risingwave_pb::meta::SubscribeResponse;

    use super::{TraceReader, TraceReaderImpl};
    use crate::{
        BincodeDeserializer, Deserializer, MAGIC_BYTES, MockDeserializer, Operation, Record,
        TracedReadOptions, TracedSubResp,
    };

    mock! {
        Reader{}
        impl Read for Reader{
            fn read(&mut self, buf: &mut [u8]) -> Result<usize>;
        }
    }

    #[test]
    fn test_bincode_deserialize() {
        let deserializer = BincodeDeserializer {};
        let op = Operation::get(
            Bytes::from(vec![5, 5, 15, 6]),
            Some(7564),
            TracedReadOptions::for_test(0),
        );
        let expected = Record::new_local_none(54433, op);

        let mut buf = Cursor::new(Vec::new());

        let record_bytes = encode_to_vec(expected.clone(), config::standard()).unwrap();
        let _ = buf.write(&record_bytes).unwrap();

        buf.set_position(0);

        let actual = deserializer.deserialize(&mut buf).unwrap();

        assert_eq!(expected, actual);
    }
    #[test]
    fn test_bincode_serialize_resp() {
        let deserializer = BincodeDeserializer {};
        let resp = TracedSubResp(SubscribeResponse {
            status: Some(Status {
                code: 0,
                message: "abc".to_owned(),
            }),
            info: None,
            operation: 1,
            version: 100,
        });
        let op = Operation::MetaMessage(Box::new(resp));
        let expected = Record::new_local_none(123, op);

        let mut buf = Cursor::new(Vec::new());

        let record_bytes = encode_to_vec(expected.clone(), config::standard()).unwrap();
        let _ = buf.write(&record_bytes).unwrap();
        buf.set_position(0);

        let actual = deserializer.deserialize(&mut buf).unwrap();

        assert_eq!(expected, actual);
    }
    #[test]
    fn test_bincode_deserialize_many() {
        let count = 5000;
        let mut buf = Cursor::new(Vec::new());
        let mut records = Vec::new();

        for i in 0..count {
            let key = Bytes::from(format!("key{}", i).as_bytes().to_vec());
            let value = Bytes::from(format!("value{}", i).as_bytes().to_vec());
            let op = Operation::insert(key, value, None);
            let record = Record::new_local_none(i, op);
            records.push(record.clone());
            let record_bytes = encode_to_vec(record.clone(), config::standard()).unwrap();
            let _ = buf.write(&record_bytes).unwrap();
        }

        buf.set_position(0);
        let deserializer = BincodeDeserializer {};

        for expected in records {
            let actual = deserializer.deserialize(&mut buf).unwrap();
            assert_eq!(expected, actual);
        }

        assert!(deserializer.deserialize(&mut buf).is_err());
        // https://github.com/rust-lang/rust/pull/109174
        assert!(buf.split().1.is_empty());
    }

    #[test]
    fn test_read_records() {
        let count = 5000;
        let mut mock_reader = MockReader::new();
        let mut mock_deserializer = MockDeserializer::new();

        mock_reader.expect_read().times(1).returning(|b| {
            b.clone_from_slice(&MAGIC_BYTES.to_be_bytes());
            Ok(size_of::<u32>())
        });

        mock_reader.expect_read().returning(|b| Ok(b.len()));

        let expected = Record::new_local_none(0, Operation::Finish);
        let return_expected = expected.clone();

        mock_deserializer
            .expect_deserialize()
            .times(count)
            .returning(move |_| Ok(return_expected.clone()));

        let mut trace_reader = TraceReaderImpl::try_new(mock_reader, mock_deserializer).unwrap();

        for _ in 0..count {
            let actual = trace_reader.read().unwrap();
            assert_eq!(expected, actual);
        }
    }
}

```

## High-Level Overview

This file (`read.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 221
- Total characters: 6947
- Identifiers found: 65

### Extracted Identifiers

The following 65 identifiers were extracted from this file:

- `BigEndian`
- `BincodeDeserializer`
- `Deserializer`
- `Err`
- `MagicBytes`
- `MetaMessage`
- `MockDeserializer`
- `MockReader`
- `ReadBytesExt`
- `RisingWave`
- `Some`
- `SubscribeResponse`
- `TraceError`
- `TraceReader`
- `TraceReaderImpl`
- `TracedReadOptions`
- `TracedSubResp`
- `as_bytes`
- `assert_eq`
- `cfg`
- `cfg_attr`
- `clone`
- `clone_from_slice`
- `decode_from_std_read`
- `deserialize`
- `encode_to_vec`
- `expect_deserialize`
- `expect_read`
- `for_test`
- `from`
- `get`
- `insert`
- `is_empty`
- `is_err`
- `len`
- `magic_bytes`
- `mock_deserializer`
- `mock_reader`
- `new`
- `new_bincode`
- `new_local_none`
- `push`
- `read`
- `read_n`
- `record_bytes`
- `return_expected`
- `returning`
- `risingwave_pb`
- `set_position`
- `size_of`

_(... and 15 more)_

## Code Structure

### Functions/Methods (12 found)

- `read()`
- `read_n()`
- `deserialize()`
- `deserialize()`
- `try_new()`
- `new_bincode()`
- `read()`
- `read()`
- `test_bincode_deserialize()`
- `test_bincode_serialize_resp()`
- `test_bincode_deserialize_many()`
- `test_read_records()`

### Types/Classes (4 found)

- `TraceReader`
- `Deserializer`
- `BincodeDeserializer`
- `TraceReaderImpl`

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

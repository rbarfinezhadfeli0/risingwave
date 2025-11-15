# Documentation: data.proto

## File Metadata
- **Path:** `proto/data.proto`
- **Type:** .proto
- **Size:** 3343 characters, 158 lines
- **Language:** PROTO

## Original Source

```proto
syntax = "proto3";

package data;

import "common.proto";

option java_package = "com.risingwave.proto";
option optimize_for = SPEED;

message Interval {
  int32 months = 1;
  int32 days = 2;
  int64 usecs = 3;
}

message DataType {
  enum IntervalType {
    UNSPECIFIED = 0;
    YEAR = 1;
    MONTH = 2;
    DAY = 3;
    HOUR = 4;
    MINUTE = 5;
    SECOND = 6;
    YEAR_TO_MONTH = 7;
    DAY_TO_HOUR = 8;
    DAY_TO_MINUTE = 9;
    DAY_TO_SECOND = 10;
    HOUR_TO_MINUTE = 11;
    HOUR_TO_SECOND = 12;
    MINUTE_TO_SECOND = 13;
  }
  enum TypeName {
    TYPE_UNSPECIFIED = 0;
    INT16 = 1;
    INT32 = 2;
    INT64 = 3;
    FLOAT = 4;
    DOUBLE = 5;
    BOOLEAN = 6;
    VARCHAR = 7;
    DECIMAL = 8;
    TIME = 9;
    TIMESTAMP = 10;
    INTERVAL = 11;
    DATE = 12;
    // Timestamp type with timezone
    TIMESTAMPTZ = 13;
    STRUCT = 15;
    LIST = 16;
    BYTEA = 17;
    JSONB = 18;
    SERIAL = 19;
    INT256 = 20;
    MAP = 21;
  }
  TypeName type_name = 1;
  // Data length for char.
  // Max data length for varchar.
  // Precision for time, decimal.
  uint32 precision = 2;
  // Scale for decimal.
  uint32 scale = 3;
  bool is_nullable = 4;
  IntervalType interval_type = 5;
  // For struct type, it represents all the fields in the struct.
  // For list type it only contains 1 element which is the inner item type of the List.
  // For example, `ARRAY<INTEGER>` will be represented as `vec![DataType::Int32]`.
  repeated DataType field_type = 6;
  // Name of the fields if it is a struct type. For other types it will be empty.
  repeated string field_names = 7;
  // Id of the fields if it is a struct type. Used in serialization for nested-schema evolution purposes.
  //
  // Empty if either:
  // - it is not a struct type
  // - it is not within a table schema (`ColumnDesc`)
  // - it was persisted in an old version.
  repeated int32 field_ids = 8;
}

message StructArrayData {
  repeated Array children_array = 1;
  repeated DataType children_type = 2;
}

message ListArrayData {
  repeated uint32 offsets = 1;
  Array value = 2;
  DataType value_type = 3;
}

enum ArrayType {
  UNSPECIFIED = 0;
  INT16 = 1;
  INT32 = 2;
  INT64 = 3;
  FLOAT32 = 4;
  FLOAT64 = 5;
  UTF8 = 6;
  BOOL = 7;
  DECIMAL = 8;
  DATE = 9;
  TIME = 10;
  TIMESTAMP = 11;
  TIMESTAMPTZ = 19;
  INTERVAL = 12;
  STRUCT = 13;
  LIST = 14;
  BYTEA = 15;
  JSONB = 16;
  SERIAL = 17;
  INT256 = 18;
  MAP = 20;
}

message Array {
  ArrayType array_type = 1;
  common.Buffer null_bitmap = 2;
  repeated common.Buffer values = 3;
  StructArrayData struct_array_data = 4;
  ListArrayData list_array_data = 5;
}

message Datum {
  // bool array/bitmap: one byte, 0 for false (null), non-zero for true (non-null)
  // integer, float,  double: big-endianness
  // interval: encoded to (months, days, milliseconds), big-endianness
  // varchar: encoded accorded to encoding, currently only utf8 is supported.
  bytes body = 1;
}

message DataChunk {
  uint32 cardinality = 1;
  repeated Array columns = 2;
}

enum Op {
  OP_UNSPECIFIED = 0;
  INSERT = 1;
  DELETE = 2;
  UPDATE_INSERT = 3;
  UPDATE_DELETE = 4;
}

message StreamChunk {
  // for Array::from_protobuf(), may not need later
  uint32 cardinality = 1;
  repeated Op ops = 2;
  repeated Array columns = 3;
}

message Epoch {
  uint64 curr = 1;
  uint64 prev = 2;
}

message Terminate {}

```

## High-Level Overview

This file (`data.proto`) is part of the RisingWave repository.

### Protocol Buffer Definition

This is a Protocol Buffer (protobuf) definition file. Protobuf is a language-neutral, platform-neutral extensible mechanism for serializing structured data.

## Detailed Analysis

### File Statistics
- Total lines: 158
- Total characters: 3343
- Identifiers found: 30

### Extracted Identifiers

The following 30 identifiers were extracted from this file:

- `ArrayType`
- `ColumnDesc`
- `DataChunk`
- `DataType`
- `IntervalType`
- `ListArrayData`
- `StreamChunk`
- `StructArrayData`
- `TypeName`
- `array_type`
- `children_array`
- `children_type`
- `false`
- `field_ids`
- `field_names`
- `field_type`
- `from_protobuf`
- `interval_type`
- `is_nullable`
- `java_package`
- `list_array_data`
- `null_bitmap`
- `optimize_for`
- `schema`
- `struct_array_data`
- `true`
- `type`
- `type_name`
- `value_type`
- `with`

## Code Structure

### Messages (10 found)

- `Interval`
- `DataType`
- `StructArrayData`
- `ListArrayData`
- `Array`
- `Datum`
- `DataChunk`
- `StreamChunk`
- `Epoch`
- `Terminate`

### Enums (4 found)

- `IntervalType`
- `TypeName`
- `ArrayType`
- `Op`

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

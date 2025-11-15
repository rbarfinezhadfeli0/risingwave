# Documentation: CassandraUtil.java

## File Metadata
- **Path:** `java/connector-node/risingwave-sink-cassandra/src/main/java/com/risingwave/connector/CassandraUtil.java`
- **Type:** .java
- **Size:** 7823 characters, 175 lines
- **Language:** JAVA

## Original Source

```java
/*
 * Copyright 2025 RisingWave Labs
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

package com.risingwave.connector;

import com.datastax.oss.driver.api.core.CqlIdentifier;
import com.datastax.oss.driver.api.core.data.CqlDuration;
import com.datastax.oss.driver.api.core.metadata.schema.ColumnMetadata;
import com.risingwave.connector.api.ColumnDesc;
import com.risingwave.proto.Data.DataType;
import com.risingwave.proto.Data.DataType.TypeName;
import io.grpc.Status;
import java.nio.ByteBuffer;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

public class CassandraUtil {
    private static int getCorrespondingCassandraType(DataType dataType) {
        switch (dataType.getTypeName()) {
            case INT16:
                return com.datastax.oss.protocol.internal.ProtocolConstants.DataType.SMALLINT;
            case INT32:
                return com.datastax.oss.protocol.internal.ProtocolConstants.DataType.INT;
            case INT64:
                return com.datastax.oss.protocol.internal.ProtocolConstants.DataType.BIGINT;
            case FLOAT:
                return com.datastax.oss.protocol.internal.ProtocolConstants.DataType.FLOAT;
            case DOUBLE:
                return com.datastax.oss.protocol.internal.ProtocolConstants.DataType.DOUBLE;
            case BOOLEAN:
                return com.datastax.oss.protocol.internal.ProtocolConstants.DataType.BOOLEAN;
            case VARCHAR:
                return com.datastax.oss.protocol.internal.ProtocolConstants.DataType.VARCHAR;
            case DECIMAL:
                return com.datastax.oss.protocol.internal.ProtocolConstants.DataType.DECIMAL;
            case TIMESTAMP:
                throw Status.INVALID_ARGUMENT
                        .withDescription(
                                "cassandra does not have a type corresponding to naive timestamp")
                        .asRuntimeException();
            case TIMESTAMPTZ:
                return com.datastax.oss.protocol.internal.ProtocolConstants.DataType.TIMESTAMP;
            case DATE:
                return com.datastax.oss.protocol.internal.ProtocolConstants.DataType.DATE;
            case TIME:
                return com.datastax.oss.protocol.internal.ProtocolConstants.DataType.TIME;
            case BYTEA:
                return com.datastax.oss.protocol.internal.ProtocolConstants.DataType.BLOB;
            case LIST:
            case STRUCT:
                throw Status.UNIMPLEMENTED
                        .withDescription(String.format("not support %s now", dataType))
                        .asRuntimeException();
            case INTERVAL:
                return com.datastax.oss.protocol.internal.ProtocolConstants.DataType.DURATION;
            default:
                throw Status.INVALID_ARGUMENT
                        .withDescription("unspecified type" + dataType)
                        .asRuntimeException();
        }
    }

    public static void checkSchema(
            List<ColumnDesc> columnDescs,
            Map<CqlIdentifier, ColumnMetadata> cassandraColumnDescMap) {
        if (columnDescs.size() > cassandraColumnDescMap.size()) {
            throw Status.FAILED_PRECONDITION
                    .withDescription(
                            "The columns of the sink must be equal to or a superset of the target table's columns.")
                    .asRuntimeException();
        }
        for (ColumnDesc columnDesc : columnDescs) {
            CqlIdentifier cql = CqlIdentifier.fromInternal(columnDesc.getName());
            if (!cassandraColumnDescMap.containsKey(cql)) {
                throw Status.FAILED_PRECONDITION
                        .withDescription(
                                String.format(
                                        "Name mismatch. Column `%s` on RisingWave side is not found on Cassandra side.",
                                        columnDesc.getName()))
                        .asRuntimeException();
            }
            if (cassandraColumnDescMap.get(cql).getType().getProtocolCode()
                    != getCorrespondingCassandraType(columnDesc.getDataType())) {
                throw Status.FAILED_PRECONDITION
                        .withDescription(
                                String.format(
                                        "Data type mismatch for column `%s`. Cassandra side: `%s`, RisingWave side: `%s`.",
                                        columnDesc.getName(),
                                        cassandraColumnDescMap.get(cql),
                                        columnDesc.getDataType().getTypeName()))
                        .asRuntimeException();
            }
        }
    }

    public static void checkPrimaryKey(
            List<ColumnMetadata> cassandraColumnMetadatas, List<String> columnMetadatas) {
        if (cassandraColumnMetadatas.size() != columnMetadatas.size()) {
            throw Status.FAILED_PRECONDITION
                    .withDescription("Primary key length mismatch.")
                    .asRuntimeException();
        }
        Set<String> cassandraColumnsSet =
                cassandraColumnMetadatas.stream()
                        .map((a) -> a.getName().toString())
                        .collect(Collectors.toSet());
        for (String columnMetadata : columnMetadatas) {
            if (!cassandraColumnsSet.contains(columnMetadata)) {
                throw Status.FAILED_PRECONDITION
                        .withDescription(
                                String.format(
                                        "Primary key mismatch. Primary key `%s` on RisingWave side is not found on Cassandra side",
                                        columnMetadata))
                        .asRuntimeException();
            }
        }
    }

    public static Object convertRow(Object value, TypeName typeName) {
        switch (typeName) {
            case INT16:
            case INT32:
            case INT64:
            case FLOAT:
            case DOUBLE:
            case BOOLEAN:
            case VARCHAR:
            case DECIMAL:
            case DATE:
            case TIME:
                return value;
            case TIMESTAMP:
                throw Status.INVALID_ARGUMENT
                        .withDescription(
                                "cassandra does not have a type corresponding to naive timestamp")
                        .asRuntimeException();
            case TIMESTAMPTZ:
                return ((OffsetDateTime) value).toInstant();
            case INTERVAL:
                return CqlDuration.from((String) value);
            case BYTEA:
                return ByteBuffer.wrap((byte[]) value);
            case LIST:
            case STRUCT:
                throw Status.UNIMPLEMENTED
                        .withDescription(String.format("not support %s now", typeName))
                        .asRuntimeException();
            default:
                throw Status.INVALID_ARGUMENT
                        .withDescription("unspecified type" + typeName)
                        .asRuntimeException();
        }
    }

    public static String convertCQLIdentifiers(String identifier) {
        return "\"" + identifier + "\"";
    }
}

```

## High-Level Overview

This file (`CassandraUtil.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 175
- Total characters: 7823
- Identifiers found: 42

### Extracted Identifiers

The following 42 identifiers were extracted from this file:

- `ByteBuffer`
- `CassandraUtil`
- `ColumnDesc`
- `ColumnMetadata`
- `CqlDuration`
- `CqlIdentifier`
- `DataType`
- `OffsetDateTime`
- `ProtocolConstants`
- `RisingWave`
- `TypeName`
- `asRuntimeException`
- `checkPrimaryKey`
- `checkSchema`
- `collect`
- `contains`
- `containsKey`
- `convertCQLIdentifiers`
- `convertRow`
- `corresponding`
- `for`
- `format`
- `from`
- `fromInternal`
- `get`
- `getCorrespondingCassandraType`
- `getDataType`
- `getName`
- `getProtocolCode`
- `getType`
- `getTypeName`
- `map`
- `mismatch`
- `return`
- `size`
- `stream`
- `switch`
- `toInstant`
- `toSet`
- `toString`
- `withDescription`
- `wrap`

## Code Structure

### Functions/Methods (71 found)

- `0()`
- `getCorrespondingCassandraType()`
- `switch()`
- `getTypeName()`
- `withDescription()`
- `asRuntimeException()`
- `withDescription()`
- `format()`
- `asRuntimeException()`
- `withDescription()`
- `asRuntimeException()`
- `checkSchema()`
- `if()`
- `size()`
- `size()`
- `withDescription()`
- `asRuntimeException()`
- `for()`
- `fromInternal()`
- `getName()`
- `if()`
- `containsKey()`
- `withDescription()`
- `format()`
- `getName()`
- `asRuntimeException()`
- `if()`
- `get()`
- `getType()`
- `getProtocolCode()`

_(... and 41 more)_

### Types/Classes (1 found)

- `CassandraUtil`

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

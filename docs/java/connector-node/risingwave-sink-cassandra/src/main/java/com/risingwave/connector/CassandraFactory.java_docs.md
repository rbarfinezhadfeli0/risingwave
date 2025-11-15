# Documentation: CassandraFactory.java

## File Metadata
- **Path:** `java/connector-node/risingwave-sink-cassandra/src/main/java/com/risingwave/connector/CassandraFactory.java`
- **Type:** .java
- **Size:** 4178 characters, 100 lines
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

import com.datastax.oss.driver.api.core.CqlSession;
import com.datastax.oss.driver.api.core.CqlSessionBuilder;
import com.datastax.oss.driver.api.core.cql.*;
import com.datastax.oss.driver.api.core.metadata.schema.TableMetadata;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.risingwave.connector.api.TableSchema;
import com.risingwave.connector.api.sink.SinkFactory;
import com.risingwave.connector.api.sink.SinkWriter;
import com.risingwave.connector.api.sink.SinkWriterV1;
import com.risingwave.proto.Catalog.SinkType;
import io.grpc.Status;
import java.net.InetSocketAddress;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class CassandraFactory implements SinkFactory {
    private static final Logger LOG = LoggerFactory.getLogger(CassandraFactory.class);

    public SinkWriter createWriter(TableSchema tableSchema, Map<String, String> tableProperties) {
        ObjectMapper mapper = new ObjectMapper();
        CassandraConfig config = mapper.convertValue(tableProperties, CassandraConfig.class);
        return new SinkWriterV1.Adapter(new CassandraSink(tableSchema, config));
    }

    @Override
    public void validate(
            TableSchema tableSchema, Map<String, String> tableProperties, SinkType sinkType) {
        ObjectMapper mapper = new ObjectMapper();
        mapper.configure(DeserializationFeature.FAIL_ON_MISSING_CREATOR_PROPERTIES, true);
        CassandraConfig config = mapper.convertValue(tableProperties, CassandraConfig.class);

        // 1. check url
        String url = config.getUrl();
        String[] hostPort = url.split(":");
        if (hostPort.length != 2) {
            throw new IllegalArgumentException(
                    "Invalid cassandraURL: expected `host:port`, got " + url);
        }
        // 2. check connection
        CqlSessionBuilder sessionBuilder =
                CqlSession.builder()
                        .addContactPoint(
                                new InetSocketAddress(hostPort[0], Integer.parseInt(hostPort[1])))
                        .withKeyspace(config.getKeyspace())
                        .withLocalDatacenter(config.getDatacenter());
        if (config.getUsername() != null && config.getPassword() != null) {
            sessionBuilder =
                    sessionBuilder.withAuthCredentials(config.getUsername(), config.getPassword());
        }
        CqlSession session = sessionBuilder.build();

        TableMetadata tableMetadata =
                session.getMetadata()
                        .getKeyspace(config.getKeyspace())
                        .get()
                        .getTable(config.getTable())
                        .get();
        CassandraUtil.checkSchema(tableSchema.getColumnDescs(), tableMetadata.getColumns());

        if (session.isClosed()) {
            throw Status.INVALID_ARGUMENT
                    .withDescription("Cannot connect to " + config.getUrl())
                    .asRuntimeException();
        }
        // 3. close client
        session.close();
        switch (sinkType) {
            case SINK_TYPE_UPSERT:
                CassandraUtil.checkPrimaryKey(
                        tableMetadata.getPrimaryKey(), tableSchema.getPrimaryKeys());
                break;
            case SINK_TYPE_APPEND_ONLY:
            case SINK_TYPE_FORCE_APPEND_ONLY:
                break;
            default:
                throw Status.INTERNAL.asRuntimeException();
        }
    }
}

```

## High-Level Overview

This file (`CassandraFactory.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 100
- Total characters: 4178
- Identifiers found: 50

### Extracted Identifiers

The following 50 identifiers were extracted from this file:

- `Adapter`
- `CassandraConfig`
- `CassandraFactory`
- `CassandraSink`
- `CassandraUtil`
- `CqlSession`
- `CqlSessionBuilder`
- `DeserializationFeature`
- `IllegalArgumentException`
- `InetSocketAddress`
- `LoggerFactory`
- `ObjectMapper`
- `RisingWave`
- `SinkFactory`
- `SinkType`
- `SinkWriter`
- `TableMetadata`
- `TableSchema`
- `addContactPoint`
- `asRuntimeException`
- `build`
- `builder`
- `checkPrimaryKey`
- `checkSchema`
- `close`
- `configure`
- `convertValue`
- `createWriter`
- `get`
- `getColumnDescs`
- `getColumns`
- `getDatacenter`
- `getKeyspace`
- `getLogger`
- `getMetadata`
- `getPassword`
- `getPrimaryKey`
- `getPrimaryKeys`
- `getTable`
- `getUrl`
- `getUsername`
- `isClosed`
- `parseInt`
- `split`
- `switch`
- `validate`
- `withAuthCredentials`
- `withDescription`
- `withKeyspace`
- `withLocalDatacenter`

## Code Structure

### Functions/Methods (51 found)

- `0()`
- `getLogger()`
- `createWriter()`
- `ObjectMapper()`
- `convertValue()`
- `Adapter()`
- `CassandraSink()`
- `validate()`
- `ObjectMapper()`
- `configure()`
- `convertValue()`
- `getUrl()`
- `split()`
- `if()`
- `IllegalArgumentException()`
- `builder()`
- `addContactPoint()`
- `InetSocketAddress()`
- `parseInt()`
- `withKeyspace()`
- `getKeyspace()`
- `withLocalDatacenter()`
- `getDatacenter()`
- `if()`
- `getUsername()`
- `getPassword()`
- `withAuthCredentials()`
- `getUsername()`
- `getPassword()`
- `build()`

_(... and 21 more)_

### Types/Classes (1 found)

- `CassandraFactory`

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

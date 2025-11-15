# Documentation: CassandraSink.java

## File Metadata
- **Path:** `java/connector-node/risingwave-sink-cassandra/src/main/java/com/risingwave/connector/CassandraSink.java`
- **Type:** .java
- **Size:** 11940 characters, 287 lines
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
import com.datastax.oss.driver.api.core.config.DefaultDriverOption;
import com.datastax.oss.driver.api.core.config.DriverConfigLoader;
import com.datastax.oss.driver.api.core.cql.*;
import com.risingwave.connector.api.TableSchema;
import com.risingwave.connector.api.sink.SinkRow;
import com.risingwave.connector.api.sink.SinkWriterBase;
import com.risingwave.proto.Data;
import com.risingwave.proto.Data.DataType.TypeName;
import io.grpc.Status;
import java.net.InetSocketAddress;
import java.util.*;
import java.util.stream.Collectors;
import java.util.stream.IntStream;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class CassandraSink extends SinkWriterBase {
    private static final Logger LOG = LoggerFactory.getLogger(CassandraSink.class);

    private final CqlSession session;
    private final List<SinkRow> updateRowCache = new ArrayList<>(1);
    private final HashMap<String, PreparedStatement> stmtMap;
    private final List<String> nonKeyColumns;
    private final BatchStatementBuilder batchBuilder;
    private final CassandraConfig config;

    public CassandraSink(TableSchema tableSchema, CassandraConfig config) {
        super(tableSchema);
        String url = config.getUrl();
        String[] hostPort = url.split(":");
        if (hostPort.length != 2) {
            throw new IllegalArgumentException(
                    "Invalid cassandraURL: expected `host:port`, got " + url);
        }

        DriverConfigLoader loader =
                DriverConfigLoader.programmaticBuilder()
                        .withInt(DefaultDriverOption.REQUEST_TIMEOUT, config.getRequestTimeoutMs())
                        .build();

        // check connection
        CqlSessionBuilder sessionBuilder =
                CqlSession.builder()
                        .withConfigLoader(loader)
                        .addContactPoint(
                                new InetSocketAddress(hostPort[0], Integer.parseInt(hostPort[1])))
                        .withKeyspace(config.getKeyspace())
                        .withLocalDatacenter(config.getDatacenter());
        if (config.getUsername() != null && config.getPassword() != null) {
            sessionBuilder =
                    sessionBuilder.withAuthCredentials(config.getUsername(), config.getPassword());
        }
        this.session = sessionBuilder.build();
        if (session.isClosed()) {
            throw Status.INVALID_ARGUMENT
                    .withDescription("Cannot connect to " + config.getUrl())
                    .asRuntimeException();
        }

        this.config = config;
        this.batchBuilder = BatchStatement.builder(DefaultBatchType.LOGGED);

        // fetch non-pk columns for prepared statements
        nonKeyColumns =
                Arrays.stream(tableSchema.getColumnNames())
                        // cassandra does not allow SET on primary keys
                        .filter(c -> !tableSchema.getPrimaryKeys().contains(c))
                        .collect(Collectors.toList());

        this.stmtMap = new HashMap<>();
        // prepare statement for insert
        this.stmtMap.put(
                "insert", session.prepare(createInsertStatement(config.getTable(), tableSchema)));
        if (config.getType().equals("upsert")) {
            // prepare statement for update-insert/update-delete
            this.stmtMap.put(
                    "update",
                    session.prepare(createUpdateStatement(config.getTable(), tableSchema)));

            // prepare the delete statement
            this.stmtMap.put(
                    "delete",
                    session.prepare(createDeleteStatement(config.getTable(), tableSchema)));
        }
    }

    @Override
    public void write(Iterator<SinkRow> rows) {
        if (this.config.getType().equals("append-only")) {
            write_append_only(rows);
        } else {
            write_upsert(rows);
        }
    }

    private void write_append_only(Iterator<SinkRow> rows) {
        while (rows.hasNext()) {
            SinkRow row = rows.next();
            Data.Op op = row.getOp();
            switch (op) {
                case INSERT:
                    batchBuilder.addStatement(bindInsertStatement(this.stmtMap.get("insert"), row));
                    break;
                case UPDATE_DELETE:
                    break;
                case UPDATE_INSERT:
                    break;
                case DELETE:
                    break;
                default:
                    throw Status.INTERNAL
                            .withDescription("Unknown operation: " + op)
                            .asRuntimeException();
            }
            tryCommit();
        }
    }

    private void write_upsert(Iterator<SinkRow> rows) {
        while (rows.hasNext()) {
            SinkRow row = rows.next();
            Data.Op op = row.getOp();
            switch (op) {
                case INSERT:
                    batchBuilder.addStatement(bindInsertStatement(this.stmtMap.get("insert"), row));
                    break;
                case UPDATE_DELETE:
                    updateRowCache.clear();
                    updateRowCache.add(row);
                    break;
                case UPDATE_INSERT:
                    SinkRow old = updateRowCache.remove(0);
                    if (old == null) {
                        throw Status.FAILED_PRECONDITION
                                .withDescription("UPDATE_INSERT without UPDATE_DELETE")
                                .asRuntimeException();
                    }
                    batchBuilder.addStatement(
                            bindUpdateInsertStatement(this.stmtMap.get("update"), old, row));
                    break;
                case DELETE:
                    batchBuilder.addStatement(bindDeleteStatement(this.stmtMap.get("delete"), row));
                    break;
                default:
                    throw Status.INTERNAL
                            .withDescription("Unknown operation: " + op)
                            .asRuntimeException();
            }
            tryCommit();
        }
    }

    private void tryCommit() {
        if (batchBuilder.getStatementsCount() >= config.getMaxBatchRows()) {
            sync();
        }
    }

    @Override
    public void sync() {
        try {
            session.execute(batchBuilder.build());
            batchBuilder.clearStatements();
        } catch (Exception e) {
            throw Status.INTERNAL.withDescription(e.getMessage()).asRuntimeException();
        }
    }

    @Override
    public void drop() {
        session.close();
    }

    private String createInsertStatement(String tableName, TableSchema tableSchema) {
        String[] columnNames = tableSchema.getColumnNames();
        String columnNamesString =
                Arrays.stream(columnNames)
                        .map(columnName -> CassandraUtil.convertCQLIdentifiers(columnName))
                        .collect(Collectors.joining(", "));
        String placeholdersString = String.join(", ", Collections.nCopies(columnNames.length, "?"));
        System.out.println(
                String.format(
                        "INSERT INTO %s (%s) VALUES (%s)",
                        tableName, columnNamesString, placeholdersString));
        return String.format(
                "INSERT INTO %s (%s) VALUES (%s)",
                tableName, columnNamesString, placeholdersString);
    }

    private String createUpdateStatement(String tableName, TableSchema tableSchema) {
        List<String> primaryKeys = tableSchema.getPrimaryKeys();
        String setClause = // cassandra does not allow SET on primary keys
                nonKeyColumns.stream()
                        .map(columnName -> CassandraUtil.convertCQLIdentifiers(columnName) + " = ?")
                        .collect(Collectors.joining(", "));
        String whereClause =
                primaryKeys.stream()
                        .map(columnName -> CassandraUtil.convertCQLIdentifiers(columnName) + " = ?")
                        .collect(Collectors.joining(" AND "));
        return String.format("UPDATE %s SET %s WHERE %s", tableName, setClause, whereClause);
    }

    private static String createDeleteStatement(String tableName, TableSchema tableSchema) {
        List<String> primaryKeys = tableSchema.getPrimaryKeys();
        String whereClause =
                primaryKeys.stream()
                        .map(columnName -> CassandraUtil.convertCQLIdentifiers(columnName) + " = ?")
                        .collect(Collectors.joining(" AND "));
        return String.format("DELETE FROM %s WHERE %s", tableName, whereClause);
    }

    private BoundStatement bindInsertStatement(PreparedStatement stmt, SinkRow row) {
        TableSchema schema = getTableSchema();
        return stmt.bind(
                IntStream.range(0, row.size())
                        .mapToObj(
                                (index) ->
                                        CassandraUtil.convertRow(
                                                row.get(index),
                                                schema.getColumnDescs()
                                                        .get(index)
                                                        .getDataType()
                                                        .getTypeName()))
                        .toArray());
    }

    private BoundStatement bindDeleteStatement(PreparedStatement stmt, SinkRow row) {
        TableSchema schema = getTableSchema();
        Map<String, TypeName> columnDescs = schema.getColumnTypes();
        return stmt.bind(
                getTableSchema().getPrimaryKeys().stream()
                        .map(
                                key ->
                                        CassandraUtil.convertRow(
                                                schema.getFromRow(key, row), columnDescs.get(key)))
                        .toArray());
    }

    private BoundStatement bindUpdateInsertStatement(
            PreparedStatement stmt, SinkRow updateRow, SinkRow insertRow) {
        TableSchema schema = getTableSchema();
        int numKeys = schema.getPrimaryKeys().size();
        int numNonKeys = updateRow.size() - numKeys;
        Map<String, TypeName> columnDescs = schema.getColumnTypes();
        Object[] values = new Object[numNonKeys + numKeys];

        // bind "SET" clause
        Iterator<String> nonKeyIter = nonKeyColumns.iterator();
        for (int i = 0; i < numNonKeys; i++) {
            String name = nonKeyIter.next();
            values[i] =
                    CassandraUtil.convertRow(
                            schema.getFromRow(name, insertRow), columnDescs.get(name));
        }

        // bind "WHERE" clause
        Iterator<String> keyIter = schema.getPrimaryKeys().iterator();
        for (int i = 0; i < numKeys; i++) {
            String name = keyIter.next();
            values[numNonKeys + i] =
                    CassandraUtil.convertRow(
                            schema.getFromRow(name, updateRow), columnDescs.get(name));
        }
        return stmt.bind(values);
    }
}

```

## High-Level Overview

This file (`CassandraSink.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 287
- Total characters: 11940
- Identifiers found: 109

### Extracted Identifiers

The following 109 identifiers were extracted from this file:

- `ArrayList`
- `BatchStatement`
- `BatchStatementBuilder`
- `BoundStatement`
- `CassandraConfig`
- `CassandraSink`
- `CassandraUtil`
- `CqlSession`
- `CqlSessionBuilder`
- `DataType`
- `DefaultBatchType`
- `DefaultDriverOption`
- `DriverConfigLoader`
- `HashMap`
- `IllegalArgumentException`
- `InetSocketAddress`
- `IntStream`
- `LoggerFactory`
- `PreparedStatement`
- `RisingWave`
- `SinkRow`
- `SinkWriterBase`
- `TableSchema`
- `TypeName`
- `VALUES`
- `add`
- `addContactPoint`
- `addStatement`
- `asRuntimeException`
- `bind`
- `bindDeleteStatement`
- `bindInsertStatement`
- `bindUpdateInsertStatement`
- `build`
- `builder`
- `catch`
- `clear`
- `clearStatements`
- `close`
- `collect`
- `contains`
- `convertCQLIdentifiers`
- `convertRow`
- `createDeleteStatement`
- `createInsertStatement`
- `createUpdateStatement`
- `drop`
- `equals`
- `execute`
- `filter`

_(... and 59 more)_

## Code Structure

### Functions/Methods (195 found)

- `0()`
- `getLogger()`
- `CassandraSink()`
- `super()`
- `getUrl()`
- `split()`
- `if()`
- `IllegalArgumentException()`
- `programmaticBuilder()`
- `withInt()`
- `getRequestTimeoutMs()`
- `build()`
- `builder()`
- `withConfigLoader()`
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
- `if()`
- `isClosed()`

_(... and 165 more)_

### Types/Classes (1 found)

- `CassandraSink`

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

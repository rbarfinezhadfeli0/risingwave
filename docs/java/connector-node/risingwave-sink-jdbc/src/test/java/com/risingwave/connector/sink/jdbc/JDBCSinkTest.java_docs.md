# Documentation: JDBCSinkTest.java

## File Metadata
- **Path:** `java/connector-node/risingwave-sink-jdbc/src/test/java/com/risingwave/connector/sink/jdbc/JDBCSinkTest.java`
- **Type:** .java
- **Size:** 13300 characters, 299 lines
- **Language:** JAVA

## Original Source

```java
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

package com.risingwave.connector.sink.jdbc;

import static org.junit.Assert.*;

import com.google.common.collect.Lists;
import com.risingwave.connector.JDBCSink;
import com.risingwave.connector.JDBCSinkConfig;
import com.risingwave.connector.api.TableSchema;
import com.risingwave.connector.api.sink.ArraySinkRow;
import com.risingwave.proto.Data;
import com.risingwave.proto.Data.DataType.TypeName;
import com.risingwave.proto.Data.Op;
import java.sql.*;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import org.junit.Test;
import org.testcontainers.containers.JdbcDatabaseContainer;
import org.testcontainers.containers.MySQLContainer;
import org.testcontainers.containers.PostgreSQLContainer;

public class JDBCSinkTest {
    private enum TestType {
        TestPg,
        TestMySQL,
    }

    private static final String pgCreateStmt =
            "CREATE TABLE %s (id INT PRIMARY KEY, v_varchar VARCHAR(255), v_date DATE, v_time TIME, v_timestamp TIMESTAMP, v_timestamptz TIMESTAMPTZ, v_jsonb JSONB, v_bytea BYTEA)";
    private static final String mysqlCreateStmt =
            "CREATE TABLE %s (id INT PRIMARY KEY, v_varchar VARCHAR(255), v_date DATE, v_time TIME(6), v_timestamp DATETIME(6), v_timestamptz TIMESTAMP(6), v_jsonb JSON, v_bytea BLOB)";

    static void createMockTable(String jdbcUrl, String tableName, TestType testType)
            throws SQLException {
        Connection conn = DriverManager.getConnection(jdbcUrl);
        conn.setAutoCommit(false);
        Statement stmt = conn.createStatement();
        stmt.execute("DROP TABLE IF EXISTS " + tableName);
        if (testType == TestType.TestPg) {
            stmt.execute(String.format(pgCreateStmt, tableName));
        } else {
            stmt.execute(String.format(mysqlCreateStmt, tableName));
        }
        conn.commit();
        conn.close();
    }

    static TableSchema getTestTableSchema() {
        return new TableSchema(
                Lists.newArrayList(
                        "id",
                        "v_varchar",
                        "v_date",
                        "v_time",
                        "v_timestamp",
                        "v_timestamptz",
                        "v_jsonb",
                        "v_bytea"),
                Lists.newArrayList(
                        Data.DataType.newBuilder().setTypeName(TypeName.INT32).build(),
                        Data.DataType.newBuilder().setTypeName(TypeName.VARCHAR).build(),
                        Data.DataType.newBuilder().setTypeName(TypeName.DATE).build(),
                        Data.DataType.newBuilder().setTypeName(TypeName.TIME).build(),
                        Data.DataType.newBuilder().setTypeName(TypeName.TIMESTAMP).build(),
                        Data.DataType.newBuilder().setTypeName(TypeName.TIMESTAMPTZ).build(),
                        Data.DataType.newBuilder().setTypeName(TypeName.JSONB).build(),
                        Data.DataType.newBuilder().setTypeName(TypeName.BYTEA).build()),
                Lists.newArrayList("id"));
    }

    static void testJDBCSync(JdbcDatabaseContainer<?> container, TestType testType)
            throws SQLException {
        String tableName = "test2";
        createMockTable(container.getJdbcUrl(), tableName, testType);
        JDBCSink sink =
                new JDBCSink(
                        new JDBCSinkConfig(container.getJdbcUrl(), tableName, "upsert"),
                        getTestTableSchema());
        assertEquals(tableName, sink.getTableName());
        Connection conn = DriverManager.getConnection(container.getJdbcUrl());

        sink.write(
                List.of(
                        new ArraySinkRow(
                                Op.INSERT,
                                1,
                                "Alice",
                                LocalDate.ofEpochDay(0),
                                LocalTime.of(0, 0, 0, 1000),
                                LocalDateTime.of(1970, 1, 1, 0, 0, 0, 1000),
                                OffsetDateTime.of(1970, 1, 1, 0, 0, 1, 1000, ZoneOffset.UTC),
                                "{\"key\": \"password\", \"value\": \"Singularity123\"}",
                                "I want to sleep".getBytes())));
        sink.barrier(true);

        Statement stmt = conn.createStatement();
        try (var rs = stmt.executeQuery(String.format("SELECT * FROM %s", tableName))) {
            int count;
            for (count = 0; rs.next(); ) {
                count++;
            }
            assertEquals(1, count);
        }

        sink.write(
                List.of(
                        new ArraySinkRow(
                                Op.INSERT,
                                2,
                                "Bob",
                                LocalDate.ofEpochDay(0),
                                LocalTime.of(0, 0, 0, 1000),
                                LocalDateTime.of(1970, 1, 1, 0, 0, 0, 1000),
                                OffsetDateTime.of(1970, 1, 1, 0, 0, 1, 1000, ZoneOffset.UTC),
                                "{\"key\": \"password\", \"value\": \"Singularity123\"}",
                                "I want to sleep".getBytes())));
        sink.barrier(true);
        try (var rs = stmt.executeQuery(String.format("SELECT * FROM %s", tableName))) {
            int count;
            for (count = 0; rs.next(); ) {
                count++;
            }
            assertEquals(2, count);
        }
        stmt.close();
        conn.close();

        sink.barrier(true);
        sink.drop();
    }

    static void testJDBCWrite(JdbcDatabaseContainer<?> container, TestType testType)
            throws SQLException {
        String tableName = "test1";
        createMockTable(container.getJdbcUrl(), tableName, testType);

        JDBCSink sink =
                new JDBCSink(
                        new JDBCSinkConfig(container.getJdbcUrl(), tableName, "upsert"),
                        getTestTableSchema());
        assertEquals(tableName, sink.getTableName());
        Connection conn = DriverManager.getConnection(container.getJdbcUrl());
        Statement stmt = conn.createStatement();

        sink.write(
                List.of(
                        new ArraySinkRow(
                                Op.INSERT,
                                1,
                                "Alice",
                                LocalDate.ofEpochDay(0),
                                LocalTime.of(0, 0, 0, 1000),
                                LocalDateTime.of(1970, 1, 1, 0, 0, 0, 1000),
                                OffsetDateTime.of(1970, 1, 1, 0, 0, 1, 1000, ZoneOffset.UTC),
                                "{\"key\": \"password\", \"value\": \"Singularity123\"}",
                                "I want to sleep".getBytes()),
                        new ArraySinkRow(
                                Op.INSERT,
                                2,
                                "Bob",
                                LocalDate.ofEpochDay(0),
                                LocalTime.of(0, 0, 0, 1000),
                                LocalDateTime.of(1970, 1, 1, 0, 0, 0, 1000),
                                OffsetDateTime.of(1970, 1, 1, 0, 0, 1, 1000, ZoneOffset.UTC),
                                "{\"key\": \"password\", \"value\": \"Singularity123\"}",
                                "I want to sleep".getBytes())));

        // chunk will commit after sink.write()
        try (var rs = stmt.executeQuery(String.format("SELECT COUNT(*) FROM %s", tableName))) {
            assertTrue(rs.next());
            assertEquals(2, rs.getInt(1));
        }

        sink.write(
                List.of(
                        new ArraySinkRow(
                                Op.UPDATE_DELETE,
                                1,
                                "Alice",
                                LocalDate.ofEpochDay(0),
                                LocalTime.of(0, 0, 0, 1000),
                                LocalDateTime.of(1970, 1, 1, 0, 0, 0, 1000),
                                OffsetDateTime.of(1970, 1, 1, 0, 0, 1, 1000, ZoneOffset.UTC),
                                "{\"key\": \"password\", \"value\": \"Singularity123\"}",
                                "I want to sleep".getBytes()),
                        new ArraySinkRow(
                                Op.UPDATE_INSERT,
                                1,
                                "Clare",
                                LocalDate.ofEpochDay(0),
                                LocalTime.of(0, 0, 0, 1000),
                                LocalDateTime.of(1970, 1, 1, 0, 0, 0, 1000),
                                OffsetDateTime.of(1970, 1, 1, 0, 0, 1, 1000, ZoneOffset.UTC),
                                "{\"key\": \"password\", \"value\": \"Singularity123123123123\"}",
                                "I want to eat".getBytes()),
                        new ArraySinkRow(
                                Op.DELETE,
                                2,
                                "Bob",
                                LocalDate.ofEpochDay(0),
                                LocalTime.of(0, 0, 0, 1000),
                                LocalDateTime.of(1970, 1, 1, 0, 0, 0, 1000),
                                OffsetDateTime.of(1970, 1, 1, 0, 0, 1, 1000, ZoneOffset.UTC),
                                "{\"key\": \"password\", \"value\": \"Singularity123\"}",
                                "I want to sleep".getBytes())));

        try (var rs = stmt.executeQuery(String.format("SELECT * FROM %s", tableName))) {
            assertTrue(rs.next());

            // check if rows are inserted
            assertEquals(1, rs.getInt(1));
            assertEquals("Clare", rs.getString(2));
            assertEquals(LocalDate.ofEpochDay(0), rs.getObject(3, LocalDate.class));
            assertEquals(LocalTime.of(0, 0, 0, 1000), rs.getObject(4, LocalTime.class));
            assertEquals(
                    LocalDateTime.of(1970, 1, 1, 0, 0, 0, 1000),
                    rs.getObject(5, LocalDateTime.class));
            assertEquals(
                    OffsetDateTime.of(1970, 1, 1, 0, 0, 1, 1000, ZoneOffset.UTC),
                    rs.getObject(6, OffsetDateTime.class).toInstant().atOffset(ZoneOffset.UTC));
            assertEquals(
                    "{\"key\": \"password\", \"value\": \"Singularity123123123123\"}",
                    rs.getString(7));
            assertEquals("I want to eat", new String(rs.getBytes(8)));
            assertFalse(rs.next());
        }

        sink.barrier(true);
        stmt.close();
        conn.close();
    }

    static void testJDBCDrop(JdbcDatabaseContainer<?> container, TestType testType)
            throws SQLException {
        String tableName = "test3";
        createMockTable(container.getJdbcUrl(), tableName, testType);

        JDBCSink sink =
                new JDBCSink(
                        new JDBCSinkConfig(container.getJdbcUrl(), tableName, "upsert"),
                        getTestTableSchema());
        assertEquals(tableName, sink.getTableName());
        Connection conn = sink.getConn();
        sink.drop();
        assertTrue(conn.isClosed());
    }

    @Test
    public void testPostgres() throws SQLException {
        PostgreSQLContainer pg =
                new PostgreSQLContainer<>("postgres:15-alpine")
                        .withDatabaseName("test")
                        .withUsername("postgres")
                        .withPassword("password")
                        .withDatabaseName("test_db")
                        .withUrlParam("user", "postgres")
                        .withUrlParam("password", "password");
        pg.start();
        testJDBCWrite(pg, TestType.TestPg);
        testJDBCSync(pg, TestType.TestPg);
        testJDBCDrop(pg, TestType.TestPg);
        pg.stop();
    }

    @Test
    public void testMySQL() throws SQLException {
        MySQLContainer mysql =
                new MySQLContainer<>("mysql:8.0")
                        .withDatabaseName("test")
                        .withUsername("postgres")
                        .withPassword("password")
                        .withDatabaseName("test_db")
                        .withUrlParam("user", "postgres")
                        .withUrlParam("password", "password");
        mysql.start();
        testJDBCWrite(mysql, TestType.TestMySQL);
        testJDBCSync(mysql, TestType.TestMySQL);
        testJDBCDrop(mysql, TestType.TestMySQL);
        mysql.stop();
    }
}

```

## High-Level Overview

This file (`JDBCSinkTest.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 299
- Total characters: 13300
- Identifiers found: 76

### Extracted Identifiers

The following 76 identifiers were extracted from this file:

- `ArraySinkRow`
- `COUNT`
- `DATETIME`
- `DataType`
- `DriverManager`
- `JDBCSink`
- `JDBCSinkConfig`
- `JDBCSinkTest`
- `JdbcDatabaseContainer`
- `LocalDate`
- `LocalDateTime`
- `LocalTime`
- `OffsetDateTime`
- `RisingWave`
- `String`
- `TIME`
- `TIMESTAMP`
- `TableSchema`
- `TestPg`
- `TestType`
- `TypeName`
- `VARCHAR`
- `ZoneOffset`
- `assertEquals`
- `assertFalse`
- `assertTrue`
- `atOffset`
- `barrier`
- `build`
- `close`
- `commit`
- `createMockTable`
- `createStatement`
- `drop`
- `execute`
- `executeQuery`
- `for`
- `format`
- `getBytes`
- `getConn`
- `getConnection`
- `getInt`
- `getJdbcUrl`
- `getObject`
- `getString`
- `getTableName`
- `getTestTableSchema`
- `isClosed`
- `newArrayList`
- `newBuilder`

_(... and 26 more)_

## Code Structure

### Functions/Methods (220 found)

- `0()`
- `s()`
- `VARCHAR()`
- `s()`
- `VARCHAR()`
- `TIME()`
- `DATETIME()`
- `TIMESTAMP()`
- `createMockTable()`
- `getConnection()`
- `setAutoCommit()`
- `createStatement()`
- `execute()`
- `if()`
- `execute()`
- `format()`
- `execute()`
- `format()`
- `commit()`
- `close()`
- `getTestTableSchema()`
- `TableSchema()`
- `newArrayList()`
- `newArrayList()`
- `newBuilder()`
- `setTypeName()`
- `build()`
- `newBuilder()`
- `setTypeName()`
- `build()`

_(... and 190 more)_

### Types/Classes (2 found)

- `JDBCSinkTest`
- `TestType`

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

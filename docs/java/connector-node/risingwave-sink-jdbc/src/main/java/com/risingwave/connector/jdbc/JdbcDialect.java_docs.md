# Documentation: JdbcDialect.java

## File Metadata
- **Path:** `java/connector-node/risingwave-sink-jdbc/src/main/java/com/risingwave/connector/jdbc/JdbcDialect.java`
- **Type:** .java
- **Size:** 4584 characters, 118 lines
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

package com.risingwave.connector.jdbc;

import static java.lang.String.format;

import com.risingwave.connector.api.TableSchema;
import com.risingwave.connector.api.sink.SinkRow;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;
import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

/** A dialect for a specific database. ref: https://github.com/apache/flink-connector-jdbc */
public interface JdbcDialect {

    /**
     * Create a SchemaTableName object that contains necessary information to get an identity of the
     * table.
     */
    SchemaTableName createSchemaTableName(String schemaName, String tableName);

    /** Returns the normalized table name to be used in the SQL statements */
    String getNormalizedTableName(SchemaTableName schemaTableName);

    /**
     * Quotes the identifier.
     *
     * <p>Used to put quotes around the identifier if the column name is a reserved keyword or
     * contains characters requiring quotes (e.g., space).
     *
     * @return the quoted identifier.
     */
    String quoteIdentifier(String identifier);

    /**
     * Constructs the dialects upsert statement if supported; such as MySQL's {@code DUPLICATE KEY
     * UPDATE}, or PostgreSQL's {@code ON CONFLICT... DO UPDATE SET..}. If supported, the returned
     * string will be used as a {@link java.sql.PreparedStatement}. Fields in the statement must be
     * in the same order as the {@code fieldNames} parameter.
     *
     * <p>If the dialect does not support native upsert statements, the writer will fallback to
     * {@code SELECT} + {@code UPDATE}/{@code INSERT} which may have poor performance.
     *
     * @return The upsert statement if supported, otherwise None.
     */
    Optional<String> getUpsertStatement(
            SchemaTableName schemaTableName, List<String> fieldNames, List<String> uniqueKeyFields);

    /**
     * Generates a string that will be used as a {@link java.sql.PreparedStatement} to insert a row
     * into a database table. Fields in the statement must be in the same order as the {@code
     * fieldNames} parameter.
     *
     * @return the dialects {@code INSERT INTO} statement.
     */
    default String getInsertIntoStatement(
            SchemaTableName schemaTableName, List<String> fieldNames) {
        String columns =
                fieldNames.stream().map(this::quoteIdentifier).collect(Collectors.joining(", "));
        String placeholders = fieldNames.stream().map(f -> "?").collect(Collectors.joining(", "));
        return "INSERT INTO "
                + getNormalizedTableName(schemaTableName)
                + "("
                + columns
                + ")"
                + " VALUES ("
                + placeholders
                + ")";
    }

    /**
     * A simple single row {@code DELETE} statement.
     *
     * <pre>{@code
     * DELETE FROM table_name
     * WHERE cond [AND ...]
     * }</pre>
     */
    default String getDeleteStatement(
            SchemaTableName schemaTableName, List<String> conditionFields) {
        String conditionClause =
                conditionFields.stream()
                        .map(f -> format("%s = ?", quoteIdentifier(f)))
                        .collect(Collectors.joining(" AND "));
        return "DELETE FROM "
                + getNormalizedTableName(schemaTableName)
                + " WHERE "
                + conditionClause;
    }

    void bindUpsertStatement(
            PreparedStatement stmt, Connection conn, TableSchema tableSchema, SinkRow row)
            throws SQLException;

    void bindInsertIntoStatement(
            PreparedStatement stmt, Connection conn, TableSchema tableSchema, SinkRow row)
            throws SQLException;

    /** Bind the values of primary key fields to the {@code DELETE} statement. */
    void bindDeleteStatement(PreparedStatement stmt, TableSchema tableSchema, SinkRow row)
            throws SQLException;
}

```

## High-Level Overview

This file (`JdbcDialect.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 118
- Total characters: 4584
- Identifiers found: 23

### Extracted Identifiers

The following 23 identifiers were extracted from this file:

- `JdbcDialect`
- `PreparedStatement`
- `RisingWave`
- `SchemaTableName`
- `SinkRow`
- `TableSchema`
- `VALUES`
- `bindDeleteStatement`
- `bindInsertIntoStatement`
- `bindUpsertStatement`
- `collect`
- `createSchemaTableName`
- `format`
- `getDeleteStatement`
- `getInsertIntoStatement`
- `getNormalizedTableName`
- `getUpsertStatement`
- `joining`
- `map`
- `quoteIdentifier`
- `quotes`
- `stream`
- `table_name`

## Code Structure

### Functions/Methods (28 found)

- `0()`
- `createSchemaTableName()`
- `getNormalizedTableName()`
- `quotes()`
- `quoteIdentifier()`
- `getUpsertStatement()`
- `getInsertIntoStatement()`
- `stream()`
- `map()`
- `collect()`
- `joining()`
- `stream()`
- `map()`
- `collect()`
- `joining()`
- `getNormalizedTableName()`
- `VALUES()`
- `getDeleteStatement()`
- `stream()`
- `map()`
- `format()`
- `quoteIdentifier()`
- `collect()`
- `joining()`
- `getNormalizedTableName()`
- `bindUpsertStatement()`
- `bindInsertIntoStatement()`
- `bindDeleteStatement()`

### Types/Classes (1 found)

- `JdbcDialect`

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

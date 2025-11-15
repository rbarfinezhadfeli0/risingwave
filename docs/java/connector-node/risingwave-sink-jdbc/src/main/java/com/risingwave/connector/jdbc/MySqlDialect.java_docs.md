# Documentation: MySqlDialect.java

## File Metadata
- **Path:** `java/connector-node/risingwave-sink-jdbc/src/main/java/com/risingwave/connector/jdbc/MySqlDialect.java`
- **Type:** .java
- **Size:** 5013 characters, 130 lines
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

import com.risingwave.connector.api.TableSchema;
import com.risingwave.connector.api.sink.SinkRow;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;
import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;
import org.apache.commons.lang3.StringUtils;

public class MySqlDialect implements JdbcDialect {

    private final int[] pkIndices;
    private final int[] pkColumnSqlTypes;

    public MySqlDialect(List<Integer> columnSqlTypes, List<Integer> pkIndices) {
        var columnSqlTypesArr = columnSqlTypes.stream().mapToInt(i -> i).toArray();
        this.pkIndices = pkIndices.stream().mapToInt(i -> i).toArray();

        // derive sql types for pk columns
        var pkColumnSqlTypes = new int[pkIndices.size()];
        for (int i = 0; i < pkIndices.size(); i++) {
            pkColumnSqlTypes[i] = columnSqlTypesArr[this.pkIndices[i]];
        }
        this.pkColumnSqlTypes = pkColumnSqlTypes;
    }

    @Override
    public SchemaTableName createSchemaTableName(String schemaName, String tableName) {
        return new SchemaTableName(schemaName, tableName);
    }

    @Override
    public String getNormalizedTableName(SchemaTableName schemaTableName) {
        return quoteIdentifier(schemaTableName.getTableName());
    }

    @Override
    public String quoteIdentifier(String identifier) {
        return "`" + identifier + "`";
    }

    @Override
    public Optional<String> getUpsertStatement(
            SchemaTableName schemaTableName,
            List<String> fieldNames,
            List<String> uniqueKeyFields) {
        String updateClause =
                fieldNames.stream()
                        .map(f -> quoteIdentifier(f) + "=VALUES(" + quoteIdentifier(f) + ")")
                        .collect(Collectors.joining(", "));
        return Optional.of(
                getInsertIntoStatement(schemaTableName, fieldNames)
                        + " ON DUPLICATE KEY UPDATE "
                        + updateClause);
    }

    @Override
    public void bindUpsertStatement(
            PreparedStatement stmt, Connection conn, TableSchema tableSchema, SinkRow row)
            throws SQLException {
        bindInsertIntoStatement(stmt, conn, tableSchema, row);
    }

    @Override
    public void bindInsertIntoStatement(
            PreparedStatement stmt, Connection conn, TableSchema tableSchema, SinkRow row)
            throws SQLException {
        var columnDescs = tableSchema.getColumnDescs();
        int placeholderIdx = 1;
        for (int i = 0; i < row.size(); i++) {
            var column = columnDescs.get(i);
            switch (column.getDataType().getTypeName()) {
                case DECIMAL:
                    stmt.setBigDecimal(placeholderIdx++, (java.math.BigDecimal) row.get(i));
                    break;
                case INTERVAL:
                case JSONB:
                    stmt.setObject(placeholderIdx++, row.get(i));
                    break;
                case BYTEA:
                    stmt.setBytes(placeholderIdx++, (byte[]) row.get(i));
                    break;
                case LIST:
                    var val = row.get(i);
                    assert (val instanceof Object[]);
                    Object[] objArray = (Object[]) val;
                    // convert Array type to a string for other database
                    // reference:
                    // https://dev.mysql.com/doc/workbench/en/wb-migration-database-postgresql-typemapping.html
                    var arrayString = StringUtils.join(objArray, ",");
                    stmt.setString(placeholderIdx++, arrayString);
                    break;
                case STRUCT:
                    throw new RuntimeException("STRUCT type is not supported yet");
                default:
                    stmt.setObject(placeholderIdx++, row.get(i));
                    break;
            }
        }
    }

    @Override
    public void bindDeleteStatement(PreparedStatement stmt, TableSchema tableSchema, SinkRow row)
            throws SQLException {
        // set the values of primary key fields
        int placeholderIdx = 1;
        for (int i = 0; i < pkIndices.length; ++i) {
            Object pkField = row.get(pkIndices[i]);
            stmt.setObject(placeholderIdx++, pkField, pkColumnSqlTypes[i]);
        }
    }
}

```

## High-Level Overview

This file (`MySqlDialect.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 130
- Total characters: 5013
- Identifiers found: 39

### Extracted Identifiers

The following 39 identifiers were extracted from this file:

- `BigDecimal`
- `JdbcDialect`
- `MySqlDialect`
- `PreparedStatement`
- `RisingWave`
- `RuntimeException`
- `SchemaTableName`
- `SinkRow`
- `StringUtils`
- `TableSchema`
- `VALUES`
- `assert`
- `bindDeleteStatement`
- `bindInsertIntoStatement`
- `bindUpsertStatement`
- `collect`
- `createSchemaTableName`
- `for`
- `get`
- `getColumnDescs`
- `getDataType`
- `getInsertIntoStatement`
- `getNormalizedTableName`
- `getTableName`
- `getTypeName`
- `getUpsertStatement`
- `join`
- `joining`
- `map`
- `mapToInt`
- `quoteIdentifier`
- `setBigDecimal`
- `setBytes`
- `setObject`
- `setString`
- `size`
- `stream`
- `switch`
- `toArray`

## Code Structure

### Functions/Methods (54 found)

- `0()`
- `MySqlDialect()`
- `stream()`
- `mapToInt()`
- `toArray()`
- `stream()`
- `mapToInt()`
- `toArray()`
- `size()`
- `for()`
- `size()`
- `createSchemaTableName()`
- `SchemaTableName()`
- `getNormalizedTableName()`
- `quoteIdentifier()`
- `getTableName()`
- `quoteIdentifier()`
- `getUpsertStatement()`
- `stream()`
- `map()`
- `quoteIdentifier()`
- `VALUES()`
- `quoteIdentifier()`
- `collect()`
- `joining()`
- `of()`
- `getInsertIntoStatement()`
- `bindUpsertStatement()`
- `bindInsertIntoStatement()`
- `bindInsertIntoStatement()`

_(... and 24 more)_

### Types/Classes (1 found)

- `MySqlDialect`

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

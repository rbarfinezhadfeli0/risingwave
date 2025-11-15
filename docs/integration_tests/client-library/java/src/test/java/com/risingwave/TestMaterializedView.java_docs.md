# Documentation: TestMaterializedView.java

## File Metadata
- **Path:** `integration_tests/client-library/java/src/test/java/com/risingwave/TestMaterializedView.java`
- **Type:** .java
- **Size:** 4121 characters, 99 lines
- **Language:** JAVA

## Original Source

```java
package com.risingwave;

import org.apache.commons.dbutils.QueryRunner;
import org.apache.commons.dbutils.handlers.MapListHandler;
import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.Test;

import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.List;
import java.util.Map;

public class TestMaterializedView {

    public void clearDatabase() throws SQLException {
        try (Connection connection = TestUtils.establishConnection()) {
            // Drop the materialized view
            String dropViewQuery = "DROP MATERIALIZED VIEW IF EXISTS my_materialized_view_java;";
            try (Statement statement = connection.createStatement()) {
                statement.executeUpdate(dropViewQuery);
                System.out.println("Materialized view dropped successfully.");
            }
            String truncateTableQuery = "DROP TABLE IF EXISTS my_table_java;";
            try (Statement statement = connection.createStatement()) {
                statement.executeUpdate(truncateTableQuery);
                System.out.println("Table my_table_java dropped successfully.");
            }
            truncateTableQuery = "DROP TABLE IF EXISTS test_struct;";
            try (Statement statement = connection.createStatement()) {
                statement.executeUpdate(truncateTableQuery);
                System.out.println("Table test_struct dropped successfully.");
            }
        }
    }

    @Test
    public void testStruct() throws SQLException {
        try (Connection conn = TestUtils.establishConnection()) {
            Statement statement = conn.createStatement();
            statement.executeUpdate("CREATE TABLE IF NOT EXISTS test_struct(" +
                    "i1 int [], v1 struct<v2 int, v3 double>, t1 timestamptz, c1 varchar" +
                    ")");

            String insertDataSQL = "INSERT INTO test_struct (i1, v1, t1, c1) VALUES ('{1}', (2, 3), '2020-01-01 01:02:03', 'abc')";
            statement.execute(insertDataSQL);
            statement.execute("FLUSH;");

            QueryRunner runner = new QueryRunner();
            String query = "SELECT * FROM test_struct";
            List<Map<String, Object>> resultList = runner.query(conn, query, new MapListHandler());
            Assertions.assertEquals(resultList.size(), 1);
            Assertions.assertEquals(resultList.get(0).get("v1"), "(2,3)");
        } finally {
            clearDatabase();
        }
    }

    @Test
    public void testCompatibility() throws SQLException {
        try (Connection connection = TestUtils.establishConnection()) {
            Statement statement = connection.createStatement();

            String createTableSQL = "CREATE TABLE IF NOT EXISTS my_table_java (id int, name VARCHAR)";
            statement.executeUpdate(createTableSQL);

            String insertDataSQL = "INSERT INTO my_table_java (id,name) VALUES (1,'John'), (2,'Jane'), (3,'Alice')";
            statement.execute(insertDataSQL);
            statement.execute("FLUSH;");

            String viewName = "my_materialized_view_java";
            String createViewSQL = "CREATE MATERIALIZED VIEW " + viewName + " AS SELECT * FROM my_table_java";
            statement.execute(createViewSQL);

            String query = "SELECT * FROM " + viewName;
            ResultSet resultSet = statement.executeQuery(query);

            while (resultSet.next()) {
                int id = resultSet.getInt("id");
                String name = resultSet.getString("name");
                System.out.println("ID: " + id + ", Name: " + name);
            }

            String updateDataSQL = "UPDATE my_table_java SET name = 'Bob' WHERE id = 1";
            statement.execute(updateDataSQL);

            resultSet = statement.executeQuery(query);
            while (resultSet.next()) {
                int id = resultSet.getInt("id");
                String name = resultSet.getString("name");
                System.out.println("ID: " + id + ", Name: " + name);
            }
        }

        clearDatabase();
    }
}

```

## High-Level Overview

This file (`TestMaterializedView.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 99
- Total characters: 4121
- Identifiers found: 27

### Extracted Identifiers

The following 27 identifiers were extracted from this file:

- `MapListHandler`
- `QueryRunner`
- `ResultSet`
- `TestMaterializedView`
- `TestUtils`
- `VALUES`
- `assertEquals`
- `clearDatabase`
- `createStatement`
- `establishConnection`
- `execute`
- `executeQuery`
- `executeUpdate`
- `get`
- `getInt`
- `getString`
- `my_materialized_view_java`
- `my_table_java`
- `next`
- `println`
- `query`
- `size`
- `testCompatibility`
- `testStruct`
- `test_struct`
- `try`
- `while`

## Code Structure

### Functions/Methods (59 found)

- `clearDatabase()`
- `try()`
- `establishConnection()`
- `try()`
- `createStatement()`
- `executeUpdate()`
- `println()`
- `try()`
- `createStatement()`
- `executeUpdate()`
- `println()`
- `try()`
- `createStatement()`
- `executeUpdate()`
- `println()`
- `testStruct()`
- `try()`
- `establishConnection()`
- `createStatement()`
- `executeUpdate()`
- `test_struct()`
- `test_struct()`
- `VALUES()`
- `execute()`
- `execute()`
- `QueryRunner()`
- `query()`
- `MapListHandler()`
- `assertEquals()`
- `size()`

_(... and 29 more)_

### Types/Classes (1 found)

- `TestMaterializedView`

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

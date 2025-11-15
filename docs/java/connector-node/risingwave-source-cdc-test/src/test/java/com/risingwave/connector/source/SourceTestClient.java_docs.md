# Documentation: SourceTestClient.java

## File Metadata
- **Path:** `java/connector-node/risingwave-source-cdc-test/src/test/java/com/risingwave/connector/source/SourceTestClient.java`
- **Type:** .java
- **Size:** 10668 characters, 253 lines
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

package com.risingwave.connector.source;

import static org.assertj.core.api.Assertions.fail;

import com.risingwave.proto.ConnectorServiceGrpc;
import com.risingwave.proto.ConnectorServiceProto;
import com.zaxxer.hikari.HikariConfig;
import com.zaxxer.hikari.HikariDataSource;
import io.grpc.Channel;
import io.grpc.StatusRuntimeException;
import java.io.*;
import java.net.URI;
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.Iterator;
import java.util.Map;
import java.util.Properties;
import java.util.Random;
import java.util.UUID;
import javax.sql.DataSource;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.testcontainers.containers.JdbcDatabaseContainer;

public class SourceTestClient {
    static final Logger LOG = LoggerFactory.getLogger(SourceTestClient.class.getName());

    // default port for connector service
    static final int DEFAULT_PORT = 60051;
    private final ConnectorServiceGrpc.ConnectorServiceBlockingStub blockingStub;

    public Properties sqlStmts = new Properties();

    public SourceTestClient(Channel channel) {
        blockingStub = ConnectorServiceGrpc.newBlockingStub(channel);
        try (InputStream input =
                getClass().getClassLoader().getResourceAsStream("stored_queries.properties")) {
            sqlStmts.load(input);
        } catch (IOException e) {
            fail("failed to load sql statements", e);
        }
    }

    protected static Connection connect(DataSource dataSource) {
        Connection connection = null;
        try {
            connection = dataSource.getConnection();
        } catch (SQLException e) {
            fail("SQL Exception: {}", e);
        }
        return connection;
    }

    protected static ResultSet performQuery(Connection connection, String sql) {
        ResultSet resultSet = null;
        try {
            Statement statement = connection.createStatement();
            if (statement.execute(sql)) {
                resultSet = statement.getResultSet();
                resultSet.next();
            } else {
                LOG.info("updated: " + statement.getUpdateCount());
            }
        } catch (SQLException e) {
            LOG.warn("SQL Exception: {}", e.getMessage());
        }
        return resultSet;
    }

    protected static DataSource getDataSource(
            String jdbcUrl, String username, String password, String driverClassName) {
        HikariConfig hikariConfig = new HikariConfig();
        hikariConfig.setJdbcUrl(jdbcUrl);
        hikariConfig.setUsername(username);
        hikariConfig.setPassword(password);
        hikariConfig.setDriverClassName(driverClassName);
        return new HikariDataSource(hikariConfig);
    }

    protected ConnectorServiceProto.ValidateSourceResponse validateSource(
            String jdbcUrl,
            String host,
            String username,
            String password,
            ConnectorServiceProto.SourceType sourceType,
            ConnectorServiceProto.TableSchema tableSchema,
            String databaseName,
            String tableName) {
        return validateSource(
                jdbcUrl,
                host,
                username,
                password,
                sourceType,
                tableSchema,
                databaseName,
                tableName,
                false);
    }

    protected ConnectorServiceProto.ValidateSourceResponse validateSource(
            String jdbcUrl,
            String host,
            String username,
            String password,
            ConnectorServiceProto.SourceType sourceType,
            ConnectorServiceProto.TableSchema tableSchema,
            String databaseName,
            String tableName,
            boolean forceRds) {
        String port = String.valueOf(URI.create(jdbcUrl.substring(5)).getPort());
        ConnectorServiceProto.ValidateSourceRequest req =
                ConnectorServiceProto.ValidateSourceRequest.newBuilder()
                        .setSourceId(0)
                        .setSourceType(sourceType)
                        .setTableSchema(tableSchema)
                        .putProperties("hostname", host)
                        .putProperties("port", port)
                        .putProperties("username", username)
                        .putProperties("password", password)
                        .putProperties("database.name", databaseName)
                        .putProperties("table.name", tableName)
                        .putProperties("schema.name", "public") // pg only
                        .putProperties("slot.name", "orders") // pg only
                        .putProperties("server.id", "1") // mysql only
                        .putProperties("publication.name", "rw_publication") // pg only
                        .putProperties("publication.create.enable", "true") // pg only
                        .putProperties(
                                "test.only.force.rds", forceRds ? "true" : "false") // pg only
                        .build();
        return blockingStub.validateSource(req);
    }

    protected Iterator<ConnectorServiceProto.GetEventStreamResponse> getEventStreamStart(
            JdbcDatabaseContainer<?> container,
            ConnectorServiceProto.SourceType sourceType,
            String databaseName,
            String tableName) {
        String port = String.valueOf(URI.create(container.getJdbcUrl().substring(5)).getPort());
        ConnectorServiceProto.GetEventStreamRequest req =
                ConnectorServiceProto.GetEventStreamRequest.newBuilder()
                        .setSourceId(1005)
                        .setSourceType(sourceType)
                        .setStartOffset("")
                        .putProperties("hostname", container.getHost())
                        .putProperties("port", port)
                        .putProperties("username", container.getUsername())
                        .putProperties("password", container.getPassword())
                        .putProperties("database.name", databaseName)
                        .putProperties("table.name", tableName)
                        .putProperties("schema.name", "public") // pg only
                        .putProperties("slot.name", "orders") // pg only
                        .putProperties("server.id", "1") // mysql only
                        .build();
        Iterator<ConnectorServiceProto.GetEventStreamResponse> responses = null;
        try {
            responses = blockingStub.getEventStream(req);
        } catch (StatusRuntimeException e) {
            fail("RPC failed: {}", e.getStatus());
        }
        return responses;
    }

    public Iterator<ConnectorServiceProto.GetEventStreamResponse> getEventStream(
            ConnectorServiceProto.SourceType sourceType,
            long sourceId,
            Map<String, String> properties) {
        ConnectorServiceProto.GetEventStreamRequest req =
                ConnectorServiceProto.GetEventStreamRequest.newBuilder()
                        .setSourceId(sourceId)
                        .setSourceType(sourceType)
                        .putAllProperties(properties)
                        .build();
        Iterator<ConnectorServiceProto.GetEventStreamResponse> responses = null;
        try {
            responses = blockingStub.getEventStream(req);
        } catch (StatusRuntimeException e) {
            fail("RPC failed: {}", e.getStatus());
        }
        return responses;
    }

    // generates an orders.tbl in class path using random data
    // if file does not contain 10000 lines
    static void genOrdersTable(int numRows) {
        String[] orderStatusArr = {"O", "F"};
        String[] orderPriorityArr = {"1-URGENT", "2-HIGH", "3-MEDIUM", "4-NOT SPECIFIED", "5-LOW"};
        String path =
                SourceTestClient.class.getProtectionDomain().getCodeSource().getLocation().getFile()
                        + "orders.tbl";
        try (BufferedReader reader = new BufferedReader(new FileReader(path))) {
            int lines = 0;
            while (reader.readLine() != null) {
                lines++;
            }
            if (lines == 10000) {
                LOG.info("orders.tbl contains 10000 lines, skipping data generation");
                return;
            }
        } catch (Exception e) {
            fail("Runtime Exception: {}", e);
        }
        Random rand = new Random();
        try (PrintWriter writer = new PrintWriter(path, "UTF-8")) {
            for (int i = 1; i <= numRows; i++) {
                String custKey = String.valueOf(Math.abs(rand.nextLong()));
                String orderStatus = orderStatusArr[rand.nextInt(orderStatusArr.length)];
                String totalPrice = rand.nextInt(1000000) + "." + rand.nextInt(9) + rand.nextInt(9);
                String orderDate =
                        (rand.nextInt(60) + 1970)
                                + "-"
                                + String.format("%02d", rand.nextInt(12) + 1)
                                + "-"
                                + String.format("%02d", rand.nextInt(28) + 1);
                String orderPriority = orderPriorityArr[rand.nextInt(orderPriorityArr.length)];
                String clerk = "Clerk#" + String.format("%09d", rand.nextInt(1024));
                String shipPriority = "0";
                String comment = UUID.randomUUID() + " " + UUID.randomUUID();
                writer.printf(
                        "%s|%s|%s|%s|%s|%s|%s|%s|%s\n",
                        i,
                        custKey,
                        orderStatus,
                        totalPrice,
                        orderDate,
                        orderPriority,
                        clerk,
                        shipPriority,
                        comment);
            }
        } catch (Exception e) {
            fail("Runtime Exception: {}", e);
        }
        LOG.info("10000 lines written to orders.tbl");
    }
}

```

## High-Level Overview

This file (`SourceTestClient.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 253
- Total characters: 10668
- Identifiers found: 87

### Extracted Identifiers

The following 87 identifiers were extracted from this file:

- `BufferedReader`
- `ConnectorServiceBlockingStub`
- `ConnectorServiceGrpc`
- `ConnectorServiceProto`
- `DataSource`
- `FileReader`
- `GetEventStreamRequest`
- `GetEventStreamResponse`
- `HikariConfig`
- `HikariDataSource`
- `InputStream`
- `JdbcDatabaseContainer`
- `LoggerFactory`
- `PrintWriter`
- `Properties`
- `Random`
- `ResultSet`
- `RisingWave`
- `SourceTestClient`
- `SourceType`
- `StatusRuntimeException`
- `TableSchema`
- `ValidateSourceRequest`
- `ValidateSourceResponse`
- `abs`
- `build`
- `catch`
- `connect`
- `create`
- `createStatement`
- `execute`
- `fail`
- `for`
- `format`
- `genOrdersTable`
- `getClass`
- `getClassLoader`
- `getCodeSource`
- `getConnection`
- `getDataSource`
- `getEventStream`
- `getEventStreamStart`
- `getFile`
- `getHost`
- `getJdbcUrl`
- `getLocation`
- `getLogger`
- `getMessage`
- `getName`
- `getPassword`

_(... and 37 more)_

## Code Structure

### Functions/Methods (136 found)

- `0()`
- `getLogger()`
- `getName()`
- `Properties()`
- `SourceTestClient()`
- `newBlockingStub()`
- `try()`
- `getClass()`
- `getClassLoader()`
- `getResourceAsStream()`
- `load()`
- `catch()`
- `fail()`
- `connect()`
- `getConnection()`
- `catch()`
- `fail()`
- `performQuery()`
- `createStatement()`
- `if()`
- `execute()`
- `getResultSet()`
- `next()`
- `info()`
- `getUpdateCount()`
- `catch()`
- `warn()`
- `getMessage()`
- `getDataSource()`
- `HikariConfig()`

_(... and 106 more)_

### Types/Classes (2 found)

- `SourceTestClient`
- `path`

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

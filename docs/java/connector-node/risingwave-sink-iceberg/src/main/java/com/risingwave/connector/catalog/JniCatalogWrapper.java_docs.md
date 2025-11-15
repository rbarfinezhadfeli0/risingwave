# Documentation: JniCatalogWrapper.java

## File Metadata
- **Path:** `java/connector-node/risingwave-sink-iceberg/src/main/java/com/risingwave/connector/catalog/JniCatalogWrapper.java`
- **Type:** .java
- **Size:** 7754 characters, 221 lines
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

package com.risingwave.connector.catalog;

import static com.google.common.base.Preconditions.checkArgument;

import java.io.Closeable;
import java.util.HashMap;
import java.util.Objects;
import org.apache.iceberg.CatalogUtil;
import org.apache.iceberg.catalog.Catalog;
import org.apache.iceberg.catalog.Namespace;
import org.apache.iceberg.catalog.SupportsNamespaces;
import org.apache.iceberg.catalog.TableIdentifier;
import org.apache.iceberg.rest.CatalogHandlers;
import org.apache.iceberg.rest.requests.CreateTableRequest;
import org.apache.iceberg.rest.requests.UpdateTableRequest;
import org.apache.iceberg.rest.responses.ListNamespacesResponse;
import org.apache.iceberg.rest.responses.ListTablesResponse;
import org.apache.iceberg.rest.responses.LoadTableResponse;

/** This class provide jni interface to iceberg catalog. */
public class JniCatalogWrapper {
    private final Catalog catalog;

    JniCatalogWrapper(Catalog catalog) {
        this.catalog = Objects.requireNonNull(catalog, "Catalog can't be null!");
    }

    /**
     * Load table through this prox.
     *
     * @param tableIdentifier Table identifier.
     * @return Response serialized using json.
     * @throws Exception
     */
    public String loadTable(String tableIdentifier) throws Exception {
        TableIdentifier id = TableIdentifier.parse(tableIdentifier);
        LoadTableResponse resp = CatalogHandlers.loadTable(catalog, id);
        return RESTObjectMapper.mapper().writer().writeValueAsString(resp);
    }

    /**
     * Update table through this prox.
     *
     * @param updateTableRequest Request serialized using json.
     * @return Response serialized using json.
     * @throws Exception
     */
    public String updateTable(String updateTableRequest) throws Exception {
        UpdateTableRequest req =
                RESTObjectMapper.mapper().readValue(updateTableRequest, UpdateTableRequest.class);
        LoadTableResponse resp = CatalogHandlers.updateTable(catalog, req.identifier(), req);
        return RESTObjectMapper.mapper().writer().writeValueAsString(resp);
    }

    /**
     * Create table through this prox.
     *
     * @param namespaceStr String.
     * @param createTableRequest Request serialized using json.
     * @return Response serialized using json.
     * @throws Exception
     */
    public String createTable(String namespaceStr, String createTableRequest) throws Exception {
        Namespace namespace;
        if (namespaceStr == null) {
            namespace = Namespace.empty();
        } else {
            namespace = Namespace.of(namespaceStr);
        }
        CreateTableRequest req =
                RESTObjectMapper.mapper().readValue(createTableRequest, CreateTableRequest.class);
        LoadTableResponse resp = CatalogHandlers.createTable(catalog, namespace, req);
        return RESTObjectMapper.mapper().writer().writeValueAsString(resp);
    }

    /**
     * Checks if a table exists in the catalog.
     *
     * @param tableIdentifier The identifier of the table to check.
     * @return true if the table exists, false otherwise.
     */
    public boolean tableExists(String tableIdentifier) {
        TableIdentifier id = TableIdentifier.parse(tableIdentifier);
        return catalog.tableExists(id);
    }

    /**
     * Checks if a namespace exists in the catalog.
     *
     * @param namespaceStr The namespace to check.
     * @return true if the namespace exists, false otherwise.
     */
    public boolean namespaceExists(String namespaceStr) {
        Namespace namespace;
        if (namespaceStr == null) {
            namespace = Namespace.empty();
        } else {
            namespace = Namespace.of(namespaceStr);
        }
        if (catalog instanceof SupportsNamespaces) {
            return ((SupportsNamespaces) catalog).namespaceExists(namespace);
        } else {
            return false;
        }
    }

    /**
     * Create a namespace in the catalog.
     *
     * @param namespaceStr The namespace to create.
     */
    public void createNamespace(String namespaceStr) {
        Namespace namespace;
        if (namespaceStr == null) {
            namespace = Namespace.empty();
        } else {
            namespace = Namespace.of(namespaceStr);
        }
        if (catalog instanceof SupportsNamespaces) {
            ((SupportsNamespaces) catalog).createNamespace(namespace);
        }
    }

    /**
     * Drop a table from the catalog.
     *
     * @param tableIdentifier The identifier of the table to drop.
     * @return true if the table was dropped, false otherwise.
     */
    public boolean dropTable(String tableIdentifier) {
        TableIdentifier id = TableIdentifier.parse(tableIdentifier);
        return catalog.dropTable(id, true);
    }

    /**
     * List all namespaces in the catalog.
     *
     * @return Response serialized using json.
     * @throws Exception
     */
    public String listNamespaces() throws Exception {
        if (catalog instanceof SupportsNamespaces) {
            ListNamespacesResponse resp =
                    CatalogHandlers.listNamespaces((SupportsNamespaces) catalog, Namespace.empty());
            return RESTObjectMapper.mapper().writer().writeValueAsString(resp);
        } else {
            ListNamespacesResponse resp = new ListNamespacesResponse();
            return RESTObjectMapper.mapper().writer().writeValueAsString(resp);
        }
    }

    /**
     * List all tables in the catalog.
     *
     * @param namespaceStr String.
     * @return Response serialized using json.
     * @throws Exception
     */
    public String listTables(String namespaceStr) throws Exception {
        Namespace namespace;
        if (namespaceStr == null) {
            namespace = Namespace.empty();
        } else {
            namespace = Namespace.of(namespaceStr);
        }
        ListTablesResponse resp = CatalogHandlers.listTables(catalog, namespace);
        return RESTObjectMapper.mapper().writer().writeValueAsString(resp);
    }

    /**
     * Close the catalog.
     *
     * @throws Exception
     */
    public void close() throws Exception {
        if (catalog instanceof Closeable) {
            ((Closeable) catalog).close();
        }
    }

    /**
     * Create JniCatalogWrapper instance.
     *
     * @param name Catalog name.
     * @param klassName Delegated catalog class name.
     * @param props Catalog properties.
     * @return JniCatalogWrapper instance.
     */
    public static JniCatalogWrapper create(String name, String klassName, String[] props) {
        checkArgument(
                props.length % 2 == 0,
                "props should be key-value pairs, but length is: " + props.length);
        try {
            HashMap<String, String> config = new HashMap<>(props.length / 2);
            for (int i = 0; i < props.length; i += 2) {
                config.put(props[i], props[i + 1]);
            }
            Catalog catalog = CatalogUtil.loadCatalog(klassName, name, config, null);
            return new JniCatalogWrapper(catalog);
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
    }
}

```

## High-Level Overview

This file (`JniCatalogWrapper.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 221
- Total characters: 7754
- Identifiers found: 40

### Extracted Identifiers

The following 40 identifiers were extracted from this file:

- `CatalogHandlers`
- `CatalogUtil`
- `CreateTableRequest`
- `HashMap`
- `JniCatalogWrapper`
- `ListNamespacesResponse`
- `ListTablesResponse`
- `LoadTableResponse`
- `RisingWave`
- `RuntimeException`
- `SupportsNamespaces`
- `TableIdentifier`
- `UpdateTableRequest`
- `catch`
- `checkArgument`
- `close`
- `create`
- `createNamespace`
- `createTable`
- `dropTable`
- `empty`
- `for`
- `identifier`
- `listNamespaces`
- `listTables`
- `loadCatalog`
- `loadTable`
- `mapper`
- `name`
- `namespaceExists`
- `parse`
- `provide`
- `put`
- `readValue`
- `requireNonNull`
- `return`
- `tableExists`
- `updateTable`
- `writeValueAsString`
- `writer`

## Code Structure

### Functions/Methods (76 found)

- `0()`
- `JniCatalogWrapper()`
- `requireNonNull()`
- `loadTable()`
- `parse()`
- `loadTable()`
- `mapper()`
- `writer()`
- `writeValueAsString()`
- `updateTable()`
- `mapper()`
- `readValue()`
- `updateTable()`
- `identifier()`
- `mapper()`
- `writer()`
- `writeValueAsString()`
- `createTable()`
- `if()`
- `empty()`
- `of()`
- `mapper()`
- `readValue()`
- `createTable()`
- `mapper()`
- `writer()`
- `writeValueAsString()`
- `tableExists()`
- `parse()`
- `tableExists()`

_(... and 46 more)_

### Types/Classes (4 found)

- `provide`
- `to`
- `JniCatalogWrapper`
- `name`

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

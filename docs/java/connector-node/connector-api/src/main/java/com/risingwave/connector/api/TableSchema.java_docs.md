# Documentation: TableSchema.java

## File Metadata
- **Path:** `java/connector-node/connector-api/src/main/java/com/risingwave/connector/api/TableSchema.java`
- **Type:** .java
- **Size:** 4153 characters, 123 lines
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

package com.risingwave.connector.api;

import com.risingwave.connector.api.sink.SinkRow;
import com.risingwave.proto.ConnectorServiceProto;
import com.risingwave.proto.Data;
import com.risingwave.proto.Data.DataType.TypeName;
import com.risingwave.proto.PlanCommon;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class TableSchema {

    static final Logger LOG = LoggerFactory.getLogger(TableSchema.class);

    private final List<String> columnNames;
    private final Map<String, TypeName> columns;
    private final Map<String, Integer> columnIndices;
    private List<ColumnDesc> columnDescs;

    private final List<String> primaryKeys;

    public TableSchema(
            List<String> columnNames, List<Data.DataType> dataTypes, List<String> primaryKeys) {
        this.columnNames = columnNames;
        this.primaryKeys = primaryKeys;
        this.columns = new HashMap<>();
        this.columnIndices = new HashMap<>();
        this.columnDescs = new ArrayList<>();
        for (int i = 0; i < columnNames.size(); i++) {
            columns.put(columnNames.get(i), dataTypes.get(i).getTypeName());
            columnIndices.put(columnNames.get(i), i);
            columnDescs.add(new ColumnDesc(columnNames.get(i), dataTypes.get(i)));
        }
    }

    public int getNumColumns() {
        return columns.size();
    }

    public int getColumnIndex(String columnName) {
        return columnIndices.get(columnName);
    }

    public TypeName getColumnType(String columnName) {
        return columns.get(columnName);
    }

    public ColumnDesc getColumnDesc(int index) {
        return columnDescs.get(index);
    }

    public Map<String, TypeName> getColumnTypes() {
        return new HashMap<>(columns);
    }

    public String[] getColumnNames() {
        return columnNames.toArray(new String[0]);
    }

    public List<ColumnDesc> getColumnDescs() {
        return columnDescs;
    }

    public Object getFromRow(String columnName, SinkRow row) {
        return row.get(columnIndices.get(columnName));
    }

    public static TableSchema fromProto(ConnectorServiceProto.TableSchema tableSchema) {
        // filter out additional columns
        var instance =
                new TableSchema(
                        tableSchema.getColumnsList().stream()
                                .map(PlanCommon.ColumnDesc::getName)
                                .collect(Collectors.toList()),
                        tableSchema.getColumnsList().stream()
                                .map(PlanCommon.ColumnDesc::getColumnType)
                                .collect(Collectors.toList()),
                        tableSchema.getPkIndicesList().stream()
                                .map(i -> tableSchema.getColumns(i).getName())
                                .collect(Collectors.toList()));
        LOG.info("table column names: {}", Arrays.toString(instance.getColumnNames()));
        return instance;
    }

    public List<String> getPrimaryKeys() {
        return primaryKeys;
    }

    @Override
    public String toString() {
        return "TableSchema{"
                + "columnNames="
                + columnNames
                + ", columns="
                + columns
                + ", columnIndices="
                + columnIndices
                + ", primaryKeys="
                + primaryKeys
                + '}';
    }
}

```

## High-Level Overview

This file (`TableSchema.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 123
- Total characters: 4153
- Identifiers found: 39

### Extracted Identifiers

The following 39 identifiers were extracted from this file:

- `ArrayList`
- `ColumnDesc`
- `ConnectorServiceProto`
- `DataType`
- `HashMap`
- `LoggerFactory`
- `PlanCommon`
- `RisingWave`
- `SinkRow`
- `TableSchema`
- `TypeName`
- `add`
- `collect`
- `for`
- `fromProto`
- `get`
- `getColumnDesc`
- `getColumnDescs`
- `getColumnIndex`
- `getColumnNames`
- `getColumnType`
- `getColumnTypes`
- `getColumns`
- `getColumnsList`
- `getFromRow`
- `getLogger`
- `getName`
- `getNumColumns`
- `getPkIndicesList`
- `getPrimaryKeys`
- `getTypeName`
- `info`
- `map`
- `put`
- `size`
- `stream`
- `toArray`
- `toList`
- `toString`

## Code Structure

### Functions/Methods (54 found)

- `0()`
- `getLogger()`
- `TableSchema()`
- `for()`
- `size()`
- `put()`
- `get()`
- `get()`
- `getTypeName()`
- `put()`
- `get()`
- `add()`
- `ColumnDesc()`
- `get()`
- `get()`
- `getNumColumns()`
- `size()`
- `getColumnIndex()`
- `get()`
- `getColumnType()`
- `get()`
- `getColumnDesc()`
- `get()`
- `getColumnTypes()`
- `getColumnNames()`
- `toArray()`
- `getColumnDescs()`
- `getFromRow()`
- `get()`
- `get()`

_(... and 24 more)_

### Types/Classes (1 found)

- `TableSchema`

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

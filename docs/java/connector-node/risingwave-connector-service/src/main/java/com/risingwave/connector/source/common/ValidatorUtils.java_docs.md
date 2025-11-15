# Documentation: ValidatorUtils.java

## File Metadata
- **Path:** `java/connector-node/risingwave-connector-service/src/main/java/com/risingwave/connector/source/common/ValidatorUtils.java`
- **Type:** .java
- **Size:** 2860 characters, 77 lines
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

package com.risingwave.connector.source.common;

import com.risingwave.connector.api.source.SourceTypeE;
import io.grpc.Status;
import java.io.IOException;
import java.util.Properties;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public final class ValidatorUtils {
    static final Logger LOG = LoggerFactory.getLogger(ValidatorUtils.class);

    static final String VALIDATE_SQL_FILE = "validate_sql.properties";
    static final String INTERNAL_COLUMN_PREFIX = "_rw_";

    public static RuntimeException failedPrecondition(String description) {
        return Status.FAILED_PRECONDITION.withDescription(description).asRuntimeException();
    }

    public static RuntimeException invalidArgument(String description) {
        return Status.INVALID_ARGUMENT.withDescription(description).asRuntimeException();
    }

    public static RuntimeException internalError(String description) {
        return Status.INTERNAL.withDescription(description).asRuntimeException();
    }

    private static final Properties storedSqls;

    static {
        var props = new Properties();
        try (var input =
                ValidatorUtils.class.getClassLoader().getResourceAsStream(VALIDATE_SQL_FILE)) {
            props.load(input);
        } catch (IOException e) {
            LOG.error("failed to load sql statements", e);
            throw ValidatorUtils.internalError(e.getMessage());
        }
        storedSqls = props;
    }

    public static String getSql(String name) {
        assert (storedSqls != null);
        return storedSqls.getProperty(name);
    }

    public static String getJdbcUrl(
            SourceTypeE sourceType, String host, String port, String database) {
        switch (sourceType) {
            case MYSQL:
                return String.format("jdbc:mysql://%s:%s/%s", host, port, database);
            case POSTGRES:
            case CITUS:
                return String.format("jdbc:postgresql://%s:%s/%s", host, port, database);
            case SQL_SERVER:
                return String.format(
                        "jdbc:sqlserver://%s:%s;databaseName=%s", host, port, database);
            default:
                throw ValidatorUtils.invalidArgument("Unknown source type: " + sourceType);
        }
    }
}

```

## High-Level Overview

This file (`ValidatorUtils.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 77
- Total characters: 2860
- Identifiers found: 25

### Extracted Identifiers

The following 25 identifiers were extracted from this file:

- `LoggerFactory`
- `Properties`
- `RisingWave`
- `RuntimeException`
- `ValidatorUtils`
- `asRuntimeException`
- `assert`
- `catch`
- `error`
- `failedPrecondition`
- `format`
- `getClassLoader`
- `getJdbcUrl`
- `getLogger`
- `getMessage`
- `getProperty`
- `getResourceAsStream`
- `getSql`
- `internalError`
- `invalidArgument`
- `load`
- `switch`
- `try`
- `validate_sql`
- `withDescription`

## Code Structure

### Functions/Methods (29 found)

- `0()`
- `getLogger()`
- `failedPrecondition()`
- `withDescription()`
- `asRuntimeException()`
- `invalidArgument()`
- `withDescription()`
- `asRuntimeException()`
- `internalError()`
- `withDescription()`
- `asRuntimeException()`
- `Properties()`
- `try()`
- `getClassLoader()`
- `getResourceAsStream()`
- `load()`
- `catch()`
- `error()`
- `internalError()`
- `getMessage()`
- `getSql()`
- `assert()`
- `getProperty()`
- `getJdbcUrl()`
- `switch()`
- `format()`
- `format()`
- `format()`
- `invalidArgument()`

### Types/Classes (1 found)

- `ValidatorUtils`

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

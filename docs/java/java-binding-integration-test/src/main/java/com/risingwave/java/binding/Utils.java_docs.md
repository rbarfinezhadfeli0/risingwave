# Documentation: Utils.java

## File Metadata
- **Path:** `java/java-binding-integration-test/src/main/java/com/risingwave/java/binding/Utils.java`
- **Type:** .java
- **Size:** 2997 characters, 70 lines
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

package com.risingwave.java.binding;

import java.time.ZoneOffset;

public class Utils {
    public static void validateRow(BaseRow row) {
        // The validation of row data are according to the data generation rule
        // defined in ${REPO_ROOT}/src/java_binding/gen-demo-insert-data.py
        short rowIndex = row.getShort(0);
        if (row.getInt(1) != rowIndex) {
            throw new RuntimeException(
                    String.format("invalid int value: %s %s", row.getInt(1), rowIndex));
        }
        if (row.getLong(2) != rowIndex) {
            throw new RuntimeException(
                    String.format("invalid long value: %s %s", row.getLong(2), rowIndex));
        }
        if (row.getFloat(3) != (float) rowIndex) {
            throw new RuntimeException(
                    String.format("invalid float value: %s %s", row.getFloat(3), rowIndex));
        }
        if (row.getDouble(4) != (double) rowIndex) {
            throw new RuntimeException(
                    String.format("invalid double value: %s %s", row.getDouble(4), rowIndex));
        }
        if (row.getBoolean(5) != (rowIndex % 3 == 0)) {
            throw new RuntimeException(
                    String.format(
                            "invalid bool value: %s %s", row.getBoolean(5), (rowIndex % 3 == 0)));
        }
        if (!row.getString(6).equals(((Short) rowIndex).toString().repeat((rowIndex % 10) + 1))) {
            throw new RuntimeException(
                    String.format(
                            "invalid string value: %s %s",
                            row.getString(6),
                            ((Short) rowIndex).toString().repeat((rowIndex % 10) + 1)));
        }

        if (row.getTimestamp(7).toInstant(ZoneOffset.UTC).toEpochMilli() != rowIndex * 1000) {
            throw new RuntimeException(
                    String.format("invalid Timestamp value: %s %s", row.getTimestamp(7), rowIndex));
        }

        if (row.getDecimal(8).intValue() != rowIndex) {
            throw new RuntimeException(
                    String.format("invalid decimal value: %s %s", row.getDecimal(8), rowIndex));
        }

        if (row.isNull(9) != (rowIndex % 5 == 0)) {
            throw new RuntimeException(
                    String.format(
                            "invalid isNull value: %s %s", row.isNull(7), (rowIndex % 5 == 0)));
        }
    }
}

```

## High-Level Overview

This file (`Utils.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 70
- Total characters: 2997
- Identifiers found: 24

### Extracted Identifiers

The following 24 identifiers were extracted from this file:

- `BaseRow`
- `RisingWave`
- `RuntimeException`
- `Utils`
- `ZoneOffset`
- `equals`
- `format`
- `getBoolean`
- `getDecimal`
- `getDouble`
- `getFloat`
- `getInt`
- `getLong`
- `getShort`
- `getString`
- `getTimestamp`
- `intValue`
- `isNull`
- `java_binding`
- `repeat`
- `toEpochMilli`
- `toInstant`
- `toString`
- `validateRow`

## Code Structure

### Functions/Methods (56 found)

- `0()`
- `validateRow()`
- `getShort()`
- `if()`
- `getInt()`
- `RuntimeException()`
- `format()`
- `getInt()`
- `if()`
- `getLong()`
- `RuntimeException()`
- `format()`
- `getLong()`
- `if()`
- `getFloat()`
- `RuntimeException()`
- `format()`
- `getFloat()`
- `if()`
- `getDouble()`
- `RuntimeException()`
- `format()`
- `getDouble()`
- `if()`
- `getBoolean()`
- `RuntimeException()`
- `format()`
- `getBoolean()`
- `if()`
- `getString()`

_(... and 26 more)_

### Types/Classes (1 found)

- `Utils`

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

# Documentation: JniSinkValidationHandler.java

## File Metadata
- **Path:** `java/connector-node/risingwave-connector-service/src/main/java/com/risingwave/connector/JniSinkValidationHandler.java`
- **Type:** .java
- **Size:** 3717 characters, 76 lines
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

package com.risingwave.connector;

import static com.risingwave.connector.SinkUtils.getConnectorName;

import com.risingwave.connector.api.TableSchema;
import com.risingwave.connector.api.sink.SinkFactory;
import com.risingwave.proto.ConnectorServiceProto;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class JniSinkValidationHandler {
    static final Logger LOG = LoggerFactory.getLogger(SinkValidationHandler.class);

    public static byte[] validate(byte[] validateSinkRequestBytes)
            throws com.google.protobuf.InvalidProtocolBufferException {
        try {
            var request =
                    ConnectorServiceProto.ValidateSinkRequest.parseFrom(validateSinkRequestBytes);
            ConnectorServiceProto.SinkParam sinkParam = request.getSinkParam();
            TableSchema tableSchema = TableSchema.fromProto(sinkParam.getTableSchema());
            String connectorName = getConnectorName(request.getSinkParam());
            SinkFactory sinkFactory = SinkUtils.getSinkFactory(connectorName);
            sinkFactory.validate(
                    tableSchema, sinkParam.getPropertiesMap(), sinkParam.getSinkType());

            return ConnectorServiceProto.ValidateSinkResponse.newBuilder().build().toByteArray();
        } catch (IllegalArgumentException e) {
            LOG.error("sink validation failed", e);
            // Extract useful information from the error thrown by Jackson and convert it into a
            // more concise message.
            String errorMessage = e.getLocalizedMessage();
            Pattern missingFieldPattern = Pattern.compile("Missing creator property '([^']*)'");
            Pattern unrecognizedFieldPattern = Pattern.compile("Unrecognized field \"([^\"]*)\"");
            Matcher missingFieldMatcher = missingFieldPattern.matcher(errorMessage);
            Matcher unrecognizedFieldMatcher = unrecognizedFieldPattern.matcher(errorMessage);
            if (missingFieldMatcher.find()) {
                errorMessage = "missing field `" + missingFieldMatcher.group(1) + "`";
            } else if (unrecognizedFieldMatcher.find()) {
                errorMessage = "unknown field `" + unrecognizedFieldMatcher.group(1) + "`";
            }
            return ConnectorServiceProto.ValidateSinkResponse.newBuilder()
                    .setError(
                            ConnectorServiceProto.ValidationError.newBuilder()
                                    .setErrorMessage(errorMessage)
                                    .build())
                    .build()
                    .toByteArray();
        } catch (Exception e) {
            LOG.error("sink validation failed", e);
            return ConnectorServiceProto.ValidateSinkResponse.newBuilder()
                    .setError(
                            ConnectorServiceProto.ValidationError.newBuilder()
                                    .setErrorMessage(e.getMessage())
                                    .build())
                    .build()
                    .toByteArray();
        }
    }
}

```

## High-Level Overview

This file (`JniSinkValidationHandler.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 76
- Total characters: 3717
- Identifiers found: 37

### Extracted Identifiers

The following 37 identifiers were extracted from this file:

- `ConnectorServiceProto`
- `IllegalArgumentException`
- `InvalidProtocolBufferException`
- `JniSinkValidationHandler`
- `LoggerFactory`
- `RisingWave`
- `SinkFactory`
- `SinkParam`
- `SinkUtils`
- `SinkValidationHandler`
- `TableSchema`
- `ValidateSinkRequest`
- `ValidateSinkResponse`
- `ValidationError`
- `build`
- `catch`
- `compile`
- `error`
- `find`
- `fromProto`
- `getConnectorName`
- `getLocalizedMessage`
- `getLogger`
- `getMessage`
- `getPropertiesMap`
- `getSinkFactory`
- `getSinkParam`
- `getSinkType`
- `getTableSchema`
- `group`
- `matcher`
- `newBuilder`
- `parseFrom`
- `setError`
- `setErrorMessage`
- `toByteArray`
- `validate`

## Code Structure

### Functions/Methods (46 found)

- `0()`
- `getLogger()`
- `validate()`
- `parseFrom()`
- `getSinkParam()`
- `fromProto()`
- `getTableSchema()`
- `getConnectorName()`
- `getSinkParam()`
- `getSinkFactory()`
- `validate()`
- `getPropertiesMap()`
- `getSinkType()`
- `newBuilder()`
- `build()`
- `toByteArray()`
- `catch()`
- `error()`
- `getLocalizedMessage()`
- `compile()`
- `compile()`
- `matcher()`
- `matcher()`
- `if()`
- `find()`
- `group()`
- `if()`
- `find()`
- `group()`
- `newBuilder()`

_(... and 16 more)_

### Types/Classes (1 found)

- `JniSinkValidationHandler`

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

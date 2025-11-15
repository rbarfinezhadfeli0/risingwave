# Documentation: Binding.java

## File Metadata
- **Path:** `java/java-binding/src/main/java/com/risingwave/java/binding/Binding.java`
- **Type:** .java
- **Size:** 4071 characters, 110 lines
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

import io.questdb.jar.jni.JarJniLoader;

public class Binding {
    private static final boolean IS_EMBEDDED_CONNECTOR =
            Boolean.parseBoolean(System.getProperty("is_embedded_connector"));

    static {
        if (!IS_EMBEDDED_CONNECTOR) {
            JarJniLoader.loadLib(Binding.class, "/risingwave/jni", "risingwave_java_binding");
        }
    }

    static void ensureInitialized() {}

    public static native void tracingSlf4jEvent(
            String threadName, String name, int level, String message, String stackTrace);

    public static native boolean tracingSlf4jEventEnabled(int level);

    /**
     * Used to get the default number of vnodes for a table, if its `maybeVnodeCount` field is not
     * set.
     */
    public static native int defaultVnodeCount();

    static native long iteratorNewStreamChunk(long pointer);

    static native boolean iteratorNext(long pointer);

    static native void iteratorClose(long pointer);

    static native long newStreamChunkFromPayload(byte[] streamChunkPayload);

    static native long newStreamChunkFromPretty(String str);

    static native void streamChunkClose(long pointer);

    static native byte[] iteratorGetKey(long pointer);

    static native int iteratorGetOp(long pointer);

    static native boolean iteratorIsNull(long pointer, int index);

    static native short iteratorGetInt16Value(long pointer, int index);

    static native int iteratorGetInt32Value(long pointer, int index);

    static native long iteratorGetInt64Value(long pointer, int index);

    static native float iteratorGetFloatValue(long pointer, int index);

    static native double iteratorGetDoubleValue(long pointer, int index);

    static native boolean iteratorGetBooleanValue(long pointer, int index);

    static native String iteratorGetStringValue(long pointer, int index);

    static native java.time.LocalDateTime iteratorGetTimestampValue(long pointer, int index);

    static native java.time.OffsetDateTime iteratorGetTimestamptzValue(long pointer, int index);

    static native java.math.BigDecimal iteratorGetDecimalValue(long pointer, int index);

    static native java.time.LocalTime iteratorGetTimeValue(long pointer, int index);

    static native java.time.LocalDate iteratorGetDateValue(long pointer, int index);

    static native String iteratorGetIntervalValue(long pointer, int index);

    static native String iteratorGetJsonbValue(long pointer, int index);

    static native byte[] iteratorGetByteaValue(long pointer, int index);

    // TODO: object or object array?
    static native Object iteratorGetArrayValue(long pointer, int index, Class<?> clazz);

    public static native boolean sendCdcSourceMsgToChannel(long channelPtr, byte[] msg);

    public static native boolean sendCdcSourceErrorToChannel(long channelPtr, String errorMsg);

    public static native void cdcSourceSenderClose(long channelPtr);

    public static native com.risingwave.java.binding.JniSinkWriterStreamRequest
            recvSinkWriterRequestFromChannel(long channelPtr);

    public static native boolean sendSinkWriterResponseToChannel(long channelPtr, byte[] msg);

    public static native boolean sendSinkWriterErrorToChannel(long channelPtr, String msg);

    public static native byte[] recvSinkCoordinatorRequestFromChannel(long channelPtr);

    public static native boolean sendSinkCoordinatorResponseToChannel(long channelPtr, byte[] msg);
}

```

## High-Level Overview

This file (`Binding.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 110
- Total characters: 4071
- Identifiers found: 51

### Extracted Identifiers

The following 51 identifiers were extracted from this file:

- `BigDecimal`
- `Binding`
- `JarJniLoader`
- `JniSinkWriterStreamRequest`
- `LocalDate`
- `LocalDateTime`
- `LocalTime`
- `OffsetDateTime`
- `RisingWave`
- `cdcSourceSenderClose`
- `defaultVnodeCount`
- `ensureInitialized`
- `getProperty`
- `is_embedded_connector`
- `iteratorClose`
- `iteratorGetArrayValue`
- `iteratorGetBooleanValue`
- `iteratorGetByteaValue`
- `iteratorGetDateValue`
- `iteratorGetDecimalValue`
- `iteratorGetDoubleValue`
- `iteratorGetFloatValue`
- `iteratorGetInt16Value`
- `iteratorGetInt32Value`
- `iteratorGetInt64Value`
- `iteratorGetIntervalValue`
- `iteratorGetJsonbValue`
- `iteratorGetKey`
- `iteratorGetOp`
- `iteratorGetStringValue`
- `iteratorGetTimeValue`
- `iteratorGetTimestampValue`
- `iteratorGetTimestamptzValue`
- `iteratorIsNull`
- `iteratorNewStreamChunk`
- `iteratorNext`
- `loadLib`
- `newStreamChunkFromPayload`
- `newStreamChunkFromPretty`
- `parseBoolean`
- `recvSinkCoordinatorRequestFromChannel`
- `recvSinkWriterRequestFromChannel`
- `risingwave_java_binding`
- `sendCdcSourceErrorToChannel`
- `sendCdcSourceMsgToChannel`
- `sendSinkCoordinatorResponseToChannel`
- `sendSinkWriterErrorToChannel`
- `sendSinkWriterResponseToChannel`
- `streamChunkClose`
- `tracingSlf4jEvent`

_(... and 1 more)_

## Code Structure

### Functions/Methods (42 found)

- `0()`
- `parseBoolean()`
- `getProperty()`
- `if()`
- `loadLib()`
- `ensureInitialized()`
- `tracingSlf4jEvent()`
- `tracingSlf4jEventEnabled()`
- `defaultVnodeCount()`
- `iteratorNewStreamChunk()`
- `iteratorNext()`
- `iteratorClose()`
- `newStreamChunkFromPayload()`
- `newStreamChunkFromPretty()`
- `streamChunkClose()`
- `iteratorGetKey()`
- `iteratorGetOp()`
- `iteratorIsNull()`
- `iteratorGetInt16Value()`
- `iteratorGetInt32Value()`
- `iteratorGetInt64Value()`
- `iteratorGetFloatValue()`
- `iteratorGetDoubleValue()`
- `iteratorGetBooleanValue()`
- `iteratorGetStringValue()`
- `iteratorGetTimestampValue()`
- `iteratorGetTimestamptzValue()`
- `iteratorGetDecimalValue()`
- `iteratorGetTimeValue()`
- `iteratorGetDateValue()`

_(... and 12 more)_

### Types/Classes (1 found)

- `Binding`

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

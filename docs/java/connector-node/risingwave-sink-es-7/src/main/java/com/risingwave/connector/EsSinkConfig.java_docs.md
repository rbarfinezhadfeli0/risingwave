# Documentation: EsSinkConfig.java

## File Metadata
- **Path:** `java/connector-node/risingwave-sink-es-7/src/main/java/com/risingwave/connector/EsSinkConfig.java`
- **Type:** .java
- **Size:** 4124 characters, 158 lines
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

package com.risingwave.connector;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.risingwave.connector.api.sink.CommonSinkConfig;

public class EsSinkConfig extends CommonSinkConfig {
    /** Required */
    private String url;

    /** Optional */
    @JsonProperty(value = "index")
    private String index;

    /** Optional, delimiter for generating id */
    @JsonProperty(value = "delimiter")
    private String delimiter;

    @JsonProperty(value = "username")
    private String username;

    @JsonProperty(value = "password")
    private String password;

    @JsonProperty(value = "index_column")
    private String indexColumn;

    @JsonProperty(value = "retry_on_conflict")
    private Integer retryOnConflict;

    @JsonProperty(value = "batch_num_messages")
    private Integer batchNumMessages;

    @JsonProperty(value = "batch_size_kb")
    private Integer batchSizeKb;

    @JsonProperty(value = "concurrent_requests")
    private Integer concurrentRequests;

    @JsonProperty(value = "routing_column")
    private String routingColumn;

    @JsonCreator
    public EsSinkConfig(@JsonProperty(value = "url") String url) {
        this.url = url;
    }

    public String getUrl() {
        return url;
    }

    public String getIndex() {
        return index;
    }

    public EsSinkConfig withIndex(String index) {
        this.index = index;
        return this;
    }

    public String getDelimiter() {
        return delimiter;
    }

    public String getUsername() {
        return username;
    }

    public String getPassword() {
        return password;
    }

    public EsSinkConfig withDelimiter(String delimiter) {
        this.delimiter = delimiter;
        return this;
    }

    public EsSinkConfig withUsername(String username) {
        this.username = username;
        return this;
    }

    public EsSinkConfig withPassword(String password) {
        this.password = password;
        return this;
    }

    public String getIndexColumn() {
        return indexColumn;
    }

    public EsSinkConfig withIndexColumn(String indexColumn) {
        this.indexColumn = indexColumn;
        return this;
    }

    public Integer getBatchNumMessages() {
        return this.batchNumMessages == null ? 1000 : this.batchNumMessages;
    }

    public EsSinkConfig withBatchNumMessages(Integer batchNumMessages) {
        this.batchNumMessages = batchNumMessages;
        return this;
    }

    public Integer getBatchSizeKb() {
        return this.batchSizeKb == null ? 5 * 1024 : this.batchSizeKb;
    }

    public EsSinkConfig withBatchSizeKb(Integer batchSizeKb) {
        this.batchSizeKb = batchSizeKb;
        return this;
    }

    public Integer getRetryOnConflict() {
        return this.retryOnConflict == null ? 3 : this.retryOnConflict;
    }

    public EsSinkConfig withRetryOnConflict(Integer retryOnConflict) {
        this.retryOnConflict = retryOnConflict;
        return this;
    }

    public Integer getConcurrentRequests() {
        return this.concurrentRequests == null ? 1 : this.concurrentRequests;
    }

    public EsSinkConfig withConcurrentRequests(Integer concurrentRequests) {
        this.concurrentRequests = concurrentRequests;
        return this;
    }

    public String getRoutingColumn() {
        return routingColumn;
    }

    public EsSinkConfig withRoutingColumn(String routingColumn) {
        this.routingColumn = routingColumn;
        return this;
    }
}

```

## High-Level Overview

This file (`EsSinkConfig.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 158
- Total characters: 4124
- Identifiers found: 32

### Extracted Identifiers

The following 32 identifiers were extracted from this file:

- `CommonSinkConfig`
- `EsSinkConfig`
- `JsonCreator`
- `JsonProperty`
- `RisingWave`
- `batch_num_messages`
- `batch_size_kb`
- `concurrent_requests`
- `getBatchNumMessages`
- `getBatchSizeKb`
- `getConcurrentRequests`
- `getDelimiter`
- `getIndex`
- `getIndexColumn`
- `getPassword`
- `getRetryOnConflict`
- `getRoutingColumn`
- `getUrl`
- `getUsername`
- `index_column`
- `retry_on_conflict`
- `routing_column`
- `withBatchNumMessages`
- `withBatchSizeKb`
- `withConcurrentRequests`
- `withDelimiter`
- `withIndex`
- `withIndexColumn`
- `withPassword`
- `withRetryOnConflict`
- `withRoutingColumn`
- `withUsername`

## Code Structure

### Functions/Methods (34 found)

- `0()`
- `JsonProperty()`
- `JsonProperty()`
- `JsonProperty()`
- `JsonProperty()`
- `JsonProperty()`
- `JsonProperty()`
- `JsonProperty()`
- `JsonProperty()`
- `JsonProperty()`
- `JsonProperty()`
- `EsSinkConfig()`
- `JsonProperty()`
- `getUrl()`
- `getIndex()`
- `withIndex()`
- `getDelimiter()`
- `getUsername()`
- `getPassword()`
- `withDelimiter()`
- `withUsername()`
- `withPassword()`
- `getIndexColumn()`
- `withIndexColumn()`
- `getBatchNumMessages()`
- `withBatchNumMessages()`
- `getBatchSizeKb()`
- `withBatchSizeKb()`
- `getRetryOnConflict()`
- `withRetryOnConflict()`

_(... and 4 more)_

### Types/Classes (1 found)

- `EsSinkConfig`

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

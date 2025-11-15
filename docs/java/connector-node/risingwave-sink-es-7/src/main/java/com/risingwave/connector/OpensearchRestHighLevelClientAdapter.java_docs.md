# Documentation: OpensearchRestHighLevelClientAdapter.java

## File Metadata
- **Path:** `java/connector-node/risingwave-sink-es-7/src/main/java/com/risingwave/connector/OpensearchRestHighLevelClientAdapter.java`
- **Type:** .java
- **Size:** 3078 characters, 79 lines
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

import java.io.IOException;
import org.apache.http.HttpHost;
import org.apache.http.auth.AuthScope;
import org.apache.http.auth.UsernamePasswordCredentials;
import org.apache.http.client.CredentialsProvider;
import org.apache.http.impl.client.BasicCredentialsProvider;
import org.opensearch.action.bulk.BulkRequest;
import org.opensearch.action.bulk.BulkResponse;
import org.opensearch.client.Cancellable;
import org.opensearch.client.RequestOptions;
import org.opensearch.client.RestClientBuilder;
import org.opensearch.client.RestHighLevelClient;
import org.opensearch.core.action.ActionListener;

public class OpensearchRestHighLevelClientAdapter implements AutoCloseable {
    RestHighLevelClient opensearchClient;

    private static RestClientBuilder configureRestClientBuilder(
            RestClientBuilder builder, EsSinkConfig config) {
        // Possible config:
        // 1. Connection path prefix
        // 2. Username and password
        if (config.getPassword() != null && config.getUsername() != null) {
            final CredentialsProvider credentialsProvider = new BasicCredentialsProvider();
            credentialsProvider.setCredentials(
                    AuthScope.ANY,
                    new UsernamePasswordCredentials(config.getUsername(), config.getPassword()));
            builder.setHttpClientConfigCallback(
                    httpClientBuilder ->
                            httpClientBuilder.setDefaultCredentialsProvider(credentialsProvider));
        }
        // 3. Timeout
        return builder;
    }

    public OpensearchRestHighLevelClientAdapter(HttpHost host, EsSinkConfig config) {
        this.opensearchClient =
                new org.opensearch.client.RestHighLevelClient(
                        configureRestClientBuilder(
                                org.opensearch.client.RestClient.builder(host), config));
    }

    @Override
    public void close() throws IOException {
        opensearchClient.close();
    }

    public boolean ping(org.opensearch.client.RequestOptions options) throws IOException {
        boolean flag = opensearchClient.ping(options);
        return flag;
    }

    public Cancellable bulkAsync(
            BulkRequest bulkRequest,
            RequestOptions options,
            ActionListener<BulkResponse> listener) {
        Cancellable cancellable = opensearchClient.bulkAsync(bulkRequest, options, listener);
        return cancellable;
    }
}

```

## High-Level Overview

This file (`OpensearchRestHighLevelClientAdapter.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 79
- Total characters: 3078
- Identifiers found: 26

### Extracted Identifiers

The following 26 identifiers were extracted from this file:

- `ActionListener`
- `AuthScope`
- `AutoCloseable`
- `BasicCredentialsProvider`
- `BulkRequest`
- `BulkResponse`
- `CredentialsProvider`
- `EsSinkConfig`
- `HttpHost`
- `OpensearchRestHighLevelClientAdapter`
- `RequestOptions`
- `RestClient`
- `RestClientBuilder`
- `RestHighLevelClient`
- `RisingWave`
- `UsernamePasswordCredentials`
- `builder`
- `bulkAsync`
- `close`
- `configureRestClientBuilder`
- `getPassword`
- `getUsername`
- `ping`
- `setCredentials`
- `setDefaultCredentialsProvider`
- `setHttpClientConfigCallback`

## Code Structure

### Functions/Methods (22 found)

- `0()`
- `configureRestClientBuilder()`
- `if()`
- `getPassword()`
- `getUsername()`
- `BasicCredentialsProvider()`
- `setCredentials()`
- `UsernamePasswordCredentials()`
- `getUsername()`
- `getPassword()`
- `setHttpClientConfigCallback()`
- `setDefaultCredentialsProvider()`
- `OpensearchRestHighLevelClientAdapter()`
- `RestHighLevelClient()`
- `configureRestClientBuilder()`
- `builder()`
- `close()`
- `close()`
- `ping()`
- `ping()`
- `bulkAsync()`
- `bulkAsync()`

### Types/Classes (1 found)

- `OpensearchRestHighLevelClientAdapter`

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

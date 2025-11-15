# Documentation: HummockReadDemo.java

## File Metadata
- **Path:** `java/java-binding-integration-test/src/main/java/com/risingwave/java/binding/HummockReadDemo.java`
- **Type:** .java
- **Size:** 4139 characters, 105 lines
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

import static com.risingwave.java.binding.Utils.validateRow;

import com.risingwave.java.utils.MetaClient;
import com.risingwave.proto.Catalog.Table;
import com.risingwave.proto.Hummock.HummockVersion;
import com.risingwave.proto.JavaBinding.KeyRange;
import com.risingwave.proto.JavaBinding.KeyRange.Bound;
import com.risingwave.proto.JavaBinding.ReadPlan;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ScheduledFuture;
import java.util.concurrent.ScheduledThreadPoolExecutor;

/** Hello world! */
public class HummockReadDemo {
    public static void main(String[] args) {
        String objectStore = System.getenv("OBJECT_STORE");
        String dbName = System.getenv("DB_NAME");
        String tableName = System.getenv("TABLE_NAME");
        String metaAddr = System.getenv("META_ADDR");
        String dataDir = System.getenv("DATA_DIR");

        ScheduledThreadPoolExecutor scheduledThreadPool = new ScheduledThreadPoolExecutor(2);

        KeyRange keyRange =
                KeyRange.newBuilder()
                        .setRightBound(Bound.UNBOUNDED)
                        .setLeftBound(Bound.UNBOUNDED)
                        .build();
        try (MetaClient metaClient = new MetaClient(metaAddr, scheduledThreadPool)) {
            ScheduledFuture<?> heartbeatFuture =
                    metaClient.startHeartbeatLoop(Duration.ofMillis(1000));
            HummockVersion version = metaClient.pinVersion();
            Table tableCatalog = metaClient.getTable(dbName, tableName);

            int vnodeCount = Binding.defaultVnodeCount();
            if (tableCatalog.hasMaybeVnodeCount()) {
                vnodeCount = tableCatalog.getMaybeVnodeCount();
            }

            List<Integer> vnodeList = new ArrayList<>();
            for (int i = 0; i < vnodeCount; i++) {
                vnodeList.add(i);
            }

            long epoch = 0;

            if (version.getStateTableInfo().containsKey(tableCatalog.getId())) {
                epoch = version.getStateTableInfo().get(tableCatalog.getId()).getCommittedEpoch();
            }

            ReadPlan readPlan =
                    ReadPlan.newBuilder()
                            .setDataDir(dataDir)
                            .setObjectStoreUrl(objectStore)
                            .setKeyRange(keyRange)
                            .setTableId(tableCatalog.getId())
                            .setEpoch(epoch)
                            .setVersion(version)
                            .setTableCatalog(tableCatalog)
                            .addAllVnodeIds(vnodeList)
                            .build();

            try (HummockIterator iter = new HummockIterator(readPlan)) {
                int count = 0;
                while (true) {
                    KeyedRow row = iter.next();
                    if (row == null) {
                        break;
                    }
                    count += 1;
                    validateRow(row);
                }
                int expectedCount = 30000;
                if (count != expectedCount) {
                    throw new RuntimeException(
                            String.format("row count is %s, should be %s", count, expectedCount));
                }
            } finally {
                metaClient.unpinVersion(version);
                heartbeatFuture.cancel(true);
            }
        } finally {
            scheduledThreadPool.shutdown();
        }
    }
}

```

## High-Level Overview

This file (`HummockReadDemo.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 105
- Total characters: 4139
- Identifiers found: 49

### Extracted Identifiers

The following 49 identifiers were extracted from this file:

- `ArrayList`
- `HummockIterator`
- `HummockReadDemo`
- `HummockVersion`
- `JavaBinding`
- `KeyRange`
- `KeyedRow`
- `MetaClient`
- `ReadPlan`
- `RisingWave`
- `RuntimeException`
- `ScheduledFuture`
- `ScheduledThreadPoolExecutor`
- `add`
- `addAllVnodeIds`
- `build`
- `cancel`
- `containsKey`
- `defaultVnodeCount`
- `for`
- `format`
- `get`
- `getCommittedEpoch`
- `getId`
- `getMaybeVnodeCount`
- `getStateTableInfo`
- `getTable`
- `getenv`
- `hasMaybeVnodeCount`
- `main`
- `newBuilder`
- `next`
- `ofMillis`
- `pinVersion`
- `setDataDir`
- `setEpoch`
- `setKeyRange`
- `setLeftBound`
- `setObjectStoreUrl`
- `setRightBound`
- `setTableCatalog`
- `setTableId`
- `setVersion`
- `shutdown`
- `startHeartbeatLoop`
- `try`
- `unpinVersion`
- `validateRow`
- `while`

## Code Structure

### Functions/Methods (55 found)

- `0()`
- `main()`
- `getenv()`
- `getenv()`
- `getenv()`
- `getenv()`
- `getenv()`
- `ScheduledThreadPoolExecutor()`
- `newBuilder()`
- `setRightBound()`
- `setLeftBound()`
- `build()`
- `try()`
- `MetaClient()`
- `startHeartbeatLoop()`
- `ofMillis()`
- `pinVersion()`
- `getTable()`
- `defaultVnodeCount()`
- `if()`
- `hasMaybeVnodeCount()`
- `getMaybeVnodeCount()`
- `for()`
- `add()`
- `if()`
- `getStateTableInfo()`
- `containsKey()`
- `getId()`
- `getStateTableInfo()`
- `get()`

_(... and 25 more)_

### Types/Classes (1 found)

- `HummockReadDemo`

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

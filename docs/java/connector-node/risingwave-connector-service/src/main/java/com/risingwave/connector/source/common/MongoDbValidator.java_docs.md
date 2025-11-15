# Documentation: MongoDbValidator.java

## File Metadata
- **Path:** `java/connector-node/risingwave-connector-service/src/main/java/com/risingwave/connector/source/common/MongoDbValidator.java`
- **Type:** .java
- **Size:** 5737 characters, 142 lines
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

import com.mongodb.ConnectionString;
import com.mongodb.client.MongoClient;
import com.mongodb.client.MongoClients;
import java.util.List;
import java.util.Map;
import org.bson.BsonDocument;
import org.bson.Document;
import org.bson.conversions.Bson;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class MongoDbValidator extends DatabaseValidator {
    private static final Logger LOG = LoggerFactory.getLogger(MongoDbValidator.class);

    String mongodbUrl;
    boolean isShardedCluster;

    ConnectionString connStr;
    MongoClient client;
    static final String USERS = "users";
    static final String ROLES = "roles";
    static final String INHERITED_ROLES = "inheritedRoles";
    static final String INHERITED_PRIVILEGES = "inheritedPrivileges";

    public MongoDbValidator(Map<String, String> userProps) {
        this.mongodbUrl = userProps.get("mongodb.url");
        this.connStr = new ConnectionString(mongodbUrl);
        this.isShardedCluster = false;
        this.client = MongoClients.create(connStr.toString());
    }

    @Override
    public void validateDbConfig() {
        // check connectivity
        try (MongoClient mongoClient = MongoClients.create(mongodbUrl)) {
            var desc = mongoClient.getClusterDescription();
            LOG.info("test connectivity: MongoDB cluster description: {}", desc);
        }
    }

    boolean checkReadRoleForAdminDb(List<Document> roles) {
        for (Document roleDoc : roles) {
            var db = roleDoc.getString("db");
            var role = roleDoc.getString("role");
            if (db.equals("admin")
                    && (role.equals("readWrite")
                            || role.equals("read")
                            || role.equals("readWriteAnyDatabase")
                            || roles.equals("readAnyDatabase"))) {
                LOG.info("user has the appropriate roles to read the admin database");
                return true;
            }
        }
        return false;
    }

    @Override
    void validateUserPrivilege() {
        // https://debezium.io/documentation/reference/stable/connectors/mongodb.html#setting-up-mongodb
        // You must also have a MongoDB user that has the appropriate roles to read the admin
        // database where the oplog can be read. Additionally, the user must also be able to read
        // the config database in the configuration server of a sharded cluster and must have
        // listDatabases privilege action. When change streams are used (the default) the user also
        // must have cluster-wide privilege actions find and changeStream.

        if (null != connStr.getCredential()) {
            var secret = connStr.getCredential();
            var authDb = client.getDatabase(secret.getSource());

            Bson command =
                    BsonDocument.parse(
                            String.format(
                                    "{usersInfo: \"%s\", showPrivileges: true}",
                                    secret.getUserName()));

            Document ret = authDb.runCommand(command);
            LOG.info("mongodb userInfo: {}", ret.toJson());

            List<Document> users = ret.getEmbedded(List.of(USERS), List.class);
            LOG.info("mongodb users => {}", users);
            if (users.isEmpty()) {
                throw new CdcConnectorException("user not found in the database");
            }

            // https://debezium.io/documentation/reference/stable/connectors/mongodb.html#setting-up-mongodb
            // You must also have a MongoDB user that has the appropriate roles to read the admin
            // database where the oplog can be read.   boolean hasReadForAdmin = false;
            Document user = users.get(0);
            List<Document> roles = user.getEmbedded(List.of(ROLES), List.class);
            boolean hasReadForAdmin = false;
            if (!roles.isEmpty()) {
                // check direct roles
                hasReadForAdmin = checkReadRoleForAdminDb(roles);
                if (!hasReadForAdmin) {
                    // check inherited roles
                    List<Document> inheriRoles =
                            user.getEmbedded(List.of(INHERITED_ROLES), List.class);
                    if (!inheriRoles.isEmpty()) {
                        hasReadForAdmin = checkReadRoleForAdminDb(inheriRoles);
                    }
                }
            }
            if (!hasReadForAdmin) {
                throw new CdcConnectorException(
                        "user does not have the appropriate roles to read the admin database");
            }

            // When change streams are used (the default) the user also
            // must have cluster-wide privilege actions find and changeStream.
            // TODO: may check the privilege actions find and changeStream
        }

        // TODO: may check privilege for sharded cluster
    }

    @Override
    void validateTable() {
        // do nothing since MongoDB is schemaless
    }

    @Override
    boolean isCdcSourceJob() {
        return false;
    }
}

```

## High-Level Overview

This file (`MongoDbValidator.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 142
- Total characters: 5737
- Identifiers found: 35

### Extracted Identifiers

The following 35 identifiers were extracted from this file:

- `BsonDocument`
- `CdcConnectorException`
- `ConnectionString`
- `DatabaseValidator`
- `LoggerFactory`
- `MongoClient`
- `MongoClients`
- `MongoDbValidator`
- `RisingWave`
- `checkReadRoleForAdminDb`
- `create`
- `equals`
- `for`
- `format`
- `get`
- `getClusterDescription`
- `getCredential`
- `getDatabase`
- `getEmbedded`
- `getLogger`
- `getSource`
- `getString`
- `getUserName`
- `info`
- `isCdcSourceJob`
- `isEmpty`
- `parse`
- `runCommand`
- `toJson`
- `toString`
- `try`
- `used`
- `validateDbConfig`
- `validateTable`
- `validateUserPrivilege`

## Code Structure

### Functions/Methods (59 found)

- `0()`
- `getLogger()`
- `MongoDbValidator()`
- `get()`
- `ConnectionString()`
- `create()`
- `toString()`
- `validateDbConfig()`
- `try()`
- `create()`
- `getClusterDescription()`
- `info()`
- `checkReadRoleForAdminDb()`
- `for()`
- `getString()`
- `getString()`
- `if()`
- `equals()`
- `equals()`
- `equals()`
- `equals()`
- `equals()`
- `info()`
- `validateUserPrivilege()`
- `used()`
- `if()`
- `getCredential()`
- `getCredential()`
- `getDatabase()`
- `getSource()`

_(... and 29 more)_

### Types/Classes (1 found)

- `MongoDbValidator`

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

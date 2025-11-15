# Documentation: create_subscription.rs

## File Metadata
- **Path:** `src/frontend/src/handler/create_subscription.rs`
- **Type:** .rs
- **Size:** 4009 characters, 111 lines
- **Language:** RS

## Original Source

```rs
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

use std::rc::Rc;

use either::Either;
use pgwire::pg_response::{PgResponse, StatementType};
use risingwave_common::catalog::UserId;
use risingwave_sqlparser::ast::CreateSubscriptionStatement;

use super::{HandlerArgs, RwPgResponse};
use crate::catalog::subscription_catalog::{
    SubscriptionCatalog, SubscriptionId, SubscriptionState,
};
use crate::error::Result;
use crate::scheduler::streaming_manager::CreatingStreamingJobInfo;
use crate::session::SessionImpl;
use crate::{Binder, OptimizerContext, OptimizerContextRef};

pub fn create_subscription_catalog(
    session: &SessionImpl,
    context: OptimizerContextRef,
    stmt: CreateSubscriptionStatement,
) -> Result<SubscriptionCatalog> {
    let db_name = &session.database();
    let (subscription_schema_name, subscription_name) =
        Binder::resolve_schema_qualified_name(db_name, stmt.subscription_name.clone())?;
    let (table_schema_name, subscription_from_table_name) =
        Binder::resolve_schema_qualified_name(db_name, stmt.subscription_from.clone())?;
    let (table_database_id, table_schema_id) =
        session.get_database_and_schema_id_for_create(table_schema_name.clone())?;
    let (subscription_database_id, subscription_schema_id) =
        session.get_database_and_schema_id_for_create(subscription_schema_name.clone())?;
    let definition = context.normalized_sql().to_owned();
    let dependent_table_id = session
        .get_table_by_name(
            &subscription_from_table_name,
            table_database_id,
            table_schema_id,
        )?
        .id;

    let mut subscription_catalog = SubscriptionCatalog {
        id: SubscriptionId::placeholder(),
        name: subscription_name,
        definition,
        retention_seconds: 0,
        database_id: subscription_database_id,
        schema_id: subscription_schema_id,
        dependent_table_id,
        owner: UserId::new(session.user_id()),
        initialized_at_epoch: None,
        created_at_epoch: None,
        created_at_cluster_version: None,
        initialized_at_cluster_version: None,
        subscription_state: SubscriptionState::Init,
    };

    subscription_catalog.set_retention_seconds(context.with_options())?;

    Ok(subscription_catalog)
}

pub async fn handle_create_subscription(
    handle_args: HandlerArgs,
    stmt: CreateSubscriptionStatement,
) -> Result<RwPgResponse> {
    let session = handle_args.session.clone();

    if let Either::Right(resp) = session.check_relation_name_duplicated(
        stmt.subscription_name.clone(),
        StatementType::CREATE_SUBSCRIPTION,
        stmt.if_not_exists,
    )? {
        return Ok(resp);
    };
    let subscription_catalog = {
        let context = Rc::new(OptimizerContext::from_handler_args(handle_args));
        create_subscription_catalog(&session, context.clone(), stmt)?
    };

    let _job_guard =
        session
            .env()
            .creating_streaming_job_tracker()
            .guard(CreatingStreamingJobInfo::new(
                session.session_id(),
                subscription_catalog.database_id,
                subscription_catalog.schema_id,
                subscription_catalog.name.clone(),
            ));

    let catalog_writer = session.catalog_writer()?;
    catalog_writer
        .create_subscription(subscription_catalog.to_proto())
        .await?;

    Ok(PgResponse::empty_result(StatementType::CREATE_SUBSCRIPTION))
}

```

## High-Level Overview

This file (`create_subscription.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 111
- Total characters: 4009
- Identifiers found: 66

### Extracted Identifiers

The following 66 identifiers were extracted from this file:

- `CreateSubscriptionStatement`
- `CreatingStreamingJobInfo`
- `HandlerArgs`
- `OptimizerContext`
- `OptimizerContextRef`
- `PgResponse`
- `Right`
- `RisingWave`
- `RwPgResponse`
- `SessionImpl`
- `StatementType`
- `SubscriptionCatalog`
- `SubscriptionId`
- `SubscriptionState`
- `UserId`
- `catalog_writer`
- `check_relation_name_duplicated`
- `clone`
- `create_subscription`
- `create_subscription_catalog`
- `created_at_cluster_version`
- `created_at_epoch`
- `creating_streaming_job_tracker`
- `database`
- `database_id`
- `db_name`
- `dependent_table_id`
- `empty_result`
- `env`
- `from_handler_args`
- `get_database_and_schema_id_for_create`
- `get_table_by_name`
- `guard`
- `handle_args`
- `handle_create_subscription`
- `if_not_exists`
- `initialized_at_cluster_version`
- `initialized_at_epoch`
- `let`
- `new`
- `normalized_sql`
- `pg_response`
- `placeholder`
- `resolve_schema_qualified_name`
- `retention_seconds`
- `risingwave_common`
- `risingwave_sqlparser`
- `schema_id`
- `session_id`
- `set_retention_seconds`

_(... and 16 more)_

## Code Structure

### Functions/Methods (2 found)

- `create_subscription_catalog()`
- `handle_create_subscription()`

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

# Documentation: license_cpu_limit.rs

## File Metadata
- **Path:** `src/tests/simulation/tests/integration_tests/license_cpu_limit.rs`
- **Type:** .rs
- **Size:** 4236 characters, 90 lines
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

use anyhow::Result;
use risingwave_common::error::AsReport;
use risingwave_simulation::cluster::{Cluster, Configuration};
use risingwave_simulation::utils::AssertResult;

/// Paid-tier key with CPU limit 20.
const KEY_20: &str = "eyJhbGciOiJSUzUxMiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJwYWlkLXRlc3QtMzIiLCJpc3MiOiJ0ZXN0LnJpc2luZ3dhdmUuY29tIiwidGllciI6InBhaWQiLCJleHAiOjIxNTA0OTU5OTksImlhdCI6MTczNzYxNTI2NywiY3B1X2NvcmVfbGltaXQiOjIwfQ.V8546BDZydv1aNk8IlVaSVlCriDtMC_75nq8CIaRPKlrltcwRJYKfK-Ru3WbKj-MDFebmW_3CqA4jR77BBtmmmtj-lPHa4qrdgrMItxm9RC_qoSU1YbI8Kb_ClYkrnFug5MAbK3wGlO8CrrjqOOt-Q5ggKChtl0uFj4zgI-S80d8Hse5LYSKHv8cU-ECKvEFe451kXE9x7nN_f8MqTSOqBwfY5o17gTD8oU3XH2k1mpesdci18kDmJPK5DeLPDYht_nRt7WGbVQvx7iiol1nzj5OBjdH_eVbX7pfk9M-JNwqZKaqfOmBbwV2F-Sf7-tK33O-XqSfXjnLAzflfjkoLQ";
/// Paid-tier key with CPU limit 100.
const KEY_100: &str = "eyJhbGciOiJSUzUxMiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJwYWlkLXRlc3QtMzIiLCJpc3MiOiJ0ZXN0LnJpc2luZ3dhdmUuY29tIiwidGllciI6InBhaWQiLCJleHAiOjIxNTA0OTU5OTksImlhdCI6MTczNzYyMzc2MywiY3B1X2NvcmVfbGltaXQiOjEwMH0.ZGQjZa6t3va5MHMHKvgMgOXVLymEvvy1Yvd6teRUgCIF7en5BYaKXWuXwwtWLpLxr7LXyIQ3LQeDXag4k_fQOUTwV4oYTLTFVF8GcJ8JvGdTjBfjnM_2helLEhjZFgXSnhEy-xTOj5yM0BbqKCwanYlSODXQtp5owalt7a0JDwpId9_O8Pl24CjImZzPZLevJ_wSu4wv2IhVjK5QhkfBKBeaOxCeJaKfMVT5AzDQ-WwtJwahr1Dk0H2BxD6Hmp4KKBFRlVwGxq9-8uKBpbrmlClSuxPreBJ_xhP3SHtBFbVfcr38uaT_Bdh-gPRPgi-59tKOWPCY2FytO-Ls1U2l7w";

#[tokio::test]
async fn test_license_cpu_limit() -> Result<()> {
    // Now 8 * 3 = 24 cores in total.
    let mut cluster = Cluster::start(Configuration {
        compute_nodes: 3,
        compute_node_cores: 8,
        ..Default::default()
    })
    .await?;

    let mut session = cluster.start_session();

    macro_rules! set_license_key {
        ($key:expr) => {
            session
                .run(format!("ALTER SYSTEM SET license_key TO '{}';", $key))
                .await?;
            tokio::time::sleep(std::time::Duration::from_secs(10)).await;
        };
    }

    macro_rules! test_paid_tier {
        () => {
            session.run("SELECT rw_test_paid_tier();").await
        };
    }

    set_license_key!("");
    let error = test_paid_tier!().unwrap_err().to_report_string();
    assert!(error.contains("feature TestPaid is only available for tier Paid and above, while the current tier is Free"), "{error}");

    // Set a license key with CPU limit 100, it should work.
    set_license_key!(KEY_100);
    test_paid_tier!().unwrap().assert_result_eq("t");

    // Set a license key with CPU limit 20, which is lower than the current CPU cores.
    // Paid-tier features should not be available.
    set_license_key!(KEY_20);
    let error = test_paid_tier!().unwrap_err().to_report_string();
    assert!(
        error.contains("the license key is currently not effective"),
        "{error}"
    );

    // Kill a compute node, the total cores will be reduced to 16, which is under the limit.
    // The paid-tier features should be available again.
    cluster.simple_kill_nodes(["compute-2"]).await;
    tokio::time::sleep(std::time::Duration::from_secs(100)).await;
    test_paid_tier!().unwrap().assert_result_eq("t");

    // Add it back, will be unavailable again.
    cluster.simple_restart_nodes(["compute-2"]).await;
    tokio::time::sleep(std::time::Duration::from_secs(100)).await;
    let error = test_paid_tier!().unwrap_err().to_report_string();
    assert!(
        error.contains("the license key is currently not effective"),
        "{error}"
    );

    // Set a license key with CPU limit 100, it should work again.
    set_license_key!(KEY_100);
    test_paid_tier!().unwrap().assert_result_eq("t");

    Ok(())
}

```

## High-Level Overview

This file (`license_cpu_limit.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 90
- Total characters: 4236
- Identifiers found: 27

### Extracted Identifiers

The following 27 identifiers were extracted from this file:

- `AsReport`
- `AssertResult`
- `RisingWave`
- `TestPaid`
- `assert_result_eq`
- `compute_node_cores`
- `compute_nodes`
- `contains`
- `default`
- `from_secs`
- `license_key`
- `macro_rules`
- `risingwave_common`
- `risingwave_simulation`
- `run`
- `rw_test_paid_tier`
- `set_license_key`
- `simple_kill_nodes`
- `simple_restart_nodes`
- `sleep`
- `start`
- `start_session`
- `test_license_cpu_limit`
- `test_paid_tier`
- `to_report_string`
- `unwrap`
- `unwrap_err`

## Code Structure

### Functions/Methods (1 found)

- `test_license_cpu_limit()`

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

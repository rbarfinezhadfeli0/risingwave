# Documentation: pg_settings.slt.part

## File Metadata
- **Path:** `e2e_test/batch/catalog/pg_settings.slt.part`
- **Type:** .part
- **Size:** 3528 characters, 129 lines
- **Language:** PART

## Original Source

```part
query TT
SELECT context, name FROM pg_catalog.pg_settings ORDER BY (context, name);
----
internal block_size_kb
internal bloom_false_positive
internal data_directory
internal parallel_compact_size_mb
internal sstable_size_mb
internal state_store
internal use_new_object_prefix_strategy
postmaster adaptive_parallelism_strategy
postmaster backup_storage_directory
postmaster backup_storage_url
postmaster barrier_interval_ms
postmaster checkpoint_frequency
postmaster enable_tracing
postmaster enforce_secret
postmaster license_key
postmaster max_concurrent_creating_streaming_jobs
postmaster pause_on_next_bootstrap
postmaster per_database_isolation
postmaster time_travel_retention_ms
user application_name
user backfill_rate_limit
user background_ddl
user batch_enable_distributed_dml
user batch_enable_lookup_join
user batch_enable_sort_agg
user batch_expr_strict_mode
user batch_parallelism
user bypass_cluster_limits
user bytea_output
user cdc_source_wait_streaming_start_timeout
user client_encoding
user client_min_messages
user create_compaction_group_for_mv
user datestyle
user disable_purify_definition
user dml_rate_limit
user enable_join_ordering
user enable_share_plan
user enable_two_phase_agg
user extra_float_digits
user force_split_distinct_agg
user force_two_phase_agg
user iceberg_engine_connection
user idle_in_transaction_session_timeout
user implicit_flush
user intervalstyle
user lock_timeout
user max_split_range_gap
user query_epoch
user query_mode
user row_security
user search_path
user server_encoding
user server_version
user server_version_num
user sink_decouple
user sink_rate_limit
user source_rate_limit
user standard_conforming_strings
user statement_timeout
user streaming_allow_jsonb_in_stream_key
user streaming_enable_bushy_join
user streaming_enable_delta_join
user streaming_enable_materialized_expressions
user streaming_enable_unaligned_join
user streaming_force_filter_inside_join
user streaming_max_parallelism
user streaming_over_window_cache_policy
user streaming_parallelism
user streaming_parallelism_for_index
user streaming_parallelism_for_materialized_view
user streaming_parallelism_for_sink
user streaming_parallelism_for_source
user streaming_parallelism_for_table
user streaming_sync_log_store_buffer_size
user streaming_sync_log_store_pause_duration_ms
user streaming_use_arrangement_backfill
user streaming_use_shared_source
user streaming_use_snapshot_backfill
user synchronize_seqscans
user timezone
user transaction_isolation
user visibility_mode

query TT
SELECT * FROM pg_catalog.pg_settings where name='dummy';
----

# https://github.com/risingwavelabs/risingwave/issues/15125
query TT
SELECT min(name) name, context FROM pg_catalog.pg_settings GROUP BY context;
----
application_name	user
adaptive_parallelism_strategy	postmaster
block_size_kb	internal

# Tab-completion of `SET` command
query T
SELECT name
FROM
  (SELECT pg_catalog.lower(name) AS name
   FROM pg_catalog.pg_settings
   WHERE context IN ('user',
                     'superuser')
   UNION ALL SELECT 'constraints'
   UNION ALL SELECT 'transaction'
   UNION ALL SELECT 'session'
   UNION ALL SELECT 'role'
   UNION ALL SELECT 'tablespace'
   UNION ALL SELECT 'all') ss
WHERE substring(name, 1, 8)='search_p';
----
search_path

# Tab-completion of `ALTER SYSTEM SET` command
query T
SELECT name
FROM
  (SELECT pg_catalog.lower(name) AS name
   FROM pg_catalog.pg_settings
   WHERE context != 'internal'
   UNION ALL SELECT 'all') ss
WHERE substring(name, 1, 7)='checkpo';
----
checkpoint_frequency

```

## High-Level Overview

This file (`pg_settings.slt.part`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 129
- Total characters: 3528
- Identifiers found: 87

### Extracted Identifiers

The following 87 identifiers were extracted from this file:

- `FROM`
- `adaptive_parallelism_strategy`
- `application_name`
- `backfill_rate_limit`
- `background_ddl`
- `backup_storage_directory`
- `backup_storage_url`
- `barrier_interval_ms`
- `batch_enable_distributed_dml`
- `batch_enable_lookup_join`
- `batch_enable_sort_agg`
- `batch_expr_strict_mode`
- `batch_parallelism`
- `block_size_kb`
- `bloom_false_positive`
- `bypass_cluster_limits`
- `bytea_output`
- `cdc_source_wait_streaming_start_timeout`
- `checkpoint_frequency`
- `client_encoding`
- `client_min_messages`
- `create_compaction_group_for_mv`
- `data_directory`
- `disable_purify_definition`
- `dml_rate_limit`
- `enable_join_ordering`
- `enable_share_plan`
- `enable_tracing`
- `enable_two_phase_agg`
- `enforce_secret`
- `extra_float_digits`
- `force_split_distinct_agg`
- `force_two_phase_agg`
- `iceberg_engine_connection`
- `idle_in_transaction_session_timeout`
- `implicit_flush`
- `license_key`
- `lock_timeout`
- `lower`
- `max_concurrent_creating_streaming_jobs`
- `max_split_range_gap`
- `min`
- `parallel_compact_size_mb`
- `pause_on_next_bootstrap`
- `per_database_isolation`
- `pg_catalog`
- `pg_settings`
- `query_epoch`
- `query_mode`
- `row_security`

_(... and 37 more)_

## Code Structure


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

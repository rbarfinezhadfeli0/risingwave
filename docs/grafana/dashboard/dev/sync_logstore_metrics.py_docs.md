# Documentation: sync_logstore_metrics.py

## File Metadata
- **Path:** `grafana/dashboard/dev/sync_logstore_metrics.py`
- **Type:** .py
- **Size:** 8774 characters, 177 lines
- **Language:** PY

## Original Source

```py
from ..common import *
from . import section


@section
def _(outer_panels: Panels):
    panels = outer_panels.sub_panel()
    clean_state = 'state="clean"'
    dirty_state = 'state="dirty"'
    return [
        outer_panels.row_collapsed(
            "Sync Log Store Metrics",
            [
                panels.timeseries_epoch(
                    "Log Store Read/Write Epoch",
                    "",
                    [
                        panels.target(
                            f"{metric('sync_log_store_latest_write_epoch')}",
                            "latest write epoch @ {{fragment_id}} {{relation}} @ actor {{actor_id}}",
                        ),
                        panels.target(
                            f"{metric('sync_log_store_latest_read_epoch')}",
                            "latest read epoch @ {{fragment_id}} {{relation}} ({{target}}) actor {{actor_id}}",
                        ),
                        panels.target(
                            f"{metric('sync_kv_log_store_buffer_unconsumed_min_epoch')}",
                            "Sync Kv log store unconsumed min epoch @ {{fragment_id}} {{relation}} ({{target}}) actor {{actor_id}}",
                        ),
                    ],
                ),
                # FIXME(kwannoel): These are missing metrics
                panels.timeseries_latency(
                    "Log Store Lag",
                    "",
                    [
                        panels.target(
                            f"(max({metric('log_store_latest_write_epoch')}) by (fragment_id, actor_id, relation)"
                            + f"- max({metric('log_store_latest_read_epoch')}) by (fragment_id, actor_id, relation)) / (2^16) / 1000",
                            "{{fragment_id}} {{relation}} @ actor {{actor_id}}",
                        ),
                    ],
                ),
                panels.timeseries_percentage(
                    "Log Store Backpressure Ratio",
                    "",
                    [
                        panels.target(
                            f"avg(rate({metric('sync_kv_log_store_wait_next_poll_ns')}[$__rate_interval])) by (target, fragment_id, actor_id, relation) / 1000000000",
                            "Backpressure @ {{fragment_id}} {{relation}} ({{target}}) actor {{actor_id}}",
                        ),
                    ],
                ),
                # FIXME(kwannoel): These are missing metrics
                panels.timeseries_latency(
                    "Log Store Consume Persistent Log Lag",
                    "",
                    [
                        panels.target(
                            f"clamp_min((max({metric('log_store_first_write_epoch')}) by (fragment_id, actor_id, relation)"
                            + f"- max({metric('log_store_latest_read_epoch')}) by (fragment_id, actor_id, relation)) / (2^16) / 1000, 0)",
                            "{{fragment_id}} {{relation}} @ actor {{actor_id}}",
                        ),
                    ],
                ),
                panels.timeseries_rowsps(
                    "Log Store Consume Throughput(rows)",
                    "",
                    [
                        panels.target(
                            f"sum(rate({metric('sync_kv_log_store_read_count')}[$__rate_interval])) by (type, target, fragment_id, relation)",
                            "{{type}} {{fragment_id}} {{relation}} ({{target}})",
                        ),
                    ],
                ),
                panels.timeseries_bytesps(
                    "Log Store Consume Throughput(MB/s)",
                    "",
                    [
                        panels.target(
                            f"sum(rate({metric('sync_kv_log_store_total_read_size')}[$__rate_interval])) by (type, target, fragment_id, relation) / (1000*1000)",
                            "{{type}} {{fragment_id}} {{relation}} ({{target}})",
                        ),
                    ],
                ),
                panels.timeseries_rowsps(
                    "Log Store Write Throughput(rows)",
                    "",
                    [
                        panels.target(
                            f"sum(rate({metric('sync_kv_log_store_storage_write_count')}[$__rate_interval])) by (fragment_id, relation)",
                            "{{fragment_id}} {{relation}}",
                        ),
                        panels.target_hidden(
                            f"sum(rate({metric('sync_kv_log_store_storage_write_count')}[$__rate_interval])) by ({NODE_LABEL}, fragment_id, actor_id, relation)",
                            "{{fragment_id}} {{relation}} @ actor {{actor_id}} {{%s}}"
                            % NODE_LABEL,
                        ),
                    ],
                ),
                panels.timeseries_count(
                    "Kv Log Store Buffer State (clean <= 0, dirty > 0)",
                    "",
                    [
                        panels.target_hidden(
                            f"sum(rate({metric('sync_kv_log_store_state')}[$__rate_interval])) by (state, fragment_id, relation)",
                            "{{state}} {{fragment_id}} {{relation}}",
                        ),
                        panels.target(
                            f"sum({metric('sync_kv_log_store_state', filter=clean_state)}) by (fragment_id, relation) - sum({metric('sync_kv_log_store_state', filter=dirty_state)}) by (fragment_id, relation)",
                            "current_state {{fragment_id}} {{relation}}",
                        ),
                    ]
                ),
                panels.timeseries_ops(
                    "Kv Log Store Write Storage Row Ops",
                    "",
                    [
                        panels.target(
                            f"sum(rate({metric('sync_kv_log_store_storage_write_count')}[$__rate_interval])) by (actor_id, target, fragment_id, relation)",
                            "{{fragment_id}} {{relation}} actor {{actor_id}} ({{target}})",
                        ),
                    ],
                ),
                panels.timeseries_bytes(
                    "Kv Log Store Write Storage Size",
                    "",
                    [
                        panels.target(
                            f"sum(rate({metric('sync_kv_log_store_storage_write_size')}[$__rate_interval])) by (actor_id, target, fragment_id, relation)",
                            "{{fragment_id}} {{relation}} actor {{actor_id}} ({{target}})",
                        ),
                    ],
                ),
                panels.timeseries_count(
                    "Kv Log Store Buffer State",
                    "",
                    [
                        panels.target(
                            f"{metric('sync_kv_log_store_buffer_unconsumed_item_count')}",
                            "Unconsumed item count @ {{fragment_id}} {{relation}} ({{target}}) actor {{actor_id}}",
                        ),
                        panels.target(
                            f"{metric('sync_kv_log_store_buffer_unconsumed_row_count')}",
                            "Unconsumed row count @ {{fragment_id}} {{relation}} ({{target}}) actor {{actor_id}}",
                        ),
                        panels.target(
                            f"{metric('sync_kv_log_store_buffer_unconsumed_epoch_count')}",
                            "Unconsumed epoch count @ {{fragment_id}} {{relation}} ({{target}}) actor {{actor_id}}",
                        ),
                    ],
                ),
                # FIXME(kwannoel): These are missing metrics
                panels.timeseries_bytes(
                    "Chunk Buffer Size",
                    "Total size of chunks buffered in a barrier",
                    [
                        panels.target(
                            f"sum({metric('stream_sink_chunk_buffer_size')}) by (fragment_id, actor_id, relation) * on(actor_id) group_left(relation) {metric('sink_info')}",
                            "sink {{fragment_id}} {{relation}} - actor {{actor_id}}",
                        ),
                    ],
                ),
                panels.timeseries_percentage(
                    "Log Store Pause Ratio",
                    "",
                    [
                        panels.target(
                            f"avg(rate({metric('sync_kv_log_store_write_pause_duration_ns')}[$__rate_interval])) by (fragment_id, relation) / 1000000000",
                            "{{fragment_id}} {{relation}}",
                        )
                    ],
                ),
            ],
        )
    ]

```

## High-Level Overview

This file (`sync_logstore_metrics.py`) is part of the RisingWave repository.

### Python Source File

This is a Python source file. Python is a high-level, interpreted programming language.

## Detailed Analysis

### File Statistics
- Total lines: 177
- Total characters: 8774
- Identifiers found: 46

### Extracted Identifiers

The following 46 identifiers were extracted from this file:

- `FIXME`
- `State`
- `Throughput`
- `actor_id`
- `avg`
- `clamp_min`
- `clean_state`
- `current_state`
- `dirty_state`
- `fragment_id`
- `group_left`
- `log_store_first_write_epoch`
- `log_store_latest_read_epoch`
- `log_store_latest_write_epoch`
- `max`
- `metric`
- `outer_panels`
- `rate`
- `row_collapsed`
- `sink_info`
- `stream_sink_chunk_buffer_size`
- `sub_panel`
- `sum`
- `sync_kv_log_store_buffer_unconsumed_epoch_count`
- `sync_kv_log_store_buffer_unconsumed_item_count`
- `sync_kv_log_store_buffer_unconsumed_min_epoch`
- `sync_kv_log_store_buffer_unconsumed_row_count`
- `sync_kv_log_store_read_count`
- `sync_kv_log_store_state`
- `sync_kv_log_store_storage_write_count`
- `sync_kv_log_store_storage_write_size`
- `sync_kv_log_store_total_read_size`
- `sync_kv_log_store_wait_next_poll_ns`
- `sync_kv_log_store_write_pause_duration_ns`
- `sync_log_store_latest_read_epoch`
- `sync_log_store_latest_write_epoch`
- `target`
- `target_hidden`
- `timeseries_bytes`
- `timeseries_bytesps`
- `timeseries_count`
- `timeseries_epoch`
- `timeseries_latency`
- `timeseries_ops`
- `timeseries_percentage`
- `timeseries_rowsps`

## Code Structure

### Functions/Methods (1 found)

- `_()`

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

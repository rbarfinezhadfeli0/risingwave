# Documentation: storage.py

## File Metadata
- **Path:** `grafana/dashboard/user/storage.py`
- **Type:** .py
- **Size:** 5972 characters, 119 lines
- **Language:** PY

## Original Source

```py
from ..common import *
from . import section


@section
def _(outer_panels: Panels):
    panels = outer_panels.sub_panel()
    mv_total_size_filter = "metric='materialized_view_total_size'"
    return [
        outer_panels.row_collapsed(
            "Storage",
            [
                panels.timeseries_bytes(
                    "Object Size",
                    """
                    Objects are classified into 3 groups:
                    - not referenced by versions: these object are being deleted from object store.
                    - referenced by non-current versions: these objects are stale (not in the latest version), but those old versions may still be in use (e.g. long-running pinning). Thus those objects cannot be deleted at the moment.
                    - referenced by current version: these objects are in the latest version.
                    """,
                    [
                        panels.target(
                            f"{metric('storage_stale_object_size')}",
                            "not referenced by versions",
                        ),
                        panels.target(
                            f"{metric('storage_old_version_object_size')}",
                            "referenced by non-current versions",
                        ),
                        panels.target(
                            f"{metric('storage_current_version_object_size')}",
                            "referenced by current version",
                        ),
                    ],
                ),
                panels.timeseries_kilobytes(
                    "Materialized View Size",
                    "The storage size of each materialized view",
                    [
                        panels.target(
                            f"{metric('storage_materialized_view_stats', mv_total_size_filter)}/1024",
                            "{{metric}}, mv id - {{table_id}} ",
                        ),
                    ],
                ),
                panels.timeseries_count(
                    "Object Total Number",
                    """
                    Objects are classified into 3 groups:
                    - not referenced by versions: these object are being deleted from object store.
                    - referenced by non-current versions: these objects are stale (not in the latest version), but those old versions may still be in use (e.g. long-running pinning). Thus those objects cannot be deleted at the moment.
                    - referenced by current version: these objects are in the latest version.
                    """,
                    [
                        panels.target(
                            f"{metric('storage_stale_object_count')}",
                            "not referenced by versions",
                        ),
                        panels.target(
                            f"{metric('storage_old_version_object_count')}",
                            "referenced by non-current versions",
                        ),
                        panels.target(
                            f"{metric('storage_current_version_object_count')}",
                            "referenced by current version",
                        ),
                    ],
                ),
                panels.timeseries_bytes(
                    "Write Bytes",
                    "The number of bytes that have been written by compaction."
                    "Flush refers to the process of compacting Memtables to SSTables at Level 0."
                    "Compaction refers to the process of compacting SSTables at one level to another level.",
                    [
                        panels.target(
                            f"sum({metric('storage_level_compact_write')}) by ({COMPONENT_LABEL}) > 0",
                            "Compaction - {{%s}}" % COMPONENT_LABEL,
                        ),
                        panels.target(
                            f"sum({metric('compactor_write_build_l0_bytes')}) by ({COMPONENT_LABEL}) > 0",
                            "Flush - {{%s}}" % COMPONENT_LABEL,
                        ),
                    ],
                ),
                panels.timeseries_bytes_per_sec(
                    "Storage Remote I/O (Bytes/s)",
                    "The remote storage read/write throughput",
                    [
                        panels.target(
                            f"sum(rate({metric('object_store_read_bytes')}[$__rate_interval])) by ({COMPONENT_LABEL})",
                            "read - {{%s}}" % COMPONENT_LABEL,
                        ),
                        panels.target(
                            f"sum(rate({metric('object_store_write_bytes')}[$__rate_interval])) by ({COMPONENT_LABEL})",
                            "write - {{%s}}" % COMPONENT_LABEL,
                        ),
                    ],
                ),
                panels.timeseries_bytes(
                    "Checkpoint Size",
                    "Size statistics for checkpoint",
                    [
                        *quantile(
                            lambda quantile, legend: panels.target(
                                f"histogram_quantile({quantile}, sum(rate({metric('state_store_sync_size_bucket')}[$__rate_interval])) by (le, {COMPONENT_LABEL}))",
                                f"p{legend}" + " - {{%s}}" % COMPONENT_LABEL,
                            ),
                            [50, 99],
                        ),
                        panels.target(
                            f"sum by(le, {COMPONENT_LABEL}) (rate({metric('state_store_sync_size_sum')}[$__rate_interval])) / sum by(le, {COMPONENT_LABEL}) (rate({metric('state_store_sync_size_count')}[$__rate_interval])) > 0",
                            "avg - {{%s}}" % COMPONENT_LABEL,
                        ),
                    ],
                ),
            ],
        )
    ]

```

## High-Level Overview

This file (`storage.py`) is part of the RisingWave repository.

### Python Source File

This is a Python source file. Python is a high-level, interpreted programming language.

## Detailed Analysis

### File Statistics
- Total lines: 119
- Total characters: 5972
- Identifiers found: 31

### Extracted Identifiers

The following 31 identifiers were extracted from this file:

- `histogram_quantile`
- `materialized_view_total_size`
- `metric`
- `mv_total_size_filter`
- `object_store_read_bytes`
- `object_store_write_bytes`
- `outer_panels`
- `quantile`
- `rate`
- `row_collapsed`
- `stale`
- `state_store_sync_size_bucket`
- `state_store_sync_size_count`
- `state_store_sync_size_sum`
- `storage_current_version_object_count`
- `storage_current_version_object_size`
- `storage_level_compact_write`
- `storage_materialized_view_stats`
- `storage_old_version_object_count`
- `storage_old_version_object_size`
- `storage_stale_object_count`
- `storage_stale_object_size`
- `sub_panel`
- `sum`
- `table_id`
- `target`
- `timeseries_bytes`
- `timeseries_bytes_per_sec`
- `timeseries_count`
- `timeseries_kilobytes`
- `use`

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

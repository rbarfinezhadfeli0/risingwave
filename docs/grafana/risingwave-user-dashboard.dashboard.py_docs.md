# Documentation: risingwave-user-dashboard.dashboard.py

## File Metadata
- **Path:** `grafana/risingwave-user-dashboard.dashboard.py`
- **Type:** .py
- **Size:** 5514 characters, 187 lines
- **Language:** PY

## Original Source

```py
import logging
import os
import sys

from grafanalib.core import (
    Dashboard,
    GridPos,
    RowPanel,
    Target,
    Templating,
    Time,
    TimeSeries,
)

p = os.path.dirname(__file__)
sys.path.append(p)

from jsonmerge import merge

from dashboard.common import *
from dashboard.user import generate_panels

source_uid = os.environ.get(SOURCE_UID, "risedev-prometheus")
dashboard_uid = os.environ.get(DASHBOARD_UID, "Fcy3uV1nz")
dashboard_version = int(os.environ.get(DASHBOARD_VERSION, "0"))
datasource = {"type": "prometheus", "uid": f"{source_uid}"}
datasource_const = "datasource"
if dynamic_source_enabled:
    datasource = {"type": "prometheus", "uid": "${datasource}"}

panels = Panels(datasource)
logging.basicConfig(level=logging.WARN)


templating_list = []
if dynamic_source_enabled:
    templating_list.append(
        {
            "hide": 0,
            "includeAll": False,
            "multi": False,
            "name": f"{datasource_const}",
            "options": [],
            "query": "prometheus",
            "queryValue": "",
            "refresh": 2,
            "skipUrlSync": False,
            "type": "datasource",
        }
    )

if namespace_filter_enabled:
    namespace_json = {
        "definition": 'label_values(up{risingwave_name=~".+"}, namespace)',
        "description": "Kubernetes namespace.",
        "hide": 0,
        "includeAll": False,
        "label": "Namespace",
        "multi": False,
        "name": "namespace",
        "options": [],
        "query": {
            "query": 'label_values(up{risingwave_name=~".+"}, namespace)',
            "refId": "StandardVariableQuery",
        },
        "refresh": 2,
        "regex": "",
        "skipUrlSync": False,
        "sort": 0,
        "type": "query",
    }

    cluster_json = {
        "current": {"selected": False, "text": "All", "value": "__all"},
        "definition": 'label_values(up{risingwave_name=~".+", namespace="$namespace"}, cluster)',
        "description": "Kubernetes cluster.",
        "hide": 2,
        "includeAll": False,
        "label": "Cluster",
        "multi": False,
        "name": "cluster",
        "options": [],
        "query": {
            "query": 'label_values(up{risingwave_name=~".+", namespace="$namespace"}, cluster)',
            "refId": "StandardVariableQuery",
        },
        "refresh": 2,
        "regex": "",
        "skipUrlSync": False,
        "sort": 0,
        "type": "query",
    }

    name_json = {
        "current": {"selected": False, "text": "risingwave", "value": "risingwave"},
        "definition": 'label_values(up{namespace="$namespace", risingwave_name=~".+"}, risingwave_name)',
        "hide": 0,
        "includeAll": False,
        "label": "RisingWave",
        "multi": False,
        "name": "instance",
        "options": [],
        "query": {
            "query": 'label_values(up{namespace="$namespace", risingwave_name=~".+"}, risingwave_name)',
            "refId": "StandardVariableQuery",
        },
        "refresh": 2,
        "regex": "",
        "skipUrlSync": False,
        "sort": 6,
        "type": "query",
    }
    if dynamic_source_enabled:
        cluster_json = merge(cluster_json, {"datasource": datasource})
        namespace_json = merge(namespace_json, {"datasource": datasource})
        name_json = merge(name_json, {"datasource": datasource})

    templating_list.append(namespace_json)
    templating_list.append(cluster_json)
    templating_list.append(name_json)


node_json = {
    "current": {"selected": False, "text": "All", "value": "__all"},
    "definition": f"label_values({metric('process_cpu_seconds_total', node_filter_enabled=False)}, {NODE_LABEL})",
    "description": "Reporting instance of the metric",
    "hide": 0,
    "includeAll": True,
    "label": f"{NODE_VARIABLE_LABEL}",
    "multi": True,
    "name": f"{NODE_VARIABLE}",
    "options": [],
    "query": {
        "query": f"label_values({metric('process_cpu_seconds_total', node_filter_enabled=False)}, {NODE_LABEL})",
        "refId": "StandardVariableQuery",
    },
    "refresh": 2,
    "regex": "",
    "skipUrlSync": False,
    "sort": 6,
    "type": "query",
}

job_json = {
    "current": {"selected": False, "text": "All", "value": "__all"},
    "definition": f"label_values({metric('process_cpu_seconds_total', node_filter_enabled=False)}, {COMPONENT_LABEL})",
    "description": "Reporting job of the metric",
    "hide": 0,
    "includeAll": True,
    "label": f"{COMPONENT_VARIABLE_LABEL}",
    "multi": True,
    "name": f"{COMPONENT_VARIABLE}",
    "options": [],
    "query": {
        "query": f"label_values({metric('process_cpu_seconds_total', node_filter_enabled=False)}, {COMPONENT_LABEL})",
        "refId": "StandardVariableQuery",
    },
    "refresh": 2,
    "regex": "",
    "skipUrlSync": False,
    "sort": 6,
    "type": "query",
}

if dynamic_source_enabled:
    node_json = merge(node_json, {"datasource": datasource})
    job_json = merge(job_json, {"datasource": datasource})

templating_list.append(node_json)
templating_list.append(job_json)
templating = Templating(templating_list)

dashboard = Dashboard(
    title="risingwave_dashboard",
    description="RisingWave Dashboard",
    tags=["risingwave"],
    timezone="browser",
    editable=True,
    uid=dashboard_uid,
    time=Time(start="now-30m", end="now"),
    sharedCrosshair=True,
    templating=templating,
    version=dashboard_version,
    refresh="",
    panels=generate_panels(panels),
).auto_panel_ids()

```

## High-Level Overview

This file (`risingwave-user-dashboard.dashboard.py`) is part of the RisingWave repository.

### Python Source File

This is a Python source file. Python is a high-level, interpreted programming language.

## Detailed Analysis

### File Statistics
- Total lines: 187
- Total characters: 5514
- Identifiers found: 36

### Extracted Identifiers

The following 36 identifiers were extracted from this file:

- `Dashboard`
- `GridPos`
- `Panels`
- `RisingWave`
- `RowPanel`
- `StandardVariableQuery`
- `Templating`
- `Time`
- `TimeSeries`
- `append`
- `auto_panel_ids`
- `basicConfig`
- `cluster_json`
- `dashboard_uid`
- `dashboard_version`
- `datasource_const`
- `dirname`
- `dynamic_source_enabled`
- `generate_panels`
- `get`
- `import`
- `int`
- `job_json`
- `label_values`
- `merge`
- `metric`
- `name_json`
- `namespace_filter_enabled`
- `namespace_json`
- `node_filter_enabled`
- `node_json`
- `process_cpu_seconds_total`
- `risingwave_dashboard`
- `risingwave_name`
- `source_uid`
- `templating_list`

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

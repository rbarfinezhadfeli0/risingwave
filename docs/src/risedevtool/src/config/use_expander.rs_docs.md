# Documentation: use_expander.rs

## File Metadata
- **Path:** `src/risedevtool/src/config/use_expander.rs`
- **Type:** .rs
- **Size:** 4530 characters, 150 lines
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

use std::collections::HashMap;

use anyhow::{Result, anyhow};
use itertools::Itertools;
use yaml_rust::{Yaml, yaml};

/// Expands `use: xxx` from the template.
pub struct UseExpander {
    template: HashMap<String, yaml::Hash>,
}

impl UseExpander {
    pub fn new(template: &Yaml) -> Result<Self> {
        let ytm = template
            .as_hash()
            .ok_or_else(|| anyhow!("template is not a hashmap"))?;
        let mut template = HashMap::new();
        for (k, v) in ytm {
            let k = k
                .as_str()
                .ok_or_else(|| anyhow!("key {:?} is not a string", k))?;
            let v = v
                .as_hash()
                .ok_or_else(|| anyhow!("expect value to be a hashmap"))?;
            template.insert(k.to_owned(), v.clone());
        }
        Ok(Self { template })
    }

    /// Overrides values in `default` with values from `provided`.
    fn merge(use_id: &str, default: &yaml::Hash, provided: &yaml::Hash) -> yaml::Hash {
        let mut result = yaml::Hash::new();
        // put `use` as the first element to make the generated yaml more readable.
        result.insert(Yaml::String("use".into()), Yaml::String(use_id.into()));
        result.extend(default.clone());
        for (k, new_v) in provided {
            match result.get_mut(k) {
                Some(v) => {
                    // update the value, but do not change the order.
                    *v = new_v.clone()
                }
                None => {
                    // For keys not defined in the template (optional keys), we just append them
                    // here. It may be rejected later when deserializing to
                    // specific `ServiceConfig` if it's invalid.
                    result.insert(k.clone(), new_v.clone());
                }
            };
        }
        result
    }

    pub fn visit(&mut self, yaml: Yaml) -> Result<Yaml> {
        let yaml = yaml
            .as_vec()
            .ok_or_else(|| anyhow!("expect an array for use"))?;
        let array = yaml.iter().map(|item| {
            let map = item
                .as_hash()
                .ok_or_else(|| anyhow!("expect a hashmap for use"))?;

            let use_id_yaml = map
                .get(&Yaml::String("use".into()))
                .ok_or_else(|| anyhow!("expect `use` in hashmap"))?;
            let use_id = use_id_yaml
                .as_str()
                .ok_or_else(|| anyhow!("expect `use` to be a string"))?;
            let use_data = self
                .template
                .get(use_id)
                .ok_or_else(|| anyhow!("use source {} not found", use_id))?;

            if map.get(&Yaml::String("config-path".into())).is_some() {
                return Err(anyhow!(
                    "`config-path` should not be put inside a `use` step. \
                            Put `config-path` as a property parallel to `steps` instead."
                ));
            }

            Ok::<_, anyhow::Error>(Yaml::Hash(Self::merge(use_id, use_data, map)))
        });
        Ok(Yaml::Array(array.try_collect()?))
    }
}

#[cfg(test)]
mod tests {
    use yaml_rust::YamlLoader;

    use super::*;
    #[test]
    fn test_expand_use() {
        let template = YamlLoader::load_from_str(
            "
test:
  a: 2333
  b: 23333
test2:
  a: 23333
  b: 233333
      ",
        )
        .unwrap()
        .remove(0);

        let use_expand = YamlLoader::load_from_str(
            "
- use: test
  a: 23333
  c: 23333
- use: test2
  d: 23333",
        )
        .unwrap()
        .remove(0);

        let expected_result = YamlLoader::load_from_str(
            "
- use: test
  a: 23333
  b: 23333
  c: 23333
- use: test2
  a: 23333
  b: 233333
  d: 23333",
        )
        .unwrap()
        .remove(0);

        let mut visitor = UseExpander::new(&template).unwrap();

        assert_eq!(visitor.visit(use_expand).unwrap(), expected_result);
    }
}

```

## High-Level Overview

This file (`use_expander.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 150
- Total characters: 4530
- Identifiers found: 43

### Extracted Identifiers

The following 43 identifiers were extracted from this file:

- `Array`
- `Err`
- `Hash`
- `HashMap`
- `RisingWave`
- `ServiceConfig`
- `Some`
- `String`
- `UseExpander`
- `YamlLoader`
- `as_hash`
- `as_str`
- `as_vec`
- `assert_eq`
- `cfg`
- `clone`
- `expected_result`
- `extend`
- `for`
- `get`
- `get_mut`
- `insert`
- `into`
- `is_some`
- `iter`
- `load_from_str`
- `map`
- `merge`
- `new`
- `new_v`
- `ok_or_else`
- `remove`
- `template`
- `test_expand_use`
- `to_owned`
- `try_collect`
- `unwrap`
- `use_data`
- `use_expand`
- `use_id`
- `use_id_yaml`
- `visit`
- `yaml_rust`

## Code Structure

### Functions/Methods (4 found)

- `new()`
- `merge()`
- `visit()`
- `test_expand_use()`

### Types/Classes (1 found)

- `UseExpander`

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

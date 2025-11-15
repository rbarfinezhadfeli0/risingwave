# Documentation: dollar_expander.rs

## File Metadata
- **Path:** `src/risedevtool/src/config/dollar_expander.rs`
- **Type:** .rs
- **Size:** 3892 characters, 129 lines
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
use regex::Regex;
use yaml_rust::Yaml;

/// Expands `x-${port}` to `x-2333`.
pub struct DollarExpander {
    re: Regex,
    extra_info: HashMap<String, String>,
}

fn yaml_to_string(y: &Yaml) -> Result<String> {
    match y {
        Yaml::Integer(x) => Ok(format!("{}", x)),
        Yaml::String(x) => Ok(x.clone()),
        _ => Err(anyhow!("{:?} cannot be converted to string", y)),
    }
}

impl DollarExpander {
    pub fn new(extra_info: HashMap<String, String>) -> Self {
        Self {
            re: Regex::new(r"\$\{(.*?)\}").unwrap(),
            extra_info,
        }
    }

    pub fn visit(&mut self, y: Yaml) -> Result<Yaml> {
        match y {
            Yaml::Hash(y) => {
                let mut ny = y.clone();
                for (_, v) in &mut ny {
                    let result = if let Some(v) = v.as_str() {
                        let mut target = String::new();
                        let mut last_location = 0;
                        for cap in self.re.captures_iter(v) {
                            let cap = cap.get(1).unwrap();
                            let name = cap.as_str();
                            let value = match y.get(&Yaml::String(name.to_owned())) {
                                Some(item) => yaml_to_string(item)?,
                                _ => {
                                    if let Some(item) = self.extra_info.get(name) {
                                        item.clone()
                                    } else {
                                        return Err(anyhow!("{} not found in {:?}", name, y));
                                    }
                                }
                            };
                            target += &v[last_location..(cap.start() - 2)]; // ignore `${`
                            target += &value;
                            last_location = cap.end() + 1; // ignore `}`
                        }
                        target += &v[last_location..v.len()];
                        Yaml::String(target)
                    } else {
                        self.visit(v.clone())?
                    };
                    *v = result;
                }
                Ok(Yaml::Hash(ny))
            }
            Yaml::Array(mut yv) => {
                for y in &mut yv {
                    *y = self.visit(y.clone())?;
                }
                Ok(Yaml::Array(yv))
            }
            other => Ok(other),
        }
    }
}

#[cfg(test)]
mod tests {
    use yaml_rust::YamlLoader;

    use super::*;

    #[test]
    fn test_expand_dollar() {
        let yaml = YamlLoader::load_from_str(
            "
a:
  b:
    c:
      d: \"${x}${y},${test:key}\"
      x: 2333
      y: 2334
    ",
        )
        .unwrap()
        .remove(0);
        let yaml_result = YamlLoader::load_from_str(
            "
  a:
    b:
      c:
        d: \"23332334,value\"
        x: 2333
        y: 2334
      ",
        )
        .unwrap()
        .remove(0);
        let mut visitor = DollarExpander::new(
            vec![("test:key".to_owned(), "value".to_owned())]
                .into_iter()
                .collect(),
        );

        assert_eq!(visitor.visit(yaml).unwrap(), yaml_result);
    }
}

```

## High-Level Overview

This file (`dollar_expander.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 129
- Total characters: 3892
- Identifiers found: 34

### Extracted Identifiers

The following 34 identifiers were extracted from this file:

- `Array`
- `DollarExpander`
- `Err`
- `Hash`
- `HashMap`
- `Integer`
- `RisingWave`
- `Some`
- `String`
- `YamlLoader`
- `as_str`
- `assert_eq`
- `captures_iter`
- `cfg`
- `clone`
- `collect`
- `end`
- `extra_info`
- `for`
- `get`
- `into_iter`
- `last_location`
- `len`
- `load_from_str`
- `new`
- `remove`
- `start`
- `test_expand_dollar`
- `to_owned`
- `unwrap`
- `visit`
- `yaml_result`
- `yaml_rust`
- `yaml_to_string`

## Code Structure

### Functions/Methods (4 found)

- `yaml_to_string()`
- `new()`
- `visit()`
- `test_expand_dollar()`

### Types/Classes (1 found)

- `DollarExpander`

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

# Documentation: test_runner.rs

## File Metadata
- **Path:** `src/test_runner/src/test_runner.rs`
- **Type:** .rs
- **Size:** 4089 characters, 143 lines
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

// Copyright 2016 TiKV Project Authors. Licensed under Apache-2.0.
use std::cell::RefCell;
use std::env;

use crate::test::*;
/// general tests function
pub fn run_general_test(cases: &[&TestDescAndFn]) {
    run_test_inner(cases, TestGeneralStates)
}
#[derive(Clone)]
struct TestGeneralStates;

pub trait TestHook {
    fn setup(&mut self);
    fn teardown(&mut self);
}

impl TestHook for TestGeneralStates {
    fn setup(&mut self) {}

    fn teardown(&mut self) {}
}

struct TestWatcher<T: TestHook> {
    name: String,
    hook: T,
}

impl<H: TestHook + 'static> TestWatcher<H> {
    fn new(name: String, mut hook: H) -> TestWatcher<H> {
        println!("test is runner,{}", name);
        hook.setup();
        TestWatcher { name, hook }
    }
}

impl<H: TestHook> Drop for TestWatcher<H> {
    fn drop(&mut self) {
        self.hook.teardown();
        println!("test is drop,{}", self.name);
    }
}

pub fn run_test_inner(cases: &[&TestDescAndFn], hook: impl TestHook + 'static + Clone + Send) {
    let cases = cases
        .iter()
        .map(|case| {
            let name = case.desc.name.as_slice().to_owned();
            let h = hook.clone();
            let f = match case.testfn {
                TestFn::StaticTestFn(f) => TestFn::DynTestFn(Box::new(move || {
                    let _watcher = TestWatcher::new(name, h);
                    f()
                })),
                TestFn::StaticBenchFn(f) => TestFn::DynTestFn(Box::new(move || {
                    let _watcher = TestWatcher::new(name, h);
                    bench::run_once(f)
                })),
                ref f => panic!("unexpected testfn {:?}", f),
            };
            TestDescAndFn {
                desc: case.desc.clone(),
                testfn: f,
            }
        })
        .collect();
    let args = env::args().collect::<Vec<_>>();
    test_main(&args, cases, None)
}

thread_local!(static FS: RefCell<Option<fail::FailScenario<'static>>> = const { RefCell::new(None) });
#[derive(Clone)]
struct FailPointHook;

impl TestHook for FailPointHook {
    fn setup(&mut self) {
        FS.with(|s| {
            s.borrow_mut().take();
            *s.borrow_mut() = Some(fail::FailScenario::setup())
        })
    }

    fn teardown(&mut self) {
        FS.with(|s| {
            s.borrow_mut().take();
        })
    }
}

#[derive(Clone)]
struct SyncPointHook;

impl TestHook for SyncPointHook {
    fn setup(&mut self) {
        sync_point::reset();
    }

    fn teardown(&mut self) {
        sync_point::reset();
    }
}

// End Copyright 2016 TiKV Project Authors. Licensed under Apache-2.0.
pub fn run_failpont_tests(cases: &[&TestDescAndFn]) {
    let mut cases1 = vec![];
    let mut cases2 = vec![];
    let mut cases3 = vec![];
    cases.iter().for_each(|case| {
        if case.desc.name.as_slice().contains("test_syncpoints") {
            // sync_point tests should specify #[serial], because sync_point lib doesn't implement
            // an implicit global lock to order tests like fail-rs.
            cases1.push(*case);
        } else if case.desc.name.as_slice().contains("test_failpoints") {
            cases2.push(*case);
        } else {
            cases3.push(*case);
        }
    });
    if !cases1.is_empty() {
        run_test_inner(cases1.as_slice(), SyncPointHook);
    }
    if !cases2.is_empty() {
        run_test_inner(cases2.as_slice(), FailPointHook);
    }
    if !cases3.is_empty() {
        run_general_test(cases3.as_slice());
    }
}

```

## High-Level Overview

This file (`test_runner.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 143
- Total characters: 4089
- Identifiers found: 44

### Extracted Identifiers

The following 44 identifiers were extracted from this file:

- `DynTestFn`
- `FailPointHook`
- `FailScenario`
- `RefCell`
- `RisingWave`
- `Some`
- `StaticBenchFn`
- `StaticTestFn`
- `SyncPointHook`
- `TestDescAndFn`
- `TestFn`
- `TestGeneralStates`
- `TestHook`
- `TestWatcher`
- `args`
- `as_slice`
- `borrow_mut`
- `clone`
- `collect`
- `contains`
- `derive`
- `drop`
- `for_each`
- `is_empty`
- `iter`
- `map`
- `new`
- `pub`
- `push`
- `reset`
- `run_failpont_tests`
- `run_general_test`
- `run_once`
- `run_test_inner`
- `setup`
- `sync_point`
- `take`
- `teardown`
- `test_failpoints`
- `test_main`
- `test_syncpoints`
- `thread_local`
- `to_owned`
- `with`

## Code Structure

### Functions/Methods (13 found)

- `run_general_test()`
- `setup()`
- `teardown()`
- `setup()`
- `teardown()`
- `new()`
- `drop()`
- `run_test_inner()`
- `setup()`
- `teardown()`
- `setup()`
- `teardown()`
- `run_failpont_tests()`

### Types/Classes (5 found)

- `TestGeneralStates`
- `TestHook`
- `TestWatcher`
- `FailPointHook`
- `SyncPointHook`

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

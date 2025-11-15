# Documentation: recursive.rs

## File Metadata
- **Path:** `src/common/src/util/recursive.rs`
- **Type:** .rs
- **Size:** 5710 characters, 191 lines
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

//! Track the recursion and grow the stack when necessary to enable fearless recursion.

use std::cell::RefCell;

// See documentation of `stacker` for the meaning of these constants.
// TODO: determine good values or make them configurable
const RED_ZONE: usize = 128 * 1024; // 128KiB
const STACK_SIZE: usize = 16 * RED_ZONE; // 2MiB

/// Recursion depth.
struct Depth {
    /// The current depth.
    current: usize,
    /// The max depth reached so far, not considering the current depth.
    last_max: usize,
}

impl Depth {
    const fn new() -> Self {
        Self {
            current: 0,
            last_max: 0,
        }
    }

    fn reset(&mut self) {
        *self = Self::new();
    }
}

/// The tracker for a recursive function.
pub struct Tracker {
    depth: RefCell<Depth>,
}

impl Tracker {
    /// Create a new tracker.
    pub const fn new() -> Self {
        Self {
            depth: RefCell::new(Depth::new()),
        }
    }

    /// Retrieve the current depth of the recursion. Starts from 1 once the
    /// recursive function is called.
    pub fn depth(&self) -> usize {
        self.depth.borrow().current
    }

    /// Check if the current depth reaches the given depth **for the first time**.
    ///
    /// This is useful for logging without any duplication.
    pub fn depth_reaches(&self, depth: usize) -> bool {
        let d = self.depth.borrow();
        d.current == depth && d.current > d.last_max
    }

    /// Run a recursive function. Grow the stack if necessary.
    fn recurse<T>(&self, f: impl FnOnce() -> T) -> T {
        struct DepthGuard<'a> {
            depth: &'a RefCell<Depth>,
        }

        impl<'a> DepthGuard<'a> {
            fn new(depth: &'a RefCell<Depth>) -> Self {
                depth.borrow_mut().current += 1;
                Self { depth }
            }
        }

        impl Drop for DepthGuard<'_> {
            fn drop(&mut self) {
                let mut d = self.depth.borrow_mut();
                d.last_max = d.last_max.max(d.current); // update the last max depth
                d.current -= 1; // restore the current depth
                if d.current == 0 {
                    d.reset(); // reset state if the recursion is finished
                }
            }
        }

        let _guard = DepthGuard::new(&self.depth);

        if cfg!(madsim) {
            f() // madsim does not support stack growth
        } else {
            stacker::maybe_grow(RED_ZONE, STACK_SIZE, f)
        }
    }
}

/// The extension trait for a thread-local tracker to run a recursive function.
#[easy_ext::ext(Recurse)]
impl std::thread::LocalKey<Tracker> {
    /// Run the given recursive function. Grow the stack if necessary.
    ///
    /// # Fearless Recursion
    ///
    /// This enables fearless recursion in most cases as long as a single frame
    /// does not exceed the [`RED_ZONE`] size. That is, the caller can recurse
    /// as much as it wants without worrying about stack overflow.
    ///
    /// # Tracker
    ///
    /// The caller can retrieve the [`Tracker`] of the current recursion from
    /// the closure argument. This can be useful for checking the depth of the
    /// recursion, logging or throwing an error gracefully if it's too deep.
    ///
    /// Note that different trackers defined in different functions are
    /// independent of each other. If there's a cross-function recursion, the
    /// tracker retrieved from the closure argument only represents the current
    /// function's state.
    ///
    /// # Example
    ///
    /// Define the tracker with [`tracker!`] and call this method on it to run
    /// a recursive function.
    ///
    /// ```ignore
    /// #[inline(never)]
    /// fn sum(x: u64) -> u64 {
    ///     tracker!().recurse(|t| {
    ///         if t.depth() % 100000 == 0 {
    ///            eprintln!("too deep!");
    ///         }
    ///         if x == 0 {
    ///             return 0;
    ///         }
    ///         x + sum(x - 1)
    ///     })
    /// }
    /// ```
    pub fn recurse<T>(&'static self, f: impl FnOnce(&Tracker) -> T) -> T {
        self.with(|t| t.recurse(|| f(t)))
    }
}

/// Define the tracker for recursion and return it.
///
/// Call [`Recurse::recurse`] on it to run a recursive function. See
/// documentation there for usage.
#[macro_export]
macro_rules! __recursive_tracker {
    () => {{
        use $crate::util::recursive::Tracker;
        std::thread_local! {
            static __TRACKER: Tracker = const { Tracker::new() };
        }
        __TRACKER
    }};
}
pub use __recursive_tracker as tracker;

#[cfg(all(test, not(madsim)))]
mod tests {
    use super::*;

    #[test]
    fn test_fearless_recursion() {
        const X: u64 = 1919810;
        const EXPECTED: u64 = 1842836177955;

        #[inline(never)]
        fn sum(x: u64) -> u64 {
            tracker!().recurse(|t| {
                if x == 0 {
                    assert_eq!(t.depth(), X as usize + 1);
                    return 0;
                }
                x + sum(x - 1)
            })
        }

        assert_eq!(sum(X), EXPECTED);
    }
}

```

## High-Level Overview

This file (`recursive.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 191
- Total characters: 5710
- Identifiers found: 33

### Extracted Identifiers

The following 33 identifiers were extracted from this file:

- `Depth`
- `DepthGuard`
- `FnOnce`
- `LocalKey`
- `RefCell`
- `RisingWave`
- `Tracker`
- `all`
- `assert_eq`
- `borrow`
- `borrow_mut`
- `cfg`
- `depth`
- `depth_reaches`
- `drop`
- `easy_ext`
- `ext`
- `for`
- `inline`
- `last_max`
- `macro_export`
- `macro_rules`
- `max`
- `maybe_grow`
- `new`
- `not`
- `recurse`
- `recursion`
- `reset`
- `sum`
- `test_fearless_recursion`
- `thread_local`
- `with`

## Code Structure

### Functions/Methods (12 found)

- `new()`
- `reset()`
- `new()`
- `depth()`
- `depth_reaches()`
- `recurse()`
- `new()`
- `drop()`
- `sum()`
- `recurse()`
- `test_fearless_recursion()`
- `sum()`

### Types/Classes (4 found)

- `Depth`
- `Tracker`
- `DepthGuard`
- `for`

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

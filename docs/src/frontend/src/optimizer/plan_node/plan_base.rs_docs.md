# Documentation: plan_base.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/plan_base.rs`
- **Type:** .rs
- **Size:** 13634 characters, 455 lines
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

use educe::Educe;

use super::generic::GenericPlanNode;
use super::*;
use crate::optimizer::property::{Distribution, WatermarkColumns};

/// No extra fields for logical plan nodes.
#[derive(Clone, Debug, PartialEq, Eq, Hash)]
pub struct NoExtra;

// Make them public types in a private module to allow using them as public trait bounds,
// while still keeping them private to the super module.
mod physical_common {
    use super::*;

    /// Common extra fields for physical plan nodes.
    #[derive(Clone, Debug, PartialEq, Eq, Hash)]
    pub struct PhysicalCommonExtra {
        /// The distribution property of the `PlanNode`'s output, store an `Distribution::any()` here
        /// will not affect correctness, but insert unnecessary exchange in plan
        pub dist: Distribution,
    }

    /// A helper trait to reuse code for accessing the common physical fields of batch and stream
    /// plan bases.
    pub trait GetPhysicalCommon {
        fn physical(&self) -> &PhysicalCommonExtra;
        fn physical_mut(&mut self) -> &mut PhysicalCommonExtra;
    }
}

use physical_common::*;

/// Extra fields for stream plan nodes.
#[derive(Clone, Debug, PartialEq, Eq, Hash)]
pub struct StreamExtra {
    /// Common fields for physical plan nodes.
    physical: PhysicalCommonExtra,

    /// The append-only property of the `PlanNode`'s output is a stream-only property. Append-only
    /// means the stream contains only insert operation.
    append_only: bool,
    /// Whether the output is emitted on window close.
    emit_on_window_close: bool,
    /// The watermark column indices of the `PlanNode`'s output. There could be watermark output from
    /// this stream operator.
    watermark_columns: WatermarkColumns,
    /// The monotonicity of columns in the output.
    columns_monotonicity: MonotonicityMap,
}

impl GetPhysicalCommon for StreamExtra {
    fn physical(&self) -> &PhysicalCommonExtra {
        &self.physical
    }

    fn physical_mut(&mut self) -> &mut PhysicalCommonExtra {
        &mut self.physical
    }
}

/// Extra fields for batch plan nodes.
#[derive(Clone, Debug, PartialEq, Eq, Hash)]
pub struct BatchExtra {
    /// Common fields for physical plan nodes.
    physical: PhysicalCommonExtra,

    /// The order property of the `PlanNode`'s output, store an `&Order::any()` here will not affect
    /// correctness, but insert unnecessary sort in plan
    order: Order,
}

impl GetPhysicalCommon for BatchExtra {
    fn physical(&self) -> &PhysicalCommonExtra {
        &self.physical
    }

    fn physical_mut(&mut self) -> &mut PhysicalCommonExtra {
        &mut self.physical
    }
}

/// The common fields of all plan nodes with different conventions.
///
/// Please make a field named `base` in every planNode and correctly value
/// it when construct the planNode.
///
/// All fields are intentionally made private and immutable, as they should
/// normally be the same as the given [`GenericPlanNode`] when constructing.
///
/// - To access them, use traits including [`GenericPlanRef`],
///   [`PhysicalPlanRef`], [`StreamPlanRef`] and [`BatchPlanRef`] with
///   compile-time checks.
/// - To mutate them, use methods like `new_*` or `clone_with_*`.
#[derive(Educe)]
#[educe(PartialEq, Eq, Hash, Clone, Debug)]
pub struct PlanBase<C: ConventionMarker> {
    // -- common fields --
    #[educe(PartialEq(ignore), Hash(ignore))]
    id: PlanNodeId,
    #[educe(PartialEq(ignore), Hash(ignore))]
    ctx: OptimizerContextRef,

    schema: Schema,
    /// the pk indices of the `PlanNode`'s output, a empty stream key vec means there is no stream key
    // TODO: this is actually a logical and stream only property.
    // - For logical nodes, this is `None` in most time expect for the phase after `logical_rewrite_for_stream`.
    // - For stream nodes, this is always `Some`.
    stream_key: Option<Vec<usize>>,
    functional_dependency: FunctionalDependencySet,

    /// Extra fields for different conventions.
    extra: C::Extra,
}

impl<C: ConventionMarker> generic::GenericPlanRef for PlanBase<C> {
    fn id(&self) -> PlanNodeId {
        self.id
    }

    fn schema(&self) -> &Schema {
        &self.schema
    }

    fn stream_key(&self) -> Option<&[usize]> {
        self.stream_key.as_deref()
    }

    fn ctx(&self) -> OptimizerContextRef {
        self.ctx.clone()
    }

    fn functional_dependency(&self) -> &FunctionalDependencySet {
        &self.functional_dependency
    }
}

impl<C: ConventionMarker> generic::PhysicalPlanRef for PlanBase<C>
where
    C::Extra: GetPhysicalCommon,
{
    fn distribution(&self) -> &Distribution {
        &self.extra.physical().dist
    }
}

impl stream::StreamPlanRef for PlanBase<Stream> {
    fn append_only(&self) -> bool {
        self.extra.append_only
    }

    fn emit_on_window_close(&self) -> bool {
        self.extra.emit_on_window_close
    }

    fn watermark_columns(&self) -> &WatermarkColumns {
        &self.extra.watermark_columns
    }

    fn columns_monotonicity(&self) -> &MonotonicityMap {
        &self.extra.columns_monotonicity
    }
}

impl batch::BatchPlanRef for PlanBase<Batch> {
    fn order(&self) -> &Order {
        &self.extra.order
    }
}

impl<C: ConventionMarker> PlanBase<C> {
    pub fn clone_with_new_plan_id(&self) -> Self {
        let mut new = self.clone();
        new.id = self.ctx().next_plan_node_id();
        new
    }
}

impl PlanBase<Logical> {
    pub fn new_logical(
        ctx: OptimizerContextRef,
        schema: Schema,
        stream_key: Option<Vec<usize>>,
        functional_dependency: FunctionalDependencySet,
    ) -> Self {
        let id = ctx.next_plan_node_id();
        Self {
            id,
            ctx,
            schema,
            stream_key,
            functional_dependency,
            extra: NoExtra,
        }
    }

    pub fn new_logical_with_core(core: &impl GenericPlanNode) -> Self {
        Self::new_logical(
            core.ctx(),
            core.schema(),
            core.stream_key(),
            core.functional_dependency(),
        )
    }
}

impl PlanBase<Stream> {
    pub fn new_stream(
        ctx: OptimizerContextRef,
        schema: Schema,
        stream_key: Option<Vec<usize>>,
        functional_dependency: FunctionalDependencySet,
        dist: Distribution,
        append_only: bool,
        emit_on_window_close: bool,
        watermark_columns: WatermarkColumns,
        columns_monotonicity: MonotonicityMap,
    ) -> Self {
        let id = ctx.next_plan_node_id();
        Self {
            id,
            ctx,
            schema,
            stream_key,
            functional_dependency,
            extra: StreamExtra {
                physical: PhysicalCommonExtra { dist },
                append_only,
                emit_on_window_close,
                watermark_columns,
                columns_monotonicity,
            },
        }
    }

    pub fn new_stream_with_core(
        core: &impl GenericPlanNode,
        dist: Distribution,
        append_only: bool,
        emit_on_window_close: bool,
        watermark_columns: WatermarkColumns,
        columns_monotonicity: MonotonicityMap,
    ) -> Self {
        Self::new_stream(
            core.ctx(),
            core.schema(),
            core.stream_key(),
            core.functional_dependency(),
            dist,
            append_only,
            emit_on_window_close,
            watermark_columns,
            columns_monotonicity,
        )
    }
}

impl PlanBase<Batch> {
    pub fn new_batch(
        ctx: OptimizerContextRef,
        schema: Schema,
        dist: Distribution,
        order: Order,
    ) -> Self {
        let id = ctx.next_plan_node_id();
        let functional_dependency = FunctionalDependencySet::new(schema.len());
        Self {
            id,
            ctx,
            schema,
            stream_key: None,
            functional_dependency,
            extra: BatchExtra {
                physical: PhysicalCommonExtra { dist },
                order,
            },
        }
    }

    pub fn new_batch_with_core(
        core: &impl GenericPlanNode,
        dist: Distribution,
        order: Order,
    ) -> Self {
        Self::new_batch(core.ctx(), core.schema(), dist, order)
    }
}

impl<C: ConventionMarker> PlanBase<C>
where
    C::Extra: GetPhysicalCommon,
{
    /// Clone the plan node with a new distribution.
    ///
    /// Panics if the plan node is not physical.
    pub fn clone_with_new_distribution(&self, dist: Distribution) -> Self {
        let mut new = self.clone();
        new.extra.physical_mut().dist = dist;
        new
    }
}

// Mutators for testing only.
#[cfg(test)]
impl<C: ConventionMarker> PlanBase<C> {
    pub fn functional_dependency_mut(&mut self) -> &mut FunctionalDependencySet {
        &mut self.functional_dependency
    }
}

/// Reference to [`PlanBase`] with erased conventions.
///
/// Used for accessing fields on a type-erased plan node. All traits of [`GenericPlanRef`],
/// [`PhysicalPlanRef`], [`StreamPlanRef`] and [`BatchPlanRef`] are implemented for this type,
/// so runtime checks are required when calling methods on it.
#[derive(PartialEq, Eq, Hash, Clone, Copy, Debug, enum_as_inner::EnumAsInner)]
pub enum PlanBaseRef<'a> {
    Logical(&'a PlanBase<Logical>),
    Stream(&'a PlanBase<Stream>),
    Batch(&'a PlanBase<Batch>),
}

impl PlanBaseRef<'_> {
    /// Get the convention of this plan base.
    pub fn convention(self) -> Convention {
        match self {
            PlanBaseRef::Logical(_) => Convention::Logical,
            PlanBaseRef::Stream(_) => Convention::Stream,
            PlanBaseRef::Batch(_) => Convention::Batch,
        }
    }
}

/// Dispatch a method call to the corresponding plan base type.
macro_rules! dispatch_plan_base {
    ($self:ident, [$($convention:ident),+ $(,)?], $method:expr) => {
        match $self {
            $(
                PlanBaseRef::$convention(plan) => $method(plan),
            )+

            #[allow(unreachable_patterns)]
            _ => unreachable!("calling `{}` on a plan node of `{:?}`", stringify!($method), $self.convention()),
        }
    }
}

/// Workaround for getters returning references.
///
/// For example, callers writing `GenericPlanRef::schema(&foo.plan_base())` will lead to a
/// borrow checker error, as it borrows [`PlanBaseRef`] again, which is already a reference.
///
/// As a workaround, we directly let the getters below take the ownership of [`PlanBaseRef`],
/// which is `Copy`. When callers write `foo.plan_base().schema()`, the compiler will prefer
/// these ones over the ones defined in traits like [`GenericPlanRef`].
impl<'a> PlanBaseRef<'a> {
    pub(super) fn schema(self) -> &'a Schema {
        dispatch_plan_base!(self, [Logical, Stream, Batch], GenericPlanRef::schema)
    }

    pub(super) fn stream_key(self) -> Option<&'a [usize]> {
        dispatch_plan_base!(self, [Logical, Stream, Batch], GenericPlanRef::stream_key)
    }

    pub(super) fn functional_dependency(self) -> &'a FunctionalDependencySet {
        dispatch_plan_base!(
            self,
            [Logical, Stream, Batch],
            GenericPlanRef::functional_dependency
        )
    }

    pub(super) fn distribution(self) -> &'a Distribution {
        dispatch_plan_base!(self, [Stream, Batch], PhysicalPlanRef::distribution)
    }

    pub(super) fn watermark_columns(self) -> &'a WatermarkColumns {
        dispatch_plan_base!(self, [Stream], StreamPlanRef::watermark_columns)
    }

    pub(super) fn columns_monotonicity(self) -> &'a MonotonicityMap {
        dispatch_plan_base!(self, [Stream], StreamPlanRef::columns_monotonicity)
    }

    pub(super) fn order(self) -> &'a Order {
        dispatch_plan_base!(self, [Batch], BatchPlanRef::order)
    }
}

impl GenericPlanRef for PlanBaseRef<'_> {
    fn id(&self) -> PlanNodeId {
        dispatch_plan_base!(self, [Logical, Stream, Batch], GenericPlanRef::id)
    }

    fn schema(&self) -> &Schema {
        (*self).schema()
    }

    fn stream_key(&self) -> Option<&[usize]> {
        (*self).stream_key()
    }

    fn functional_dependency(&self) -> &FunctionalDependencySet {
        (*self).functional_dependency()
    }

    fn ctx(&self) -> OptimizerContextRef {
        dispatch_plan_base!(self, [Logical, Stream, Batch], GenericPlanRef::ctx)
    }
}

impl PhysicalPlanRef for PlanBaseRef<'_> {
    fn distribution(&self) -> &Distribution {
        (*self).distribution()
    }
}

impl StreamPlanRef for PlanBaseRef<'_> {
    fn append_only(&self) -> bool {
        dispatch_plan_base!(self, [Stream], StreamPlanRef::append_only)
    }

    fn emit_on_window_close(&self) -> bool {
        dispatch_plan_base!(self, [Stream], StreamPlanRef::emit_on_window_close)
    }

    fn watermark_columns(&self) -> &WatermarkColumns {
        (*self).watermark_columns()
    }

    fn columns_monotonicity(&self) -> &MonotonicityMap {
        (*self).columns_monotonicity()
    }
}

impl BatchPlanRef for PlanBaseRef<'_> {
    fn order(&self) -> &Order {
        (*self).order()
    }
}

```

## High-Level Overview

This file (`plan_base.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 455
- Total characters: 13634
- Identifiers found: 68

### Extracted Identifiers

The following 68 identifiers were extracted from this file:

- `Batch`
- `BatchExtra`
- `BatchPlanRef`
- `ConventionMarker`
- `EnumAsInner`
- `FunctionalDependencySet`
- `GenericPlanNode`
- `GenericPlanRef`
- `GetPhysicalCommon`
- `Hash`
- `Logical`
- `MonotonicityMap`
- `NoExtra`
- `OptimizerContextRef`
- `PartialEq`
- `PhysicalCommonExtra`
- `PhysicalPlanRef`
- `PlanBase`
- `PlanBaseRef`
- `PlanNode`
- `PlanNodeId`
- `RisingWave`
- `Stream`
- `StreamExtra`
- `StreamPlanRef`
- `WatermarkColumns`
- `allow`
- `any`
- `append_only`
- `as_deref`
- `bounds`
- `cfg`
- `clone`
- `clone_with_new_distribution`
- `clone_with_new_plan_id`
- `columns_monotonicity`
- `convention`
- `ctx`
- `derive`
- `dispatch_plan_base`
- `distribution`
- `educe`
- `emit_on_window_close`
- `enum_as_inner`
- `functional_dependency`
- `functional_dependency_mut`
- `len`
- `logical_rewrite_for_stream`
- `macro_rules`
- `method`

_(... and 18 more)_

## Code Structure

### Functions/Methods (45 found)

- `physical()`
- `physical_mut()`
- `physical()`
- `physical_mut()`
- `physical()`
- `physical_mut()`
- `id()`
- `schema()`
- `stream_key()`
- `ctx()`
- `functional_dependency()`
- `distribution()`
- `append_only()`
- `emit_on_window_close()`
- `watermark_columns()`
- `columns_monotonicity()`
- `order()`
- `clone_with_new_plan_id()`
- `new_logical()`
- `new_logical_with_core()`
- `new_stream()`
- `new_stream_with_core()`
- `new_batch()`
- `new_batch_with_core()`
- `clone_with_new_distribution()`
- `functional_dependency_mut()`
- `convention()`
- `schema()`
- `stream_key()`
- `functional_dependency()`

_(... and 15 more)_

### Types/Classes (10 found)

- `NoExtra`
- `bounds`
- `PhysicalCommonExtra`
- `to`
- `GetPhysicalCommon`
- `StreamExtra`
- `BatchExtra`
- `the`
- `PlanBase`
- `PlanBaseRef`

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

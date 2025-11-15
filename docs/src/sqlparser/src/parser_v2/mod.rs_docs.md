# Documentation: mod.rs

## File Metadata
- **Path:** `src/sqlparser/src/parser_v2/mod.rs`
- **Type:** .rs
- **Size:** 5788 characters, 199 lines
- **Language:** RS

## Original Source

```rs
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

use winnow::combinator::impls::Context;
use winnow::combinator::{separated, trace};
use winnow::error::{AddContext, ContextError, ErrMode, ParserError, StrContext};
use winnow::stream::{Stream, StreamIsPartial};
use winnow::token::any;
use winnow::{ModalResult, Parser, Stateful};

use crate::ast::{Ident, ObjectName};
use crate::keywords::{self, Keyword};
use crate::tokenizer::{Token, TokenWithLocation};

mod compact;
mod data_type;
mod expr;
mod impl_;
mod number;

pub(crate) use data_type::*;
pub(crate) use expr::*;
pub(crate) use number::*;

/// Bundle trait requirements from winnow, so that we don't need to write them everywhere.
///
/// All combinators should accept a generic `S` that implements `TokenStream`.
pub trait TokenStream:
    Stream<Token = TokenWithLocation> + StreamIsPartial + Default + compact::ParseV1
{
}

impl<S> TokenStream for S where
    S: Stream<Token = TokenWithLocation> + StreamIsPartial + Default + compact::ParseV1
{
}

/// Consume any token.
///
/// If you need to consume a specific token, use [`Token::?`][Token] directly, which already implements [`Parser`].
fn token<S>(input: &mut S) -> ModalResult<TokenWithLocation>
where
    S: TokenStream,
{
    any(input)
}

/// Consume a keyword.
///
/// If you need to consume a specific keyword, use [`Keyword::?`][Keyword] directly, which already implements [`Parser`].
pub fn keyword<S>(input: &mut S) -> ModalResult<Keyword>
where
    S: TokenStream,
{
    trace(
        "keyword",
        token.verify_map(|t| match &t.token {
            Token::Word(w) if w.keyword != Keyword::NoKeyword => Some(w.keyword),
            _ => None,
        }),
    )
    .context(StrContext::Label("keyword"))
    .parse_next(input)
}

impl<I> Parser<I, TokenWithLocation, ErrMode<ContextError>> for Token
where
    I: TokenStream,
{
    fn parse_next(&mut self, input: &mut I) -> ModalResult<TokenWithLocation, ContextError> {
        trace(
            format_args!("token {}", self.clone()),
            token.verify(move |t: &TokenWithLocation| t.token == *self),
        )
        .parse_next(input)
    }
}

impl<I> Parser<I, Keyword, ErrMode<ContextError>> for Keyword
where
    I: TokenStream,
{
    fn parse_next(&mut self, input: &mut I) -> ModalResult<Keyword, ContextError> {
        trace(
            format_args!("keyword {}", self.clone()),
            token.verify_map(move |t| match &t.token {
                Token::Word(w) if *self == w.keyword => Some(w.keyword),
                _ => None,
            }),
        )
        .parse_next(input)
    }
}

/// Consume an identifier that is not a reserved keyword.
fn identifier_non_reserved<S>(input: &mut S) -> ModalResult<Ident>
where
    S: TokenStream,
{
    // FIXME: Reporting error correctly.
    token
        .verify_map(|t| match &t.token {
            Token::Word(w) if !keywords::RESERVED_FOR_COLUMN_OR_TABLE_NAME.contains(&w.keyword) => {
                w.to_ident().ok()
            }
            _ => None,
        })
        .parse_next(input)
}

/// Consume an 'single-quoted string'.
pub fn single_quoted_string<S>(input: &mut S) -> ModalResult<String>
where
    S: TokenStream,
{
    token
        .verify_map(|t| match &t.token {
            Token::SingleQuotedString(s) => Some(s.clone()),
            _ => None,
        })
        .parse_next(input)
}

/// Consume an $$ dollar-quoted string $$.
pub fn dollar_quoted_string<S>(input: &mut S) -> ModalResult<String>
where
    S: TokenStream,
{
    token
        .verify_map(|t| match &t.token {
            Token::DollarQuotedString(s) => Some(s.value.clone()),
            _ => None,
        })
        .parse_next(input)
}

/// Consume an object name.
///
/// FIXME: Object name is extremely complex, we only handle a subset here.
fn object_name<S>(input: &mut S) -> ModalResult<ObjectName>
where
    S: TokenStream,
{
    separated(1.., identifier_non_reserved, Token::Period)
        .map(ObjectName)
        .parse_next(input)
}

/// Accept a subparser contains a given state.
///
/// The state will be constructed using [`Default::default()`].
fn with_state<S, State, O, ParseNext, E>(mut parse_next: ParseNext) -> impl Parser<S, O, E>
where
    S: TokenStream,
    State: Default,
    ParseNext: Parser<Stateful<S, State>, O, E>,
    E: ParserError<S>,
{
    move |input: &mut S| -> winnow::Result<O, E> {
        let state = State::default();
        let input2 = std::mem::take(input);
        let mut stateful = Stateful {
            input: input2,
            state,
        };
        let output = parse_next.parse_next(&mut stateful);
        *input = stateful.input;
        output
    }
}

pub trait ParserExt<I, O, E>: Parser<I, O, E> {
    /// Add a context to the error message.
    ///
    /// This is a shorthand for `context(StrContext::Expected(StrContextValue::Description(expected)))`.
    fn expect(self, expected: &'static str) -> Context<Self, I, O, E, StrContext>
    where
        Self: Sized,
        I: Stream,
        E: AddContext<I, StrContext>,
        E: ParserError<I>,
    {
        self.context(StrContext::Expected(
            winnow::error::StrContextValue::Description(expected),
        ))
    }
}

impl<I, O, E, T> ParserExt<I, O, E> for T where T: Parser<I, O, E> {}

```

## High-Level Overview

This file (`mod.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 199
- Total characters: 5788
- Identifiers found: 46

### Extracted Identifiers

The following 46 identifiers were extracted from this file:

- `AddContext`
- `ContextError`
- `Description`
- `DollarQuotedString`
- `ErrMode`
- `Expected`
- `Label`
- `ModalResult`
- `NoKeyword`
- `ObjectName`
- `ParseNext`
- `ParserError`
- `ParserExt`
- `SingleQuotedString`
- `Some`
- `StrContext`
- `StrContextValue`
- `StreamIsPartial`
- `TokenStream`
- `TokenWithLocation`
- `Word`
- `any`
- `clone`
- `contains`
- `context`
- `data_type`
- `default`
- `dollar_quoted_string`
- `expect`
- `format_args`
- `identifier_non_reserved`
- `keyword`
- `map`
- `object_name`
- `parse_next`
- `pub`
- `requirements`
- `separated`
- `single_quoted_string`
- `take`
- `to_ident`
- `token`
- `trace`
- `verify`
- `verify_map`
- `with_state`

## Code Structure

### Functions/Methods (10 found)

- `token()`
- `keyword()`
- `parse_next()`
- `parse_next()`
- `identifier_non_reserved()`
- `single_quoted_string()`
- `dollar_quoted_string()`
- `object_name()`
- `with_state()`
- `expect()`

### Types/Classes (3 found)

- `requirements`
- `TokenStream`
- `ParserExt`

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

# Documentation: net.rs

## File Metadata
- **Path:** `src/utils/pgwire/src/net.rs`
- **Type:** .rs
- **Size:** 3497 characters, 100 lines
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

use std::io;
use std::net::SocketAddr as IpSocketAddr;
#[cfg(madsim)]
use std::os::unix::net::SocketAddr as UnixSocketAddr;
use std::sync::Arc;

#[cfg(not(madsim))]
use tokio::net::unix::SocketAddr as UnixSocketAddr;
use tokio::net::{TcpListener, TcpStream, UnixListener, UnixStream};

/// A wrapper of either [`TcpListener`] or [`UnixListener`].
pub(crate) enum Listener {
    Tcp(TcpListener),
    Unix(UnixListener),
}

/// A wrapper of either [`TcpStream`] or [`UnixStream`].
#[auto_enums::enum_derive(tokio1::AsyncRead, tokio1::AsyncWrite)]
pub(crate) enum Stream {
    Tcp(TcpStream),
    Unix(UnixStream),
}

/// A wrapper of either [`std::net::SocketAddr`] or [`tokio::net::unix::SocketAddr`].
pub enum Address {
    Tcp(IpSocketAddr),
    Unix(UnixSocketAddr),
}

pub type AddressRef = Arc<Address>;

impl std::fmt::Display for Address {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Address::Tcp(addr) => addr.fmt(f),
            Address::Unix(addr) => {
                if let Some(path) = addr.as_pathname() {
                    path.display().fmt(f)
                } else {
                    std::fmt::Debug::fmt(addr, f)
                }
            }
        }
    }
}

impl Listener {
    /// Creates a new [`Listener`] bound to the specified address.
    ///
    /// If the address starts with `unix:`, it will create a [`UnixListener`].
    /// Otherwise, it will create a [`TcpListener`].
    pub async fn bind(addr: &str) -> io::Result<Self> {
        if let Some(path) = addr.strip_prefix("unix:") {
            UnixListener::bind(path).map(Self::Unix)
        } else {
            TcpListener::bind(addr).await.map(Self::Tcp)
        }
    }

    /// Accepts a new incoming connection from this listener.
    ///
    /// Returns a tuple of the stream and the string representation of the peer address.
    pub async fn accept(&self, tcp_keepalive: &TcpKeepalive) -> io::Result<(Stream, Address)> {
        match self {
            Self::Tcp(listener) => {
                let (stream, addr) = listener.accept().await?;
                stream.set_nodelay(true)?;
                // Set TCP keepalive to 5 minutes, which is less than the connection idle timeout of 350 seconds in AWS ELB.
                // https://docs.aws.amazon.com/elasticloadbalancing/latest/network/network-load-balancers.html#connection-idle-timeout
                #[cfg(not(madsim))]
                {
                    let r = socket2::SockRef::from(&stream);
                    r.set_tcp_keepalive(tcp_keepalive)?;
                }
                Ok((Stream::Tcp(stream), Address::Tcp(addr)))
            }
            Self::Unix(listener) => {
                let (stream, addr) = listener.accept().await?;
                Ok((Stream::Unix(stream), Address::Unix(addr)))
            }
        }
    }
}

pub use socket2::TcpKeepalive;

```

## High-Level Overview

This file (`net.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 100
- Total characters: 3497
- Identifiers found: 36

### Extracted Identifiers

The following 36 identifiers were extracted from this file:

- `Address`
- `AddressRef`
- `AsyncRead`
- `AsyncWrite`
- `IpSocketAddr`
- `Listener`
- `RisingWave`
- `SockRef`
- `SocketAddr`
- `Some`
- `Stream`
- `Tcp`
- `TcpKeepalive`
- `TcpListener`
- `TcpStream`
- `Unix`
- `UnixListener`
- `UnixSocketAddr`
- `UnixStream`
- `accept`
- `as_pathname`
- `auto_enums`
- `bind`
- `cfg`
- `display`
- `enum_derive`
- `fmt`
- `from`
- `let`
- `map`
- `not`
- `pub`
- `set_nodelay`
- `set_tcp_keepalive`
- `strip_prefix`
- `tcp_keepalive`

## Code Structure

### Functions/Methods (3 found)

- `fmt()`
- `bind()`
- `accept()`

### Types/Classes (3 found)

- `Listener`
- `Stream`
- `Address`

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

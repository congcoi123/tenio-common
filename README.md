<p align="center">
  <a href="https://github.com/congcoi123/tenio">
    <img src="https://raw.githubusercontent.com/congcoi123/tenio/master/assets/tenio-github-logo.png" alt="TenIO — multiplayer game server framework">
  </a>
</p>

<h1 align="center">TenIO Common</h1>

<p align="center">
  Shared utilities and data serialization for the TenIO framework.
</p>

<p align="center">
  <a href="https://github.com/congcoi123/tenio"><img src="https://img.shields.io/badge/Java-21%2B-ED8B00?style=flat&logo=openjdk&logoColor=white" alt="Java 21 or newer"></a>
  <a href="https://central.sonatype.com/artifact/io.github.congcoi123/tenio-common"><img src="https://img.shields.io/maven-central/v/io.github.congcoi123/tenio-common?style=flat&label=Maven%20Central" alt="Maven Central version"></a>
  <a href="https://javadoc.io/doc/io.github.congcoi123/tenio-common"><img src="https://javadoc.io/badge2/io.github.congcoi123/tenio-common/javadoc.svg" alt="API documentation"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg?style=flat" alt="MIT license"></a>
</p>

<p align="center">
  <a href="https://github.com/congcoi123/tenio-common/actions/workflows/maven.yml"><img src="https://github.com/congcoi123/tenio-common/actions/workflows/maven.yml/badge.svg" alt="Maven build"></a>
  <a href="https://coveralls.io/github/congcoi123/tenio-common?branch=master"><img src="https://coveralls.io/repos/github/congcoi123/tenio-common/badge.svg?branch=master" alt="Test coverage"></a>
  <a href="https://github.com/congcoi123/tenio-common/commits/master"><img src="https://img.shields.io/github/last-commit/congcoi123/tenio-common?style=flat" alt="Latest commit"></a>
  <a href="https://github.com/congcoi123/tenio-common/issues"><img src="https://img.shields.io/github/issues/congcoi123/tenio-common?style=flat" alt="Open issues"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat" alt="Contributions welcome"></a>
  <a href="https://discord.gg/ybkNU87Psy"><img src="https://img.shields.io/discord/1146091189456613407?style=flat&logo=discord&logoColor=white&label=Discord" alt="Join the TenIO community"></a>
</p>

<p align="center">
  <a href="#installation">Installation</a> ·
  <a href="https://github.com/congcoi123/tenio">TenIO</a> ·
  <a href="https://github.com/congcoi123/tenio-core#readme">Core guide</a> ·
  <a href="https://github.com/congcoi123/tenio-examples#readme">Examples</a> ·
  <a href="https://javadoc.io/doc/io.github.congcoi123/tenio-common">API reference</a>
</p>

TenIO Common provides binary codecs, data containers, and runtime utilities for Java 21.
[TenIO Core](https://github.com/congcoi123/tenio-core#readme) uses these building blocks for its
multiplayer server. Use Common directly when you need to build payloads or reuse its utilities.
For transport, connection and player lifecycles, rooms, and command routing, see the Core guide.

| Area | Support |
| --- | --- |
| [Zero](#zero) | TenIO’s binary format for typed maps and arrays, including nested collections. |
| [MessagePack](#messagepack) | Typed map access and binary encoding with MessagePack. |
| Read-only snapshots | Detached snapshots for Zero maps and arrays; recursively immutable snapshots of supported scalar, array, collection and map values. |
| Configuration and logging | XML-backed settings and Log4j 2 integration with reusable string builders. |
| Tasks and workers | Scheduled task management and a bounded worker pool that rejects submissions when its queue is full. |
| Utility classes | Helpers for bytes, strings, math, time, class loading, OS detection, and XML. |

## Quick start

### Zero

Create a typed map, encode it, and decode it back to a map.

```java
import com.tenio.common.data.zero.utility.ZeroUtility;

var payload = ZeroUtility.newZeroMap()
    .putInteger("playerId", 42)
    .putString("name", "Frostgrove");

byte[] bytes = payload.toBinaries();
var decoded = ZeroUtility.binariesToMap(bytes);
System.out.println(decoded.getString("name")); // Frostgrove
```

Use `ZeroUtility.newZeroArray()` with `ZeroUtility.binariesToArray(...)` for a Zero array. Call
`getReadonlyZeroMap()` to take a detached read-only snapshot of a map before handing it to another
part of the application.

### MessagePack

Use the MessagePack codec when the receiving application expects a MessagePack map.

```java
import com.tenio.common.data.msgpack.MsgPackUtility;

var payload = MsgPackUtility.newMsgPackMap()
    .putInteger("playerId", 42)
    .putBoolean("ready", true);

byte[] bytes = MsgPackUtility.serialize(payload);
var decoded = MsgPackUtility.deserialize(bytes);
System.out.println(decoded.getBoolean("ready")); // true
```

Choose the codec agreed on by both sides of the connection. For TenIO network packets and Java
client usage, see the [TenIO Core guide](https://github.com/congcoi123/tenio-core#java-client-sdk).

## Data contracts

Both codecs reject duplicate map keys, malformed UTF-8, trailing payloads, and unsupported
wire data. Both enforce a 16 MiB encoded-message limit and 64-level nesting bound. Zero
uses its existing signed-short lengths and an 8 MiB binary element limit. MessagePack
accepts up to 1,000,000 entries per collection and signed 64-bit integer values; scalar integers
decode as Integer where possible, otherwise Long. Byte, short, int and long accessors reject
overflow and non-integral or non-finite floating values instead of silently narrowing them.
Raw binary values remain byte arrays. The existing wire representations are unchanged.

Mutable data collections are not thread-safe. Pass a detached snapshot across thread ownership
boundaries. Generic snapshots accept null, immutable scalar types (strings, primitive wrappers,
UUID, BigInteger, BigDecimal), string-keyed maps, collections and arrays. They reject unknown
mutable leaves and cyclic or excessively deep/large containers. Zero snapshots validate at
creation, cache their own wire bytes and return defensive copies for mutable data.

## Runtime utilities

Configuration is loaded during setup before sharing with worker threads. Typed configuration
getters read strings, while isDefined accepts non-null extension objects and treats null/missing
and the string -1 as undefined. A missing boolean is false; malformed non-boolean strings
are rejected. Duplicate keys preserve the original value, and conventional sensitive key names
are redacted in printed diagnostics. Application code remains responsible for protecting secrets
inside arbitrary nested extension objects.

Class discovery uses the caller's context class loader and includes descendants of the selected
package, not adjacent similarly named packages. It handles ordinary class directories and JAR
resources. The scheduled task manager captures the scheduler returned by each successful task
startup and cancels all registered tasks even if one shutdown fails. Worker pool capacity is
the pending queue size in addition to active workers; stopping interrupts running workers and
discards pending work. Logging releases borrowed builders even when formatting or logging fails,
and caps retained idle builders after traffic spikes.

Use MathUtility.setSeed to reproduce the shared random sequence when calls arrive in the same
order. Random text generated by StringUtility is for non-security uses only.

## Development and benchmarking

Use Java 21 and run from the repository root:

    java tools/verification/CheckClassDocumentation.java
    mvn clean verify
    python tools/verification/check-artifacts.py

This checks all production and test type documentation, license headers, explicit imports,
braces, production constants, unit tests, JaCoCo coverage, and the actual built JARs.
The normal build does not sign, publish or deploy. Release signing and Maven Central
publishing are isolated behind the explicit release profile.

For measured, headless workloads and formatted per-catalogue results, see the
[benchmark guide](benchmarks/README.md). Run benchmarks separately from the unit suite.

## Requirements

Java 21 or newer. The library uses the following dependencies.

| Dependency | Used for |
| --- | --- |
| MessagePack Core | MessagePack binary encoding and decoding |
| Jackson Databind and JSON-java | Configuration and JSON processing |
| Guava | Shared collection and concurrency helpers |
| Log4j 2 | Logging API and implementation |

## License

TenIO Common is available under the [MIT License](LICENSE).

## Changelog

See the [changelog](CHANGELOG.md) for the full release history.

## Contributing

See the [contributing guide](CONTRIBUTING.md) and [release checklist](CHECKLIST.md).

## Installation

Add the dependency to your Maven project.

```xml
<dependency>
    <groupId>io.github.congcoi123</groupId>
    <artifactId>tenio-common</artifactId>
    <version>1.1.0</version>
</dependency>
```

To build from source or install the version into your local Maven repository, run these commands
from the repository root.

```sh
git clone https://github.com/congcoi123/tenio-common.git
cd tenio-common
mvn clean install
```

> Happy Coding

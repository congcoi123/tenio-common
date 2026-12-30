# TenIO Common benchmarks

Run the current library's headless workloads separately from ordinary unit tests (Java 21,
Maven, Python 3.10+). Commands from the repository root:

```bat
benchmarks\run.cmd --suite quick
benchmarks\run.cmd --suite extended
```

```sh
bash benchmarks/run.sh --suite quick
bash benchmarks/run.sh --suite extended
```

| Catalogue | Verified workload |
| --- | --- |
| Serialization | Zero and MessagePack mixed payload encode/decode; checksum validates values. |
| Snapshots | Detached Zero nested reads, encoded bytes, and recursively immutable generic copies. |
| Concurrency | Eight simultaneous builder borrowers, bounded worker executor completing every accepted task. |
| Scheduler | Real delayed task creation and cancellation with cancellation state verified. |
| Startup discovery | Repeated classpath package discovery with an expected class present. |

Every row prints measured operations, elapsed milliseconds and operations/second. Quick uses 10,000 sequential operations (100 lifecycle/discovery operations); extended uses 100,000 (1,000 lifecycle/discovery operations). Both include 1,000 sequential warmup iterations. The runtime/pool workloads are finite and use a 30-second wait bound. Each run creates a fresh directory under `benchmarks/target` with its Maven log, fresh build and JSON receipt. Use `--repo PATH --offline` to select an isolated offline Maven repository. No install or deploy is performed. These are single-machine synthetic workloads, not JMH statistical benchmarks or production-capacity claims. Compare like-for-like JVMs and machines.

```sh
mvn -Pbenchmarks -Djacoco.skip=true -Dtest=CommonBenchmarkTest -Dtenio.benchmark.suite=quick test
```


#!/usr/bin/env python3
# The MIT License
#
# Copyright (c) 2016-2027 kong <congcoi123@gmail.com>
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

"""Run the current Common headless benchmark catalogue, with fresh machine evidence."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "Zero round trip", "MessagePack round trip", "Detached Zero reads",
    "Immutable generic copy", "Builder borrow and repay", "Worker task execution",
    "Create and cancel", "Class discovery",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=["quick", "extended"], default="quick")
    parser.add_argument("--maven", default="mvn.cmd" if os.name == "nt" else "mvn")
    parser.add_argument("--repo", type=Path, help="Optional isolated Maven dependency repository")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    base = ROOT / "benchmarks" / "target"
    base.mkdir(exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix="run-", dir=base))
    maven = shutil.which(args.maven) or args.maven
    command = [maven, "--batch-mode", "--no-transfer-progress", "-Dstyle.color=never"]
    if args.offline:
        command.append("-o")
    if args.repo:
        command.append("-Dmaven.repo.local=" + str(args.repo.resolve()))
    command.extend([f"-Dtenio.build.directory={output / 'build'}", "-Pbenchmarks",
                    "-Djacoco.skip=true", "-Dtest=CommonBenchmarkTest",
                    f"-Dtenio.benchmark.suite={args.suite}", "test"])
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                            errors="replace", timeout=600, check=False)
    (output / "maven.log").write_text(result.stdout, encoding="utf-8")
    metrics = [json.loads(row) for row in re.findall(r"^BENCHMARK (\{.*\})\s*$",
                                                     result.stdout, re.MULTILINE)]
    names = {row["workload"] for row in metrics}
    if result.returncode or names != EXPECTED or len(metrics) != len(EXPECTED):
        print(f"Benchmark failed or incomplete. Log: {output / 'maven.log'}", file=sys.stderr)
        return 1
    print(f"TenIO Common benchmark | {args.suite} suite | {len(metrics)} workloads")
    print(f"{'Catalogue':<20} {'Workload':<27} {'Ops':>10} {'ms':>12} {'Ops/s':>14}")
    print("-" * 87)
    for row in metrics:
        if row["operations"] <= 0 or row["elapsedNanos"] <= 0:
            raise ValueError("Invalid benchmark evidence")
        row["operationsPerSecond"] = row["operations"] * 1e9 / row["elapsedNanos"]
        print(f"{row['category']:<20} {row['workload']:<27} {row['operations']:>10,} "
              f"{row['elapsedNanos'] / 1e6:>12,.2f} {row['operationsPerSecond']:>14,.0f}")
    receipt = {"status": "passed", "suite": args.suite,
               "completedUtc": datetime.now(timezone.utc).isoformat(),
               "scope": "single-machine headless synthetic workload; no production guarantees",
               "verifiedWorkloads": len(metrics), "metrics": metrics}
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"PASS | JSON receipt: {output / 'receipt.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


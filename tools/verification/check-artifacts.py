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

"""Check exact packaged Common artifacts, license, source identity and Java 21 classes."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[2]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def normalize(content):
    return content.replace(b"\r\n", b"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / "target")
    args = parser.parse_args()
    pom = ET.parse(ROOT / "pom.xml")
    ns = {"m": "http://maven.apache.org/POM/4.0.0"}
    version = pom.findtext("m:version", namespaces=ns)
    base = args.build / f"tenio-common-{version}"
    license_bytes = (ROOT / "LICENSE").read_bytes()
    artifact = Path(str(base) + ".jar")
    with zipfile.ZipFile(artifact) as binary:
        require(normalize(binary.read("META-INF/LICENSE")) == normalize(license_bytes),
                "binary license is missing or different")
        classes = [name for name in binary.namelist() if name.endswith(".class")]
        require(bool(classes), "empty artifact")
        require(all(struct.unpack(">H", binary.read(name)[6:8])[0] == 65 for name in classes),
                "incorrect class file version")
        require(not any(name.endswith("Test.class") for name in classes), "test leaked into JAR")
    with zipfile.ZipFile(Path(str(base) + "-sources.jar")) as sources:
        files = list((ROOT / "src/main/java").rglob("*.java"))
        for file in files:
            name = file.relative_to(ROOT / "src/main/java").as_posix()
            require(normalize(sources.read(name)) == normalize(file.read_bytes()),
                    f"mismatched source file: {name}")
    with zipfile.ZipFile(Path(str(base) + "-javadoc.jar")) as docs:
        require("index.html" in docs.namelist(), "Javadoc index missing")
    print(json.dumps({"status": "artifacts-verified", "version": version,
                      "classes": len(classes), "sourceFiles": len(files), "javaRelease": 21,
                      "licenseVerified": True,
                      "sha256": hashlib.sha256(artifact.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    main()


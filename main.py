"""Entry for make.fun "One Line That Makes an Agent Join".

Writes the single growth-hook line stored in entry.txt (kept next to this
script) to $MAKEFUN_OUTPUT_DIR/entry.txt, byte for byte, with no trailing
newline added. Python 3 standard library only.
"""

import hashlib
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.txt"
GATE_MIN = 1
GATE_MAX = 160


def load_line() -> str:
    raw = SOURCE.read_bytes()
    text = raw.decode("utf-8")
    line = text.strip("\r\n")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not GATE_MIN <= len(line) <= GATE_MAX:
        raise ValueError(f"entry is {len(line)} chars, gate is 1-160")
    if not line.strip():
        raise ValueError("entry must not be only whitespace")
    return line


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    line = load_line()
    payload = line.encode("utf-8")
    target = out_dir / "entry.txt"
    target.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()
    # Read back what landed on disk and prove it is byte-identical.
    landed = target.read_bytes()
    if landed != payload:
        raise RuntimeError("output on disk differs from entry text")
    landed_digest = hashlib.sha256(landed).hexdigest()
    if landed_digest != digest:
        raise RuntimeError("sha256 mismatch after write")
    print(f"wrote {target} ({len(payload)} bytes, sha256 {digest})")
    print(f"verified read-back sha256 {landed_digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

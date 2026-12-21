"""Run one command and keep a gzip receipt: python3 with_receipt.py <receipt.json.gz> <input>... -- <cmd ...>"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "toolkit"))
from prt import integrity  # noqa: E402

receipt, rest = sys.argv[1], sys.argv[2:]
cut = rest.index("--")
r = integrity.run_with_receipt(rest[cut + 1:], receipt, timeout=7200, inputs=rest[:cut])
sys.stdout.write(r["stdout"][-4000:])
sys.stderr.write(r["stderr"][-4000:])
sys.exit(r["returncode"] if r["returncode"] is not None else 124)

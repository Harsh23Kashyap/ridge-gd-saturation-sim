"""Run one command under prt.integrity.run_with_receipt: python3 scripts/receipt.py <receipt.json.gz> -- <cmd...>"""
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

receipt, cmd = sys.argv[1], sys.argv[sys.argv.index("--") + 1:]
rec = integrity.run_with_receipt(cmd, os.path.join(PKG, receipt), cwd=PKG, timeout=3600)
sys.stdout.write(rec["stdout"])
sys.stderr.write(rec["stderr"])
sys.exit(1 if rec["returncode"] != 0 else 0)

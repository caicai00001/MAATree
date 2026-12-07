# -*- coding: utf-8 -*-
"""提取 maafw.log 的识别轨迹: python tools/reco_trace.py [行数]"""
import io
import re
import sys

LOG = r"e:\python_test\MAATree\debug_maactl\maafw.log"
n = int(sys.argv[1]) if len(sys.argv) > 1 else 35
pat = re.compile(r"reco (hit|miss) \[result\.name=([^\]]+)\]( \[result\.box=\[([^\]]+)\])?")
out = []
for line in io.open(LOG, encoding="utf-8", errors="ignore"):
    m = pat.search(line)
    if m:
        out.append(f"{line[11:19]} {m.group(1)} {m.group(2)} {m.group(4) or ''}")
for x in out[-n:]:
    print(x)

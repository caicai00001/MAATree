# -*- coding: utf-8 -*-
"""打印 maafw.log 最近 N 条节点活动。用法: python tools/log_tail.py [N] [日志路径]"""
import io, sys, os

n = int(sys.argv[1]) if len(sys.argv) > 1 else 15
log = sys.argv[2] if len(sys.argv) > 2 else r"e:\python_test\MAATree\debug_maactl\maafw.log"
names = []
for line in io.open(log, encoding="utf-8", errors="ignore").read().splitlines():
    if "Node.Recognition.Succeeded" in line or "Node.Action.Completed" in line or "NextList.Completed" in line:
        i = line.find('"name":"')
        if i >= 0:
            j = line.find('"', i + 8)
            names.append(line[i + 8:j] + ("[命中]" if "Recognition.Succeeded" in line else ""))
print(" -> ".join(names[-n:]))
print("日志大小: %d KB" % (os.path.getsize(log) // 1024))

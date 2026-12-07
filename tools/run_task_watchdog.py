# -*- coding: utf-8 -*-
"""maactl 任务看门狗：硬超时 + 日志停滞检测 + 结果摘要
用法: python tools/run_task_watchdog.py <任务名> [设备地址] [硬超时秒] [停滞秒]
"""
import subprocess, time, os, sys, pathlib, io, json

def _last_nodes(log_file, n=1):
    try:
        text = io.open(log_file, "r", encoding="utf-8", errors="ignore").read()
        names = []
        for line in text.splitlines():
            if "Node.Recognition.Failed" in line or "Node.Recognition.Succeeded" in line:
                i = line.find('"name":"')
                if i >= 0:
                    j = line.find('"', i + 8)
                    names.append(line[i + 8:j] + ("[命中]" if "Succeeded" in line else ""))
        return names[-n:] if names else []
    except Exception:
        return []

def run(task, device="127.0.0.1:16416", timeout=30, stall=15, extra=None):
    root = pathlib.Path(r"e:\python_test\MAATree")
    safe = "".join(c if c not in '\\/:*?"<>|()（） ' else "_" for c in task)
    log_dir = root / "debug_maactl" / safe
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "maafw.log"

    cmd = ("maactl run -t \"%s\" -if \"%s\" --lib-dir \"%s\" -a %s -log \"%s\""
           % (task, root / "assets", root / "deps" / "bin", device, log_dir))
    if extra:
        # extra 为 JSON 文件路径，内容: {"options": [["选项名", "case名"], ...]}
        opts = json.load(io.open(extra, encoding="utf-8")).get("options", [])
        for n, v in opts:
            cmd += " --option \"%s=%s\"" % (n, v)
    start = time.time()
    proc = subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)

    last_size = -1
    last_change = time.time()
    status = None
    while True:
        time.sleep(3)
        if proc.poll() is not None:
            status = "SUCCESS" if proc.returncode == 0 else "FAIL(exit=%d)" % proc.returncode
            break
        now = time.time()
        elapsed = now - start
        try:
            size = log_file.stat().st_size
        except OSError:
            size = 0
        if size != last_size:
            last_size = size
            last_change = now
        elif now - last_change > stall:
            status = "STALLED(日志 %ds 无增长)" % int(now - last_change)
            break
        if elapsed > timeout:
            status = "TIMEOUT(超过 %ds)" % int(timeout)
            break
        # 实时播报：最近一次识别的节点
        last = _last_nodes(log_file, 1)
        print("[%3ds] 日志 %dKB | 最近识别: %s" % (int(elapsed), size // 1024,
              last[0] if last else "<等待识别>"), flush=True)
    if proc.poll() is None:
        subprocess.run("taskkill /F /T /PID %d" % proc.pid, shell=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1)
        if proc.poll() is None:
            proc.kill()

    elapsed = int(time.time() - start)
    print("任务: %s" % task)
    print("状态: %s  用时: %ds" % (status, elapsed))

    # 从日志提取最近识别的节点（判断卡在哪）
    tail = _last_nodes(log_file, 6)
    print("最后识别活动: " + (" -> ".join(tail) if tail else "<无识别记录>"))

if __name__ == "__main__":
    t = sys.argv[1]
    dev = sys.argv[2] if len(sys.argv) > 2 else "127.0.0.1:16416"
    hard = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    st = int(sys.argv[4]) if len(sys.argv) > 4 else 15
    extra = sys.argv[5] if len(sys.argv) > 5 else None
    run(t, dev, hard, st, extra)

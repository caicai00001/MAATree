# -*- coding: utf-8 -*-
"""单节点/单任务运行器：直用 maafw Python 绑定，绕过 maactl（其 MuMuManager 设备发现易挂死）。

用法:
    python tools/run_node.py <节点名或任务名> [override.json路径] [设备地址]

- override.json 格式与 maactl -ovf 一致: {"节点名": {"action": "Click", ...}}
- 成功 exit=0，识别/执行失败 exit=1，环境错误 exit=2/3
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets" / "resource" / "base"
ADB_PATH = r"D:\mumu\MuMuPlayer\nx_main\adb.exe"


def main():
    if len(sys.argv) < 2:
        print("usage: python tools/run_node.py <entry> [override.json] [device]")
        sys.exit(2)
    entry = sys.argv[1]
    override = None
    address = "127.0.0.1:16416"
    for arg in sys.argv[2:]:
        if ":" in arg or "." in arg and not arg.endswith(".json"):
            address = arg
        elif arg.endswith(".json"):
            override = json.loads(Path(arg).read_text(encoding="utf-8"))

    from maa.resource import Resource
    from maa.controller import AdbController
    from maa.tasker import Tasker
    from maa.define import LoggingLevelEnum, MaaAdbInputMethodEnum

    log_dir = ROOT / "debug_maactl" / "pyrun"
    log_dir.mkdir(parents=True, exist_ok=True)
    Tasker.set_log_dir(log_dir)
    Tasker.set_stdout_level(LoggingLevelEnum.Info)

    res = Resource()
    job = res.post_bundle(str(ASSETS))
    job.wait()
    if not job.succeeded:
        print("resource load failed:", job.status)
        sys.exit(2)

    # AdbShell 输入：无 minitouch/maatouch 守护进程，避免退出时杂散触摸污染游戏状态
    ctrl = AdbController(adb_path=ADB_PATH, address=address,
                         input_methods=int(MaaAdbInputMethodEnum.AdbShell))
    job = ctrl.post_connection()
    job.wait()
    if not job.succeeded:
        print("connect failed:", job.status)
        sys.exit(3)

    tasker = Tasker()
    tasker.bind(res, ctrl)
    if not tasker.inited:
        print("tasker bind failed")
        sys.exit(2)

    entries = [e.strip() for e in entry.split(",") if e.strip()]
    pre_click = None
    if "--pre" in sys.argv:
        x, y = sys.argv[sys.argv.index("--pre") + 1].split(",")
        pre_click = (int(x), int(y))
    rc = 0
    for ent in entries:
        print(f"=== run: {ent} ===")
        if pre_click:
            ctrl.post_click(*pre_click).wait()
            import time as _t
            _t.sleep(3)
            print(f"pre-click: {pre_click}")
        job = tasker.post_task(ent, pipeline_override=override or {})
        try:
            import cv2
            cap = ctrl.post_screencap()
            cap.wait()
            if cap.succeeded:
                pre = ROOT / "debug_maactl" / "shots" / "run_pre_state.png"
                pre.parent.mkdir(parents=True, exist_ok=True)
                cv2.imwrite(str(pre), cap.get())
                print("pre-task screenshot:", pre)
        except Exception as e:
            print("pre-task screenshot failed:", e)
        job.wait()
        ok = job.succeeded
        print("result:", getattr(job.status, "name", job.status))
        if not ok:
            rc = 1
            try:
                detail = job.get()
                if detail and detail.nodes:
                    node = detail.nodes[-1]
                    reco = node.recognition
                    print("last node:", node.name, "| algo:", getattr(reco, "algorithm", None))
                    print("best:", reco.best_result, "| filtered:", reco.filtered_results)
            except Exception as e:
                print("no detail:", e)
            break
    sys.exit(rc)


if __name__ == "__main__":
    main()

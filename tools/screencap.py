# -*- coding: utf-8 -*-
"""720p 截图工具：直连设备，走 MaaFW 同源截图空间（1280x720）。

用法:
    python tools/screencap.py <输出路径.png> [设备地址]

默认设备地址 127.0.0.1:16416，adb 路径取 MuMu 默认安装。
输出的 PNG 与 MaaFW 识别空间一致，可直接裁模板/校 roi。
"""
import sys
from pathlib import Path

ADB_PATH = r"D:\mumu\MuMuPlayer\nx_main\adb.exe"


def main():
    if len(sys.argv) < 2:
        print("usage: python tools/screencap.py <output.png> [device_address]")
        sys.exit(1)
    out = Path(sys.argv[1])
    address = sys.argv[2] if len(sys.argv) > 2 else "127.0.0.1:16416"

    from maa.controller import AdbController

    ctrl = AdbController(adb_path=ADB_PATH, address=address)
    job = ctrl.post_connection()
    job.wait()
    if not job.succeeded:
        print("connect failed:", job.status)
        sys.exit(2)

    cap = ctrl.post_screencap()
    cap.wait()
    if not cap.succeeded:
        print("screencap failed")
        sys.exit(3)

    img = cap.get()
    out.parent.mkdir(parents=True, exist_ok=True)
    import cv2

    cv2.imwrite(str(out), img)
    h, w = img.shape[:2]
    print(f"saved: {out}  size={w}x{h}")


if __name__ == "__main__":
    main()

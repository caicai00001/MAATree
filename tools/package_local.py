# -*- coding: utf-8 -*-
"""本地打包脚本（按 .github/workflows/install.yml Windows 流程整理）。

用法:
    python tools/package_local.py [--tag v1.0.0-local] [--with-python] [--zip] [--clean]

说明:
- 默认复用缓存的 MFA/ 目录（首次运行自动下载 MFAAvalonia win-x64 并解压到 MFA/）。
- 默认不下载嵌入式 Python（方便快速验证界面与资源）；需要完整离线包时加 --with-python。
- 产物输出在仓库根目录 install/ 下，可直接运行 install/MFAAvalonia.exe 验证。
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MFA_DIR = ROOT / "MFA"
INSTALL_DIR = ROOT / "install"
WORKFLOW_YML = ROOT / ".github" / "workflows" / "install.yml"


def read_mfaa_version() -> str:
    if WORKFLOW_YML.exists():
        m = re.search(r'MFAA_VERSION:\s*"([^"]+)"', WORKFLOW_YML.read_text(encoding="utf-8"))
        if m:
            return m.group(1)
    return "v2.16.6"


def ensure_mfa(version: str):
    exe = MFA_DIR / "MFAAvalonia.exe"
    if exe.exists():
        print(f"[MFA] 复用已缓存目录: {MFA_DIR}")
        return
    MFA_DIR.mkdir(parents=True, exist_ok=True)
    api_url = f"https://api.github.com/repos/MaaXYZ/MFAAvalonia/releases/tags/{version}"
    print(f"[MFA] 查询 {version} 发行包: {api_url}")
    rel = json.loads(urllib.request.urlopen(api_url, timeout=20).read().decode("utf-8"))
    asset = next((a for a in rel.get("assets", []) if "win-x64" in a["name"]), None)
    if not asset:
        raise RuntimeError(f"未在 MFAAvalonia {version} 中找到 win-x64 资产")
    zip_path = MFA_DIR / asset["name"]
    print(f"[MFA] 下载 {asset['browser_download_url']} -> {zip_path}")
    subprocess.run(
        ["curl.exe", "-L", "--fail", "-o", str(zip_path), asset["browser_download_url"]],
        check=True,
    )
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(MFA_DIR)
    zip_path.unlink(missing_ok=True)
    print(f"[MFA] 解压完成: {MFA_DIR}")


def build_ico() -> Path:
    from PIL import Image

    src = ROOT / "assets" / "logo.png"
    dst = INSTALL_DIR / "assets" / "logo.ico"
    dst.parent.mkdir(parents=True, exist_ok=True)
    img = Image.open(src)
    img.save(dst, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (24, 24), (16, 16)])
    print(f"[ICO] 已生成: {dst}")
    return dst


def main():
    parser = argparse.ArgumentParser(description="MAATree 本地 Windows 打包脚本")
    parser.add_argument("--tag", default="v0.0.0-local", help="版本号标签")
    parser.add_argument("--with-python", action="store_true", help="同时安装嵌入式 Python（调用 setup_embed_python.py）")
    parser.add_argument("--zip", action="store_true", help="额外打包生成 zip 压缩包")
    parser.add_argument("--clean", action="store_true", help="清理旧 install/ 后重新打包")
    args = parser.parse_args()

    if args.clean and INSTALL_DIR.exists():
        print("[Clean] 清理旧 install/ ...")
        shutil.rmtree(INSTALL_DIR)

    INSTALL_DIR.mkdir(parents=True, exist_ok=True)

    mfaa_ver = read_mfaa_version()
    ensure_mfa(mfaa_ver)

    if args.with_python:
        print("[Python] 安装嵌入式 Python ...")
        subprocess.run([sys.executable, str(ROOT / "tools" / "ci" / "setup_embed_python.py")], cwd=ROOT, check=True)

    # 复制 MFA 文件到 install/（不覆盖后续 install.py 生成的目录）
    print("[MFA] 复制 MFAAvalonia 到 install/ ...")
    shutil.copytree(MFA_DIR, INSTALL_DIR, dirs_exist_ok=True)

    # 移除 MFAAvalonia 自带的大写 Assets，改为小写 assets/logo.ico
    upper_assets = INSTALL_DIR / "Assets"
    if upper_assets.exists():
        shutil.rmtree(upper_assets)
    build_ico()

    # 运行 install.py（复制 deps/bin v6.0.0、resource、interface.json、interface/、docs 等）
    print(f"[Install] 运行 tools/install.py {args.tag} ...")
    subprocess.run([sys.executable, str(ROOT / "tools" / "install.py"), args.tag], cwd=ROOT, check=True)

    # 按 CI 规则补全 interface.json 元信息
    iface_path = INSTALL_DIR / "interface.json"
    iface = json.loads(iface_path.read_text(encoding="utf-8"))
    iface.update({
        "name": "MAATree",
        "custom_title": f"树批小助手{args.tag}",
        "url": "https://github.com/caicai00001/MAATree",
        "version": args.tag,
    })
    iface_path.write_text(json.dumps(iface, ensure_ascii=False, indent=4) + "\n", encoding="utf-8")

    # 复制依赖安装脚本
    shutil.copy2(ROOT / "tools" / "DependencySetup_依赖库安装.bat", INSTALL_DIR / "DependencySetup_依赖库安装.bat")

    if args.zip:
        zip_out = ROOT / f"MAATree-win-x86_64-{args.tag}"
        archive = shutil.make_archive(str(zip_out), "zip", root_dir=INSTALL_DIR)
        print(f"[Zip] 已生成: {archive}")

    print(f"\n本地打包完成！可直接运行验证: {INSTALL_DIR / 'MFAAvalonia.exe'}")


if __name__ == "__main__":
    main()

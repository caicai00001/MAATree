from pathlib import Path

import shutil

assets_dir = Path(__file__).parent.parent / "assets"


def configure_ocr_model():
    src = assets_dir / "MaaCommonAssets" / "OCR" / "ppocr_v4" / "zh_cn"
    dst = assets_dir / "resource" / "base" / "model" / "ocr"
    if not src.exists():
        if dst.exists():
            print(f"[configure] 跳过 OCR 复制（{src} 不存在，已使用现有 {dst}）")
            return
        raise FileNotFoundError(f"OCR model source not found: {src}")
    shutil.copytree(
        src,
        dst,
        dirs_exist_ok=True,
    )


if __name__ == "__main__":
    configure_ocr_model()

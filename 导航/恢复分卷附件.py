#!/usr/bin/env python3
"""合并 GPT- 资料库中的分卷附件，并核对原件大小及 SHA-256。"""
import argparse
import hashlib
import json
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    manifest_path = args.manifest.resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("format") != "gpt-archive-parts-v1":
        raise SystemExit("不支持的分卷格式")
    output = args.output or manifest_path.parent / Path(manifest["original_name"]).name
    digest = hashlib.sha256()
    total = 0
    with output.open("xb") as destination:
        for part in manifest["parts"]:
            path = manifest_path.parent / Path(part["file"]).name
            if part["offset"] != total:
                raise SystemExit("分卷顺序不连续")
            count = 0
            with path.open("rb") as source:
                while block := source.read(1024 * 1024):
                    destination.write(block)
                    digest.update(block)
                    count += len(block)
                    total += len(block)
            if count != part["size"]:
                raise SystemExit("分卷大小不符")
    if total != manifest["size"] or digest.hexdigest() != manifest["sha256"]:
        raise SystemExit("合并后的大小或 SHA-256 不符，请检查下载是否完整")
    print(f"已恢复并通过校验：{output}")

if __name__ == "__main__":
    main()

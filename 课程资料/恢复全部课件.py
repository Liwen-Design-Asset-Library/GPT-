#!/usr/bin/env python3
"""Restore the three source PDFs from the repository's verified binary parts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile

def digest_file(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def restore_course(root, course, verify_only):
    manifest_path = root / course["source_manifest"]
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    target = root / "课程资料" / "还原的PDF" / course["original_name"]
    if not verify_only and target.exists():
        if target.stat().st_size == course["size"] and digest_file(target) == course["sha256"]:
            print("已存在且校验一致：" + str(target))
            return
        raise FileExistsError("目标文件已存在且与课件不同，不覆盖：" + str(target))
    output = None
    temporary = None
    try:
        if not verify_only:
            target.parent.mkdir(parents=True, exist_ok=True)
            output = tempfile.NamedTemporaryFile(dir=target.parent, prefix=".restoring-", suffix=".pdf", delete=False)
            temporary = Path(output.name)
        sha = hashlib.sha256()
        total = 0
        for part in manifest["parts"]:
            part_path = manifest_path.parent / part["file"]
            if not part_path.is_file():
                raise FileNotFoundError("缺少分卷，请先下载完整仓库：" + str(part_path))
            if total != part["offset"] or part_path.stat().st_size != part["size"]:
                raise ValueError("分卷大小或顺序不一致：" + str(part_path))
            part_hash = hashlib.sha1(("blob " + str(part["size"]) + "\0").encode("ascii"))
            with part_path.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    sha.update(block)
                    part_hash.update(block)
                    total += len(block)
                    if output:
                        output.write(block)
            if part_hash.hexdigest() != part["git_blob_sha"]:
                raise ValueError("分卷 Git blob SHA 不一致：" + str(part_path))
        if total != course["size"] or sha.hexdigest() != course["sha256"]:
            raise ValueError("恢复后的原件大小或 SHA-256 不一致：" + course["name"])
        if total != manifest["size"] or sha.hexdigest() != manifest["sha256"]:
            raise ValueError("原件与分卷清单不一致：" + course["name"])
        if output:
            output.close()
            output = None
            os.replace(temporary, target)
            temporary = None
        print(("校验通过：" if verify_only else "已还原：") + course["original_name"])
    finally:
        if output:
            output.close()
        if temporary and temporary.exists():
            temporary.unlink()

def main():
    parser = argparse.ArgumentParser(description="恢复并校验课件 PDF；需要下载完整仓库。")
    parser.add_argument("--course", choices=["interaction", "ios", "product"], help="只处理指定课件")
    parser.add_argument("--verify-only", action="store_true", help="只校验分卷，不生成 PDF")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    library = json.loads((root / "课程资料" / "课件索引.json").read_text(encoding="utf-8"))
    selected = [c for c in library["courses"] if not args.course or c["id"] == args.course]
    for course in selected:
        restore_course(root, course, args.verify_only)

if __name__ == "__main__":
    main()

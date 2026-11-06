"""同键名多图随机测试：python tests/stickers_test.py"""
from __future__ import annotations

import json
import pathlib
import random
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import stickers  # noqa: E402

PASS = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS
    if not cond:
        raise AssertionError(f"[FAIL] {name} {detail}")
    PASS += 1
    print(f"  ok  {name}")


def main() -> None:
    tmp = pathlib.Path(tempfile.mkdtemp())
    (tmp / "开心.jpg").write_bytes(b"a")
    (tmp / "开心_1.jpg").write_bytes(b"b")
    (tmp / "开心-2.png").write_bytes(b"c")
    (tmp / "无语.png").write_bytes(b"d")
    (tmp / "index.json").write_text(
        json.dumps({"aliases": {"高兴": "开心"}}, ensure_ascii=False), encoding="utf-8"
    )

    old = stickers.DIR
    stickers.DIR = tmp
    try:
        all_map = stickers._all()
        check("同键归并三张", len(all_map["开心"]) == 3, str(all_map.get("开心")))
        check("available 保留单路径接口", isinstance(stickers.available()["开心"], pathlib.Path))

        random.seed(0)
        picked = {stickers.resolve("开心").name for _ in range(40)}
        check("解析时随机挑图", len(picked) >= 2, str(picked))
        check("别名可解析", stickers.resolve("高兴") is not None)
        check("旧单图键仍可解析", stickers.resolve("无语") == tmp / "无语.png")

        entries = stickers.search("开心", limit=1)
        check("搜索命中", bool(entries) and entries[0]["key"] == "开心", str(entries))
        check("条目路径存在", bool(entries) and pathlib.Path(entries[0]["path"]).exists())
        check("提示里列出键名", "开心" in stickers.prompt_hint())

        paths = stickers._all()["开心"]
        check("精确指定文件", stickers.resolve("开心_1") == tmp / "开心_1.jpg")
        check("按序号指定", stickers.resolve("开心#2") == paths[1], str(paths))
        check("别名加序号", stickers.resolve("高兴#1") == paths[0])
        check("序号越界返回空", stickers.resolve("开心#9") is None)
    finally:
        stickers.DIR = old

    print(f"\n全部通过：{PASS} 项")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""在本地应用或撤销 Fizgig 简体中文补丁。"""

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess

from patch_series import LOCALE, PATCHES, TARGETS, assemble


ROOT = Path(__file__).resolve().parent.parent


def patch_for_tree(patch, root):
    """Match hunk lines to the work tree's newline style, without converting whole files."""
    for name in TARGETS:
        path = root / name
        if not path.exists():
            continue
        with path.open("rb") as source:
            if not source.readline().endswith(b"\r\n"):
                continue
        prefix = f"diff --git a/{name} b/{name}\n".encode()
        start = patch.find(prefix)
        if start < 0:
            continue
        end = patch.find(b"\ndiff --git ", start)
        end = len(patch) if end == -1 else end + 1
        hunk = patch.index(b"\n@@ ", start, end) + 1
        # Keep the diff headers LF. Only the content and context lines describe file bytes.
        part = re.sub(rb"^([ +\-].*)\n", rb"\1\r\n", patch[hunk:end], flags=re.MULTILINE)
        patch = patch[:hunk] + part + patch[end:]
    return patch


def main():
    parser = argparse.ArgumentParser(description="应用或还原 Fizgig 简体中文补丁")
    parser.add_argument("action", nargs="?", choices=("apply", "restore", "status"),
                        help="apply：应用；restore：还原；status：查看状态")
    parser.add_argument("--root", type=Path, default=ROOT, help="Fizgig 根目录；默认是补丁文件夹的上一级")
    args = parser.parse_args()

    root = args.root.resolve()
    if not all((root / name).is_file() for name in ("fizgig.py", *(name for name in TARGETS if name != LOCALE))):
        print(f"未找到 Fizgig：{root}\n请把 fizgig-zh-CN 文件夹放在 Fizgig 根目录下。")
        return 1
    git = shutil.which("git")
    if git is None:
        print("未找到 Git。请先安装 Git，并确认终端能运行 git --version。")
        return 1
    try:
        series, parts, reverse_parts = assemble(PATCHES)
        patch = patch_for_tree(series, root)
    except (OSError, ValueError) as exc:
        print(f"无法载入整套补丁，未修改任何文件：{exc}")
        return 1

    # Treat an extracted source ZIP as its own work tree even if it sits inside a different Git repository.
    env = {k: v for k, v in os.environ.items() if k not in
           {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"}}
    env["GIT_CEILING_DIRECTORIES"] = str(root.parent)
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["LC_ALL"] = "C"

    def apply(*options):
        return subprocess.run(
            [git, "-c", "core.autocrlf=false", "-c", "apply.ignoreWhitespace=false",
             "apply", "--whitespace=nowarn", *options, "-"],
            cwd=root, env=env, input=patch, capture_output=True,
        )

    print(f"Fizgig 目录：{root}")
    action = args.action
    if action is None:
        print("请先关闭 Fizgig，再应用或还原补丁。\n  1. 应用汉化\n  2. 还原英文\n  3. 查看状态")
        try:
            action = {"1": "apply", "2": "restore", "3": "status"}.get(input("请选择（回车退出）：").strip())
        except (EOFError, KeyboardInterrupt):
            action = None
        if action is None:
            return 0

    try:
        forward = apply("--check")
        reverse = apply("--check", "--reverse")
        if reverse.returncode == 0:
            if action != "restore":
                print("已应用汉化。")
                return 0
            options = ("--reverse",)
            done = "已还原英文界面。"
        elif forward.returncode == 0:
            if action != "apply":
                print("当前未应用汉化，可以使用此补丁。")
                return 0
            options = ()
            done = "已应用简体中文补丁。"
        else:
            print("当前文件与补丁不兼容，未修改任何文件。"
                  "\n若曾应用旧版汉化，请先用旧补丁包还原；否则请检查 Fizgig 版本或手动改动。")
            failure = reverse if action == "restore" else forward
            if failure.stderr:
                diagnostic = failure.stderr.decode("utf-8", errors="replace").strip()
                locations = reverse_parts if action == "restore" else parts
                matched = {locations.get((path, int(line)))
                           for path, line in re.findall(r"patch failed: ([^\n]+):(\d+)", diagnostic)}
                blocked = sorted(matched - {None})
                if blocked:
                    print("冲突分件：" + "、".join(blocked))
                print(f"Git 诊断：\n{diagnostic}")
            return 1
        result = apply(*options)
    except OSError as exc:
        print(f"无法运行 Git：{exc}")
        return 1
    if result.returncode:
        print("操作未完成。请关闭 Fizgig，检查目录是否可写，再查看补丁状态。")
        if result.stderr:
            print(f"Git 诊断：\n{result.stderr.decode('utf-8', errors='replace').strip()}")
        return 1
    print(f"{done} 重新启动 Fizgig 即可生效。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

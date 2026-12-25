#!/usr/bin/env python3
"""Split a translation diff by UI section, or assemble its sections for git apply."""

import argparse
from collections import defaultdict
from pathlib import Path
import re
import subprocess


PATCHES = Path(__file__).resolve().parent / "patches"
STATIC = "src/fizgig/web/static/"
APP = STATIC + "app.js"
HTML = STATIC + "index.html"
LOCALE = STATIC + "schema_cn.js"
WHOLE_FILES = {
    "src/fizgig/web/server.py": "00-language-runtime",
    LOCALE: "01-translation-catalog",
    STATIC + "deck_editor.js": "52-hardware-controls",
    STATIC + "deck.html": "52-hardware-controls",
    STATIC + "deck.js": "52-hardware-controls",
    STATIC + "style.css": "02-shared-shell-styles",
    STATIC + "manifest.webmanifest": "02-shared-shell-styles",
}

# Each anchor starts the named part in the English source, independent of line numbers.
# A hunk stays intact and goes to the section containing its first changed line.
APP_SECTIONS = (
    ("// ---- the generated forms", "20-training-forms-and-samples"),
    ("// ---- Preferences", "50-preferences-and-model-files"),
    ("// ---- saved state", "21-run-launch-and-resume"),
    ("// ---- the workbench's render choice", "40-studio-setup-and-queue"),
    ("// ---- moving a run to another computer", "21-run-launch-and-resume"),
    ("// ---- a prompt slider's live prompts", "23-active-training-run"),
    ("const currentRunName =", "24-preview-gallery-and-likeness"),
    ("// ---- the job the tabs show", "25-job-queue-and-drafts"),
    ("// ---- likeness to the subject", "24-preview-gallery-and-likeness"),
    ("// ---- Start tab: the News card", "10-start-news-and-uploads"),
    ("// ---- Runs & outputs", "22-run-history-and-metrics"),
    ("// ---- LoRA Royale", "44-lora-royale"),
    ("// ---- Profiler", "45-profiler-extract-metadata"),
    ("// ---- the loss graph", "22-run-history-and-metrics"),
    ("// ---- Download your outputs", "46-output-downloads"),
    ("// ---- Image Prep tab", "30-image-prep-and-masks"),
    ("// ---- Repair Studio", "40-studio-setup-and-queue"),
    ("// ---- ACE-Step: Prompt B", "41-studio-audio-and-mixing"),
    ("// ---- Save / Load Setup", "42-studio-lora-blocks-and-presets"),
    ("// ---- rendering ----", "43-studio-render-and-upscale"),
    ("// ---- Captions tab", "31-captions-editor"),
    ("// ---- RefMod Toolkit", "47-refmod-toolkit"),
    ("// ---- file picker", "32-viewer-and-file-picker"),
    ("// ---- Open on your phone", "02-shared-shell-styles"),
    ("// ---- Pods: rented GPUs", "51-pods-and-helpers"),
    ("// ---- About: the version", "02-shared-shell-styles"),
    ("// a dropped / chosen folder", "10-start-news-and-uploads"),
    ("// ---- caption boxes sized to their caption", "31-captions-editor"),
    ("// ---- the picture viewer", "32-viewer-and-file-picker"),
    ("function wire() {", "02-shared-shell-styles"),
)
HTML_SECTIONS = (
    ('<section id="tab-start"', "10-start-news-and-uploads"),
    ('<section id="tab-prep"', "30-image-prep-and-masks"),
    ('<section id="tab-captions"', "31-captions-editor"),
    ('<section id="tab-samples"', "20-training-forms-and-samples"),
    ('<section id="tab-training"', "23-active-training-run"),
    ('<section id="tab-studio"', "40-studio-setup-and-queue"),
    ('<div id="stMixRows"', "41-studio-audio-and-mixing"),
    ('<div id="stVideoRows"', "43-studio-render-and-upscale"),
    ('<div class="section-card" id="stProfile"', "40-studio-setup-and-queue"),
    ('<div class="card-title">Output <button', "43-studio-render-and-upscale"),
    ('<div class="section-card st-needs-lora" id="stMasters"', "42-studio-lora-blocks-and-presets"),
    ('<section id="tab-profiler"', "45-profiler-extract-metadata"),
    ('<section id="tab-royale"', "44-lora-royale"),
    ('<section id="tab-refmod"', "47-refmod-toolkit"),
    ('<section id="tab-extract"', "45-profiler-extract-metadata"),
    ('<section id="tab-metadata"', "45-profiler-extract-metadata"),
    ('<section id="tab-outputs"', "46-output-downloads"),
    ('<section id="tab-pods"', "51-pods-and-helpers"),
    ('<section id="tab-helpers"', "51-pods-and-helpers"),
    ('<section id="tab-prefs"', "50-preferences-and-model-files"),
    ('<div class="modal-backdrop" id="rvModal"', "24-preview-gallery-and-likeness"),
    ('<div class="modal-backdrop" id="pickerModal"', "32-viewer-and-file-picker"),
    ('<div class="modal-backdrop" id="startupModal"', "02-shared-shell-styles"),
    ('<div class="modal-backdrop" id="stqModal"', "40-studio-setup-and-queue"),
    ('<div class="modal-backdrop" id="aboutModal"', "02-shared-shell-styles"),
    ('<div class="lightbox" id="lightbox"', "32-viewer-and-file-picker"),
    ('<script src="/qrcode.js"', "00-language-runtime"),
)
SECTIONS = {APP: APP_SECTIONS, HTML: HTML_SECTIONS}
TARGETS = tuple(sorted(WHOLE_FILES.keys() | SECTIONS.keys()))
FILE = re.compile(rb"diff --git a/([a-zA-Z0-9_.\-/]+) b/\1\n")
HUNK = re.compile(rb"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
NAME = re.compile(r"[0-9]{2}-[a-z0-9-]+\.patch")


def diff_blocks(data, label):
    """Yield Git file headers and whole unified hunks without parsing any UI text."""
    blocks = re.split(rb"(?m)(?=^diff --git )", data.replace(b"\r\n", b"\n"))
    if blocks[0] or len(blocks) < 2 or not data.endswith(b"\n"):
        raise ValueError(f"{label}：缺少完整的 Git 补丁")
    for block in blocks[1:]:
        header, *hunks = re.split(rb"(?m)(?=^@@ )", block)
        match = FILE.match(header)
        if not match or not hunks or not all(HUNK.match(h) for h in hunks):
            raise ValueError(f"{label}：文件头或补丁段无效")
        path = match[1].decode("ascii")
        if path not in TARGETS:
            raise ValueError(f"{label}：未知的目标文件 {path}")
        yield path, header, hunks


def assemble(directory):
    """Reunite each file's hunks in source order; one git apply checks/writes all parts."""
    names = (directory / "series").read_text(encoding="ascii").splitlines()
    if not names or len(names) != len(set(names)) or not all(NAME.fullmatch(n) for n in names):
        raise ValueError("patches/series：补丁名无效或重复")
    unlisted = {p.name for p in directory.glob("*.patch")} - set(names)
    if unlisted:
        raise ValueError(f"patches/series 未列出：{', '.join(sorted(unlisted))}")
    headers = {}
    contents = defaultdict(list)
    locations, reverse_locations = {}, {}
    for name in names:
        for path, header, hunks in diff_blocks((directory / name).read_bytes(), name):
            if headers.setdefault(path, header) != header:
                raise ValueError(f"{name}：{path} 的文件头与其他分件不一致，请重新导出")
            for hunk in hunks:
                old, old_n, new, new_n = HUNK.match(hunk).groups()
                coords = (int(old), int(old_n or b"1"), int(new), int(new_n or b"1"))
                contents[path].append((coords, hunk, name))
                locations[(path, int(old))] = name
                reverse_locations[(path, int(new))] = name
    patch = []
    for path, items in sorted(contents.items()):
        patch.append(headers[path])
        old_end = new_end = -1
        for (old, old_n, new, new_n), hunk, name in sorted(items, key=lambda item: item[0]):
            # Empty ranges mean insert after the named line (including line 0).
            old_at, new_at = old + (not old_n), new + (not new_n)
            if old_at < old_end or new_at < new_end:
                raise ValueError(f"{name}：{path}:{old} 的补丁段重叠，请重新导出")
            old_end, new_end = old_at + old_n, new_at + new_n
            patch.append(hunk)
    return b"".join(patch), locations, reverse_locations


def first_edit(hunk):
    line = int(HUNK.match(hunk)[1])
    for part in hunk.split(b"\n")[1:]:
        if part.startswith((b"-", b"+")):
            return line
        line += part.startswith(b" ")
    raise ValueError("没有改动行的补丁段")


def export(repo, directory):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args])

    # Keep HTML hunks inside the tab or dialog they change, even near adjacent sections.
    diff = b"".join(git("diff", "--no-ext-diff", "--no-textconv", "--no-color", "--default-prefix",
                        "--no-renames", "--inter-hunk-context=0", "--unified=1" if path == HTML else "--unified=3", "--", path)
                    for path in TARGETS)
    parts = defaultdict(dict)
    for path, header, hunks in diff_blocks(diff, "git diff"):
        boundaries = [(0, WHOLE_FILES.get(path, "02-shared-shell-styles"))]
        if path in SECTIONS:
            lines = git("show", f":{path}").decode("utf-8").split("\n")
            for anchor, name in SECTIONS[path]:
                matches = [n for n, line in enumerate(lines, 1) if line.lstrip().startswith(anchor)]
                if len(matches) != 1:
                    raise ValueError(f"{path}：无法唯一定位 {anchor}，请更新 patch_series.py 的分段标记")
                boundaries.append((matches[0], name))
            if boundaries != sorted(boundaries):
                raise ValueError(f"{path}：分段标记的顺序已改变")
        for hunk in hunks:
            line = first_edit(hunk)
            owner = next(name for n, name in reversed(boundaries) if n <= line)
            parts[owner + ".patch"].setdefault(path, [header]).append(hunk)
    directory.mkdir(parents=True, exist_ok=True)
    stale = {p.name for p in directory.glob("*.patch")} - parts.keys()
    if stale:
        raise ValueError(f"请先移走已不再使用的分件：{', '.join(sorted(stale))}")
    for name, files in sorted(parts.items()):
        (directory / name).write_bytes(b"".join(b"".join(lines) for lines in files.values()))
    (directory / "series").write_bytes(("\n".join(sorted(parts)) + "\n").encode("ascii"))
    if assemble(directory)[0] != diff:
        raise ValueError("分件重新组装后与原始 git diff 不同")
    return len(parts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="从维护副本导出按界面功能分段的汉化补丁")
    parser.add_argument("--repo", type=Path, required=True, help="已编辑译文、未暂存改动的 Fizgig 副本")
    parser.add_argument("--output", type=Path, default=PATCHES, help="输出目录（默认是本包的 patches）")
    args = parser.parse_args()
    try:
        print(f"已导出 {export(args.repo, args.output)} 个补丁：{args.output}")
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"导出失败：{exc}\n")


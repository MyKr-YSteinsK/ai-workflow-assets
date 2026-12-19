"""Preview this repository's Codex assets. No writes without --apply."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import tempfile

SOURCE = Path(__file__).resolve().parents[1]


def desired_files():
    voice = SOURCE / "GPT自定义信息/GPT网页版-ChatGPT 自定义指令.txt"
    work = SOURCE / "Codex全局AGENTS/AGENTS.md"
    text = "# 沟通偏好\n\n" + voice.read_text("utf-8").strip()
    text += "\n\n" + work.read_text("utf-8").strip() + "\n"
    yield Path("AGENTS.md"), text.encode("utf-8")
    for entry in sorted((SOURCE / "skills").glob("*/SKILL.md")):
        for file in sorted(entry.parent.rglob("*")):
            if file.is_file() and file.suffix in (".md", ".py", ".yaml"):
                relative = file.relative_to(SOURCE)
                if any(part.startswith(".") for part in relative.parts):
                    continue
                if SOURCE not in file.resolve().parents:
                    raise ValueError(f"技能源指向仓库外，跳过同步 {relative}")
                yield relative, file.read_bytes()


def preview(codex, agents):
    changes = []
    for name, content in desired_files():
        root = codex if name == Path("AGENTS.md") else agents
        target = root / name
        # Reject redirected children even if the link currently has no destination.
        if target.resolve() != target or target.is_symlink():
            raise ValueError(f"目标经过链接，请手工检查 {target}")
        before = target.read_bytes() if target.exists() else None
        if before == content:
            continue
        print("新增" if before is None else "替换", target)
        changes.append((name, target, before, content))
    return changes


def apply_changes(changes, codex):
    backup = codex / "workflow-backups" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    if any(before is not None for _, _, before, _ in changes):
        if backup.resolve() != backup:
            raise ValueError(f"备份路径经过链接，请手工检查 {backup}")
        backup.mkdir(parents=True, exist_ok=False)
        print("替换前备份", backup)
        for name, _, before, _ in changes:
            if before is not None:
                copy = backup / name
                copy.parent.mkdir(parents=True, exist_ok=True)
                copy.write_bytes(before)
    for _, target, before, content in changes:
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as stream:
            staging = Path(stream.name)
            stream.write(content)
        try:
            if target.resolve() != target or (target.read_bytes() if target.exists() else None) != before:
                raise ValueError(f"预览后文件发生变化，已停止 {target}")
            staging.replace(target)
            if target.read_bytes() != content:
                raise ValueError(f"写入校验失败 {target}")
        finally:
            staging.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="写入预览列出的文件")
    parser.add_argument("--replace", action="store_true", help="允许备份并整份覆盖已有同名文件")
    args = parser.parse_args()
    codex = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser().resolve()
    agents = (Path.home() / ".agents").resolve()
    if (codex / "AGENTS.override.md").exists():
        print("注意，当前存在 AGENTS.override.md，请核实实际生效的全局指令。")
    changes = preview(codex, agents)
    if not changes:
        print("所列源文件与本机一致。")
    elif not args.apply:
        print(f"仅预览，共 {len(changes)} 个文件，本机未修改。")
    elif not args.replace and any(before is not None for _, _, before, _ in changes):
        parser.error("存在同名文件。请先核对本机改动，确认可整体替换时使用 --apply --replace。")
    else:
        apply_changes(changes, codex)
        print(f"已逐个写入并核对 {len(changes)} 个文件。新会话中检查加载情况。")


if __name__ == "__main__":
    main()

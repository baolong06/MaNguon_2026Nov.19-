#!/usr/bin/env python3
"""Hook P0B. guard: chặn sửa dữ liệu thô/tài liệu/runlog, hỏi trước khi sửa p0base.
test: sau khi sửa .py trong code_B thì chạy bộ kiểm thử toy20; trượt thì báo lại cho Claude."""
import json, os, subprocess, sys

ROOT = os.environ.get("CLAUDE_PROJECT_DIR", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CODE = os.path.join(ROOT, "P0B_MaNguon", "code_B")
PY = os.path.join(CODE, ".venv", "bin", "python")


def rel(p):
    return os.path.relpath(os.path.abspath(os.path.join(ROOT, p)), ROOT).replace(os.sep, "/")


def guard(path):
    r = rel(path)
    name = os.path.basename(r)
    deny = None
    if r.startswith("data_raw/") and r != "data_raw/README.md":
        deny = "data_raw/ là dữ liệu thô có sha256 — không sửa (D02)."
    elif r.startswith("doc/"):
        deny = "doc/ là tài liệu gốc — chỉ đọc."
    elif "/runs/" in r and name.startswith("run_") and name.endswith(".json") and os.path.exists(os.path.join(ROOT, r)):
        deny = "runlog đã ghi là bất biến (D27) — chạy lại thay vì sửa."
    if deny:
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": deny}}
    if r.startswith("P0B_MaNguon/code_B/p0base/"):
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask",
                "permissionDecisionReason": "p0base là gói chung (D30): sửa phải nâng phiên bản và ghi Nhật ký DECISIONS."}}
    return None


def test(path):
    r = rel(path)
    if not (r.startswith("P0B_MaNguon/code_B/") and r.endswith(".py")):
        return None
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([PY, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests/test_toy20_b.py"],
                       cwd=CODE, env=env, capture_output=True, text=True, timeout=120)
    if p.returncode != 0:
        tail = "\n".join((p.stdout + p.stderr).strip().splitlines()[-25:])
        return {"decision": "block", "reason": "Kiểm thử toy20 TRƯỢT sau khi sửa " + r + ":\n" + tail}
    return None


if __name__ == "__main__":
    data = json.load(sys.stdin)
    path = (data.get("tool_input") or {}).get("file_path") or (data.get("tool_input") or {}).get("notebook_path")
    if path:
        out = guard(path) if sys.argv[1] == "guard" else test(path)
        if out:
            print(json.dumps(out, ensure_ascii=False))

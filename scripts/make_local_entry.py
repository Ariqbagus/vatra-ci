#!/usr/bin/env python3
"""Builds a local-run entry from the harness source checkout.

Usage: make_local_entry.py <source_dir> <dest_dir> <model_name>

Copies the harness into <dest_dir> and rewrites its submission.yaml for a
local run against an OpenAI-compatible endpoint: the entry name becomes
vatra-local, model_api becomes openai-compatible/<model_name>, and a
placeholder https model_base_url is added (the real URL is passed to the
evaluator with --model-base-url at run time). The source checkout is
never modified.
"""

import os
import shutil
import sys

SKIP = {".git", "__pycache__", "artifacts"}


def rewrite_yaml(text: str, model: str) -> str:
    out = []
    for line in text.splitlines():
        if line.startswith("name:"):
            out.append("name: vatra-local")
        elif line.startswith("model_api:"):
            out.append(f"model_api: openai-compatible/{model}")
            out.append("model_base_url: https://example.org/v1")
        elif line.startswith("model_base_url:"):
            continue
        else:
            out.append(line)
    return "\n".join(out) + "\n"


def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    src, dst, model = sys.argv[1], sys.argv[2], sys.argv[3]
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=lambda _d, names: [n for n in names if n in SKIP])
    yaml_path = os.path.join(dst, "submission.yaml")
    with open(yaml_path, encoding="utf-8") as fh:
        text = fh.read()
    with open(yaml_path, "w", encoding="utf-8") as fh:
        fh.write(rewrite_yaml(text, model))
    print(f"local entry written to {dst} for model {model}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

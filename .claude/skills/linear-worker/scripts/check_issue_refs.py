#!/usr/bin/env python3
"""Linear の Issue ID が GitHub 側に出ていないか検査する(config の `linear.show_issue_id` が false のとき)。

Linear のワークスペースと GitHub リポジトリの持ち主が別の場合(個人のチームで管理している作業を、
別の組織のリポジトリで行う等)、ブランチ名・コミット・PR に Issue ID や Issue の URL を書くと、
リポジトリを見られる全員に Linear 側の情報が出る。SKILL.md §2 手順 4〜5 の「出さない」を、
push と PR 作成の前に機械的に確かめるためのもの。

- 呼び出し元: linear-worker の一次ゲート(SKILL.md §4 手順 1)
- config(`.claude/orchestration.json`。旧 `.kiro/orchestration/config.json` も読む。外部ハーネスでは
  `--config` で渡す)の `linear.show_issue_id` が false でなければ対象外。何もせず成功する
- 見る場所: ブランチ名、`<base>..<head>` のコミットメッセージ、`<base>...<head>` で変更したファイルの名前と
  追加した行、`--title` と `--body-file`(PR のタイトルと本文)
- 見つけるもの: `--issue` で渡した Issue ID(大文字小文字と `-` `_` 空白の違いは無視する)と、
  Linear の URL(`linear.app/`)

標準ライブラリのみ使用。
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

# `python3 -I` ではスクリプトのディレクトリが sys.path に入らないので足してから読む
sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness_config import CONFIG_REL, LEGACY_CONFIG_REL, resolve_config_path  # noqa: E402

ISSUE_ID = re.compile(r"[A-Za-z][A-Za-z0-9]*-[0-9]+")
LINEAR_URL = re.compile(r"linear\.app/", re.I)


def hides_issue_id(config: Path) -> bool:
    """config が Issue ID を出さない設定か。config が無い・キーが無いリポジトリは出してよい(既定 true)。"""
    if not config.is_file():
        return False
    cfg = json.loads(config.read_text(encoding="utf-8"))
    if not isinstance(cfg, dict):
        raise ValueError(f"{config} の最上位が JSON オブジェクトではない")
    linear = cfg.get("linear")
    return isinstance(linear, dict) and linear.get("show_issue_id") is False


def issue_pattern(issue: str) -> re.Pattern[str]:
    """`HID-12` を、`hid-12` `HID_12` `HID 12` `HID12` にも当たり、`HID-123` `XHID-12` には当たらない形にする。"""
    key, number = issue.rsplit("-", 1)
    return re.compile(rf"(?<![A-Za-z0-9]){re.escape(key)}[-_ ]?{number}(?![0-9])", re.I)


def find(text: str, patterns: list[tuple[str, re.Pattern[str]]]) -> list[str]:
    return [name for name, pattern in patterns if pattern.search(text)]


def git(*args: str) -> str:
    # 差分にはバイナリや別の文字コードのファイルも入るので、読めないバイトは置き換える
    r = subprocess.run(["git", *args], check=True, capture_output=True)
    return r.stdout.decode("utf-8", "replace")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help=f"設定ファイル(既定: {CONFIG_REL}、無ければ旧 {LEGACY_CONFIG_REL})")
    ap.add_argument("--issue", action="append", default=[], help="作業中の Issue ID(例: HID-12)。複数指定可")
    ap.add_argument("--base", required=True, help="比較元(origin/<default_branch>)")
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--head-ref", default="", help="ブランチ名(省略時は現在のブランチ)")
    ap.add_argument("--title", default="", help="PR のタイトル")
    ap.add_argument("--body-file", help="PR の本文を書いたファイル")
    a = ap.parse_args(argv)
    if not a.config:
        a.config = str(resolve_config_path())

    try:
        if not hides_issue_id(Path(a.config)):
            print("::notice::linear.show_issue_id が false でないため、Issue ID の検査は対象外")
            return 0
    except (ValueError, json.JSONDecodeError) as e:
        print(f"::error::{e}")
        return 1
    bad = [i for i in a.issue if not ISSUE_ID.fullmatch(i)]
    if bad:
        print(f"::error::--issue の形式が不正: {', '.join(bad)}(例: HID-12)")
        return 2
    patterns = [(i.upper(), issue_pattern(i)) for i in a.issue] + [("Linear の URL", LINEAR_URL)]

    hits: list[str] = []

    def check(where: str, text: str) -> None:
        for name in find(text, patterns):
            hits.append(f"{where}: {name}")

    try:
        check("ブランチ名", a.head_ref or git("rev-parse", "--abbrev-ref", a.head).strip())
        for entry in git("log", "--format=%h%x1f%B%x1e", f"{a.base}..{a.head}").split("\x1e"):
            sha, _, message = entry.strip().partition("\x1f")
            if sha:
                check(f"コミット {sha} のメッセージ", message)
        for path in git("diff", "--name-only", "--no-renames", f"{a.base}...{a.head}").splitlines():
            check(f"ファイル名 {path}", path)
        path = ""
        for line in git("diff", "--unified=0", "--no-color", "--no-renames", f"{a.base}...{a.head}").splitlines():
            if line.startswith("+++ "):
                path = line[6:] if line.startswith("+++ b/") else line[4:]
            elif line.startswith("+"):
                check(f"{path} に追加した行", line[1:])
    except subprocess.CalledProcessError as e:
        print(f"::error::git に失敗: {e.stderr.decode('utf-8', 'replace').strip()}")
        return 1
    check("PR のタイトル", a.title)
    if a.body_file:
        try:
            check("PR の本文", Path(a.body_file).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as e:
            print(f"::error::{a.body_file} を読めない: {e}")
            return 1

    if not hits:
        return 0
    for hit in dict.fromkeys(hits):
        print(f"::error::{hit}")
    print(
        "このリポジトリは Linear の Issue ID を GitHub 側に出しません(config の linear.show_issue_id が false)。"
        "該当箇所から Issue ID と Linear の URL を除いてください。push 済みのコミットメッセージやブランチ名に"
        "入れてしまった場合は、force-push で消さず、人間へ報告してください(.claude/skills/linear-worker/SKILL.md §2)。"
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())

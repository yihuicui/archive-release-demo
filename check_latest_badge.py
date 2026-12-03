"""Verify the visible latest-archive label in both builds of the real ledger."""
import json
import os
import tempfile
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

import release


class BadgeReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.row = None
        self.label = None
        self.badges = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "tr":
            self.row = attrs.get("data-record")
        if tag == "span" and "latest-badge" in attrs.get("class", "").split():
            self.label = []

    def handle_data(self, value):
        if self.label is not None:
            self.label.append(value)

    def handle_endtag(self, tag):
        if tag == "span" and self.label is not None:
            self.badges.append((self.row, "".join(self.label).strip()))
            self.label = None
        if tag == "tr":
            self.row = None


def check():
    records = json.loads((release.ROOT / "records.json").read_text(encoding="utf-8"))
    titles = {row["id"]: row["title"] for row in records}
    # Resolve a same-day tie by record ID, as in the archive's date sort.
    latest_date = max(date.fromisoformat(row["archived"]) for row in records)
    newest = min(row["id"] for row in records if date.fromisoformat(row["archived"]) == latest_date)
    expected = [(newest, "最新归档")]
    rows = []
    passed = True
    with tempfile.TemporaryDirectory() as tmp:
        for policy in (release.RECENT, release.CHAPTER):
            output = Path(tmp) / policy
            release.make_site(policy=policy, output_dir=output)
            parsed = BadgeReader()
            parsed.feed((output / "index.html").read_text(encoding="utf-8"))
            parsed.close()
            actual = "、".join(titles.get(key, "未识别的材料") for key, _ in parsed.badges) or "无标签"
            ok = parsed.badges == expected
            result = "通过" if ok else "失败"
            message = f"{policy}，预期标记《{titles[newest]}》，实际标记《{actual}》。"
            print(f"{result}  {message}", flush=True)
            if not ok and os.getenv("GITHUB_ACTIONS"):
                print(f"::error title=最新归档标签检查失败::{message}", flush=True)
            rows.append(f"| {policy} | {titles[newest]} | {actual} | {result} |")
            passed = passed and ok
    if path := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(path, "a", encoding="utf-8") as summary:
            summary.write("\n### 最新归档标签\n\n| 排序方式 | 应标记 | 页面实际标记 | 结果 |\n|---|---|---|---|\n")
            summary.write("\n".join(rows) + "\n")
    return passed


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)

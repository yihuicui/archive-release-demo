"""Test the archive order, build the static site and check the published bytes."""
import argparse
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import time
from datetime import date
from pathlib import Path
from string import Template
from urllib.error import URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
CHAPTER = "按章节"
RECENT = "最新归档优先"
EXPECTED = {
    CHAPTER: ["year-plan", "study-notes", "november-meeting"],
    RECENT: ["november-meeting", "study-notes", "year-plan"],
}

def ordered(records, policy):
    if policy == CHAPTER:
        return sorted(records, key=lambda row: (row["section"], row["id"]))
    if policy == RECENT:
        return sorted(records, key=lambda row: (-date.fromisoformat(row["archived"]).toordinal(), row["id"]))
    raise ValueError(f"无法识别的排序方式 {policy!r}")

def make_site(policy=None, output_dir=None):
    records = json.loads((ROOT / "records.json").read_text(encoding="utf-8"))
    if policy is None:
        policy = (ROOT / "排序.txt").read_text(encoding="utf-8-sig").strip()
    for mode, expected in EXPECTED.items():
        actual = [row["id"] for row in ordered(records, mode)]
        if actual != expected:
            raise ValueError(f"{mode} 的行顺序或材料数量与演示用例不符")
    displayed = ordered(records, policy)
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if not re.fullmatch(r"[0-9a-f]{40,64}", revision):
        raise ValueError("缺少有效的 Git 版本")
    by_archive_date = ordered(records, RECENT)
    latest_id = by_archive_date[0]["id"] if by_archive_date else None
    tr = []
    for item in displayed:
        title = html.escape(item["title"])
        if item["id"] == latest_id:
            title += ' <span class="latest-badge">最新归档</span>'
        when = date.fromisoformat(item["archived"]).isoformat()
        tr.append(f'      <tr data-record="{html.escape(item["id"], quote=True)}"><td>第 {int(item["section"])} 章</td><td class="title">{title}</td><td><time datetime="{when}">{when}</time></td></tr>')
    page = Template((ROOT / "index.template.html").read_text(encoding="utf-8")).substitute(
        rows="\n".join(tr), count=len(displayed), abbrev=revision[:7],
        chapter_attr='aria-sort="ascending"' if policy == CHAPTER else "",
        date_attr='aria-sort="descending"' if policy == RECENT else "",
        chapter_arrow=" ↑" if policy == CHAPTER else "", date_arrow=" ↓" if policy == RECENT else "",
    ).encode("utf-8")
    out = ROOT / "site" if output_dir is None else output_dir
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_bytes(page)
    digest = hashlib.sha256(page).hexdigest()
    message = f"{policy}，共 {len(displayed)} 份材料，第一份为《{displayed[0]['title']}》"
    print(message, flush=True)
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as outvars:
            outvars.write(f"page_sha={digest}\nrevision={revision}\n")
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
            summary.write(f"{message}。提交版本 `{revision[:7]}`。\n")

def verify_site():
    origin = os.environ["PUBLISHED_URL"]
    parsed = urlsplit(origin)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("需要有效的已发布站点网址")
    expected = os.environ["EXPECTED_SHA"]
    if not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError("缺少构建产物的校验值")
    address = urljoin(origin.rstrip("/") + "/", "index.html")
    for attempt in range(24):
        probe = f"{address}?release={expected[:16]}&check={attempt}"
        try:
            with urlopen(Request(probe, headers={"Cache-Control": "no-cache"}), timeout=8) as res:
                if hashlib.sha256(res.read()).hexdigest() == expected:
                    print("线上页面与本次通过测试的文件完全一致。")
                    if os.getenv("GITHUB_STEP_SUMMARY"):
                        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
                            summary.write(f"[打开已验证的台账]({probe})\n")
                    return
        except (URLError, TimeoutError) as error:
            print(f"等待网页可用，{type(error).__name__}", flush=True)
        if attempt < 23:
            time.sleep(4)
    raise RuntimeError("尚未读到本次发布的页面，请检查 Pages 部署。")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["build", "verify"])
    args = parser.parse_args()
    if args.command == "build":
        make_site()
    else:
        verify_site()

#!/usr/bin/env python3
"""核对日文术语的官方简体中文名（dragon-quest.org + dragonquest.fandom.com）。

日文名 -> 英文名：在 Fandom 搜索日文名，抓取候选词条并要求
|japanese = 字段与日文名完全一致，得到英文条目名。
英文名 -> 简体名：在 dragon-quest.org 读取同名条目 wikitext，
从 {{OtherLanguages}} 提取 |zh-cn= 与 |zh-cn-meaning=。
若 dragon-quest.org 缺该条目，退而采用 Fandom 词条的 |Chinese 字段
（状态记为 fandom-chinese，证据强度低于 dragon-quest.org 记录）。

读取 translation/terms_seed.tsv（类别<TAB>日文名），输出：
- translation/glossary_official.tsv  术语库
- reports/dqwiki_terms.json          核对证据（条目、URL、状态、字段原文）

wikitext 缓存在 references/dqwiki_cache/ 与 references/fandom_cache/。
dragon-quest.org 的简体中文字段记录官方简中本地化用名；未匹配条目
不代表没有官方译名，需另行核实。
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED = ROOT / "translation" / "terms_seed.tsv"
OUT_TSV = ROOT / "translation" / "glossary_official.tsv"
OUT_JSON = ROOT / "reports" / "dqwiki_terms.json"
DQWIKI_CACHE = ROOT / "references" / "dqwiki_cache"
FANDOM_CACHE = ROOT / "references" / "fandom_cache"
DQWIKI_API = "https://dragon-quest.org/w/api.php"
FANDOM_API = "https://dragonquest.fandom.com/api.php"
DQWIKI_UA = "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"
DELAY = 1.0


def api_get(api: str, params: dict, ua: str | None = None) -> dict:
    url = api + "?" + urllib.parse.urlencode(dict(params, format="json"))
    headers = {"User-Agent": ua} if ua else {}
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def dqwiki_search(en: str) -> list[str]:
    data = api_get(DQWIKI_API, {
        "action": "query", "list": "search", "srsearch": en, "srlimit": "8"},
        ua=DQWIKI_UA)
    return [hit["title"] for hit in data.get("query", {}).get("search", [])]


def dqwiki_zh(text: str, ja_forms: list[str]) -> tuple[str, str | None, str] | None:
    """任一 ja 形式匹配 kanji/japanese 字段时返回 (zh, meaning, 匹配形式)；
    匹配但无 zh-cn 字段返回 ("", None, 形式)；完全不匹配返回 None。"""
    for ja in ja_forms:
        for name in ("kanji", "japanese"):
            if re.search(r"\|\s*" + name + r"\s*=\s*" + re.escape(ja) +
                         r"\s*(?:\n|\|)", text):
                zh_field = field(text, "zh-cn")
                if not zh_field:
                    return ("", None, ja)
                return (clean_name(zh_field), field(text, "zh-cn-meaning"), ja)
    return None


def fandom_search(ja: str) -> list[str]:
    data = api_get(FANDOM_API, {
        "action": "query", "list": "search", "srsearch": ja, "srlimit": "20"},
        ua=DQWIKI_UA)
    titles = [hit["title"] for hit in data.get("query", {}).get("search", [])]
    # 本体词条名通常比列表页短，短标题优先
    return sorted(titles, key=len)


def cached_wikitext(cache_dir: Path, api: str, title: str,
                    ua: str | None = None) -> str | None:
    cache_dir.mkdir(exist_ok=True)
    cache_file = cache_dir / (urllib.parse.quote(title, safe="") + ".json")
    if cache_file.exists():
        return json.loads(cache_file.read_text(encoding="utf-8"))["wikitext"], True
    try:
        data = api_get(api, {"action": "parse", "page": title,
                             "prop": "wikitext"}, ua=ua)
    except Exception:
        return None, False
    text = data.get("parse", {}).get("wikitext", {}).get("*")
    if text is None:
        return None, False
    cache_file.write_text(json.dumps({"title": title, "wikitext": text},
                                     ensure_ascii=False, indent=1),
                          encoding="utf-8")
    return text, False


def clean_name(value: str) -> str:
    value = re.sub(r"\{\{tt\|([^|}]*)\|[^}]*\}\}", r"\1", value)
    value = re.sub(r"\{\{[^}]*\}\}", "", value)
    value = value.split("<br>")[0]          # 多版本写法取第一种
    value = re.sub(r"\|[^=]*=$", "", value)  # 模板残片如 |Korean =
    value = value.rstrip("} ").strip()
    value = re.sub(r"\s*\([^)]*\)$", "", value)  # 尾部括号标注
    value = value.split(",")[0]
    return value.strip().strip("''").strip()


def field(text: str, name: str) -> str | None:
    m = re.search(r"\|\s*" + re.escape(name) + r"\s*=\s*(.+)", text)
    return m.group(1).strip() if m else None


def main() -> int:
    rows = []
    for line in SEED.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        category, ja = parts[0], parts[1]
        hint = parts[2] if len(parts) > 2 else ""
        rec = {"category": category, "ja": ja, "page": None, "zh": None,
               "meaning": None, "fandom_page": None, "fandom_zh": None,
               "status": "not-found"}

        ja_forms = [ja] + (parts[3].split(",") if len(parts) > 3 else [])

        def try_dqwiki(title: str, depth: int = 0) -> bool:
            text, hit = cached_wikitext(DQWIKI_CACHE, DQWIKI_API, title,
                                        ua=DQWIKI_UA)
            if not hit:
                time.sleep(DELAY)
            if text is None:
                return False
            redir = re.match(r"#REDIRECT\s*\[\[([^\]]+)\]\]", text)
            if redir and depth < 2:
                return try_dqwiki(redir.group(1).strip(), depth + 1)
            got = dqwiki_zh(text, ja_forms)
            if got is None:
                return False
            rec["page"] = title
            rec["matched_ja"] = got[2]
            if got[0]:
                rec["zh"], rec["meaning"] = got[0], got[1]
                rec["status"] = "verified" if got[2] == ja else "verified-alt-spelling"
            else:
                rec["status"] = "dqwiki-no-zh-cn"
            return True

        # 1. 英文名提示：直接查 dragon-quest.org，再用英文搜索
        if hint:
            if not try_dqwiki(hint):
                try:
                    for title in dqwiki_search(hint):
                        if try_dqwiki(title):
                            break
                except Exception:
                    pass

        # 2. Fandom 日文搜索 -> 英文条目名 -> dragon-quest.org
        if rec["status"] in ("not-found",):
            try:
                titles = fandom_search(ja)
            except Exception as exc:
                rec["status"] = f"search-error:{exc}"
                titles = []
            ja_field = re.compile(r"\|\s*japanese\s*=\s*" + re.escape(ja) +
                                  r"\s*(?:\n|\|)", re.I)
            for title in titles:
                text, hit = cached_wikitext(FANDOM_CACHE, FANDOM_API, title,
                                            ua=DQWIKI_UA)
                if not hit:
                    time.sleep(DELAY)
                if text is None or not ja_field.search(text):
                    continue
                rec["fandom_page"] = title
                zh_field = field(text, "Chinese")
                if zh_field:
                    zh = clean_name(zh_field)
                    if re.search(r"[一-鿿]", zh):
                        rec["fandom_zh"] = zh
                break
            if rec["fandom_page"] is None:
                rec["status"] = "no-fandom-kanji-match" if titles else "not-found"
            elif not try_dqwiki(rec["fandom_page"]):
                try:
                    for title in dqwiki_search(rec["fandom_page"]):
                        if try_dqwiki(title):
                            break
                except Exception:
                    pass
            if rec["status"] in ("not-found",) and rec["fandom_page"]:
                rec["status"] = "dqwiki-page-missing"
            if rec["status"] == "dqwiki-page-missing" and not rec["fandom_zh"]:
                rec["status"] = "no-zh-anywhere"
        if rec["status"] not in ("verified",) and rec["fandom_zh"]:
            rec["zh"] = rec["fandom_zh"]
            rec["status"] = "fandom-chinese"
        elif rec["status"] in ("not-found",) and hint:
            rec["status"] = "dqwiki-page-missing"
        rows.append(rec)
        time.sleep(DELAY)

    def url(r):
        if r["page"]:
            return ("https://dragon-quest.org/wiki/" +
                    urllib.parse.quote(r["page"].replace(" ", "_")))
        if r["fandom_page"]:
            return ("https://dragonquest.fandom.com/wiki/" +
                    urllib.parse.quote(r["fandom_page"].replace(" ", "_")))
        return ""

    OUT_TSV.write_text(
        "# 类别\t日文\t英文条目\t简体中文\t含义说明\t状态\t来源\n" + "".join(
            "{0}\t{1}\t{2}\t{3}\t{4}\t{5}\t{6}\n".format(
                r["category"], r["ja"], r["page"] or r["fandom_page"] or "",
                r["zh"] or "", (r["meaning"] or "").replace("\t", " "),
                r["status"], url(r))
            for r in rows),
        encoding="utf-8")
    OUT_JSON.write_text(json.dumps(rows, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    ok = sum(1 for r in rows if r["status"] == "verified")
    print(f"verified {ok}/{len(rows)}")
    for r in rows:
        if r["status"] != "verified":
            print(" ", r["status"], r["ja"], "->",
                  r["page"] or r["fandom_page"], r["zh"] or "")
    return 0


if __name__ == "__main__":
    sys.exit(main())

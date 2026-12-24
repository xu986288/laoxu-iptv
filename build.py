#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
频道表.txt  →  老徐专用.m3u
==========================

只做一件事：把「频道表.txt」翻译成播放器能读的 m3u。
推送到 GitHub 后由 .github/workflows/build.yml 自动执行，你只需要在网页上改 txt。

频道表.txt 的写法（一行一个台，不用写表头）：

    名字,地址
    名字,地址,分组
    名字,地址,分组,台标地址

- 分隔符：英文逗号 / 中文逗号 / Tab / 竖线 | 都行
- 以 # 开头的整行是说明，不会被生成
- 想插一行「分组标题」（播放器里那行点开是一堆台的标题）：地址写 #genre#
- 空行忽略；同一地址只保留第一个

只用标准库，不联网。
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = "频道表.txt"
OUT = "老徐专用.m3u"
OUT_COMPAT = "laoxu.m3u"          # 兼容版：英文文件名、不带分组标题行，给影视仓 / TVBox 这类 App 用
PLAYLIST_NAME = "老徐专用"
DEFAULT_GROUP = "未分组"

GENRE_MARKS = {"#genre#", "#genre", "genre", "#分组", "分组", "分组标题", "#分组标题"}
SEPS = ("\t", "|", "，", ",", "；", ";")
VALID_PREFIX = ("http://", "https://", "rtmp://", "rtsp://", "udp://", "rtp://", "mms://", "file://")


def read_text(path: str) -> str:
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def is_addr(text: str) -> bool:
    return text.strip().lower().startswith(VALID_PREFIX)


def is_genre(text: str) -> bool:
    return text.strip().lower() in GENRE_MARKS


def split_fields(line: str):
    """切「名字 + 地址 + 分组」：哪种分隔符能让第二段真的像个地址，就用哪种

    名字里常带空格、竖线、箭头（例：====== ➡️午夜 | 无用个_986288 ======），
    所以不能简单取「最先出现的分隔符」，得看切完第二段是不是地址。
    """
    for sep in SEPS:
        idx = line.find(sep)
        if idx <= 0:
            continue
        head = line[:idx].strip()
        rest = line[idx + len(sep):].strip()
        if head and (is_addr(rest) or is_genre(rest)):
            return [head] + [p.strip() for p in rest.split(sep)]
    # 兜底：没有一段像地址，就按第一个分隔符硬切，交给后面去报告
    for sep in SEPS:
        idx = line.find(sep)
        if idx > 0:
            return [p.strip() for p in line.split(sep)]
    return [line.strip()]


def parse(text: str):
    rows, skipped = [], []
    for no, rawline in enumerate(text.splitlines(), 1):
        line = rawline.strip().lstrip("\ufeff")
        if not line or line.startswith("#"):
            continue
        parts = split_fields(line)
        name = parts[0].strip()
        addr = parts[1].strip() if len(parts) > 1 else ""
        group = parts[2].strip() if len(parts) > 2 else ""
        logo = parts[3].strip() if len(parts) > 3 else ""

        if not name:
            continue
        if not addr:
            skipped.append((no, line, "只有名字，没有地址"))
            continue
        if addr.lower() in GENRE_MARKS:
            rows.append({"kind": "genre", "name": name, "addr": "", "group": "", "logo": "", "line": no})
            continue
        if not addr.lower().startswith(VALID_PREFIX):
            skipped.append((no, line, "地址不是 http/https/rtmp 这类可播放地址"))
            continue
        rows.append({"kind": "channel", "name": name, "addr": addr, "group": group, "logo": logo, "line": no})
    return rows, skipped


def build(rows) -> str:
    out = ["#EXTM3U", "#PLAYLIST:" + PLAYLIST_NAME]
    seen = set()
    for r in rows:
        if r["kind"] == "genre":
            out.append("%s,#genre#" % r["name"])
            continue
        if r["addr"] in seen:
            continue
        seen.add(r["addr"])
        attrs = ['tvg-name="%s"' % r["name"]]
        if r["logo"]:
            attrs.append('tvg-logo="%s"' % r["logo"])
        attrs.append('group-title="%s"' % (r["group"] or DEFAULT_GROUP))
        out.append("#EXTINF:-1 %s,%s" % (" ".join(attrs), r["name"]))
        out.append(r["addr"])
    return "\r\n".join(out) + "\r\n"


def build_compat(rows) -> str:
    """兼容版：最朴素的写法，只靠 group-title 分组，不放 #genre# 行、不放 #PLAYLIST

    影视仓 / TVBox 这类 App 解析 #genre# 行的时候容易把分组标题当成一个「没有地址的频道」，
    结果整份列表只出 1 个台。所以另存一份干净的给它们用。
    """
    out = ["#EXTM3U"]
    seen = set()
    for r in rows:
        if r["kind"] != "channel" or r["addr"] in seen:
            continue
        seen.add(r["addr"])
        attrs = ['tvg-name="%s"' % r["name"]]
        if r["logo"]:
            attrs.append('tvg-logo="%s"' % r["logo"])
        attrs.append('group-title="%s"' % (r["group"] or DEFAULT_GROUP))
        out.append("#EXTINF:-1 %s,%s" % (" ".join(attrs), r["name"]))
        out.append(r["addr"])
    return "\r\n".join(out) + "\r\n"


def main() -> int:
    table = os.path.join(HERE, TABLE)
    if not os.path.exists(table):
        print("找不到 %s，它应该和 build.py 放在一起。" % TABLE)
        return 1
    rows, skipped = parse(read_text(table))
    channels = [r for r in rows if r["kind"] == "channel"]
    genres = [r for r in rows if r["kind"] == "genre"]

    text = build(rows)
    out_path = os.path.join(HERE, OUT)
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        f.write(text)

    compat = build_compat(rows)
    comp_path = os.path.join(HERE, OUT_COMPAT)
    with open(comp_path, "w", encoding="utf-8", newline="") as f:
        f.write(compat)

    print("已生成 %s：%d 个频道，%d 个分组标题" % (OUT, len(channels), len(genres)))
    print("已生成 %s（兼容版，给影视仓/TVBox）：%d 个频道" % (OUT_COMPAT, compat.count("#EXTINF")))
    for no, line, why in skipped:
        print("  跳过第 %d 行（%s）：%s" % (no, why, line[:60]))
    if not channels:
        print("提示：一个可用频道都没有，先往 %s 里填几行「名字,地址」。" % TABLE)
    return 0


if __name__ == "__main__":
    sys.exit(main())

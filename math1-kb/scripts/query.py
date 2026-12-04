#!/usr/bin/env python3
"""Read a bounded excerpt from the owner's Math I archive without network access."""
import argparse
import base64
import mmap
import os
from pathlib import Path
import re
import sys

ANCHOR = re.compile(rb'^<a id="([^"\r\n]+)"></a>[ \t]*\r?$', re.M)
DATA = re.compile(rb'data:image/(png|jpeg|webp);base64,([A-Za-z0-9+/=]+)')
NAME = "math1-kb.md"


def source(s):
    path = s or os.environ.get("MATH1_KB_PATH")
    if path:
        p = Path(path).expanduser()
        if p.is_file():
            return p
        raise ValueError(f"找不到题库：{p}")
    for directory in (Path.cwd(), *Path.cwd().parents, Path(__file__).resolve().parents[1]):
        p = directory / NAME
        if p.is_file():
            return p
    raise ValueError("缺少本地 math1-kb.md。请将文件放到工作目录，或用 --kb 指定。")


def block(mm, name):
    pattern = re.compile(rb'^<a id="' + re.escape(name.encode()) + rb'"></a>[ \t]*\r?$', re.M)
    hit = pattern.search(mm)
    if hit is None:
        raise ValueError(f"未找到锚点 {name}")
    tail = ANCHOR.search(mm, hit.end())
    return hit.end(), tail.start() if tail else len(mm)


def excerpt(mm, name, offset, cap):
    start, end = block(mm, name)
    # Decode only the selected block. Base64 payloads never enter stdout.
    content = DATA.sub(b'[embedded image; use figure]', mm[start:end]).decode("utf-8").strip()
    if offset > len(content):
        raise ValueError("续读位置超出本段")
    last = min(len(content), offset + cap)
    if last < len(content):
        nl = content.rfind("\n", offset + cap // 2, last)
        if nl >= 0:
            last = nl + 1
    print(f"## #{name}\n{content[offset:last]}")
    if last < len(content):
        print(f"\n[尚未读完；用 anchor {name} --offset {last} 续读]")


def question(mm, q, cap, index_only):
    q = q.upper()
    if m := re.fullmatch(r"T-(\d{4})-Q(\d+)", q):
        y, n = m.groups()
        q = f"T-{y}-Q{int(n)}"
        preferred = f"checked-{y}-{int(n)}"
    elif m := re.fullmatch(r"M(\d+)-Q(\d+)", q):
        k, n = map(int, m.groups())
        q = f"M{k}-Q{n}"
        preferred = f"checked-m{k}-q{n}"
    else:
        raise ValueError("请用 T-2026-Q22 或 M202-Q12 这样的题号")
    pat = re.compile(rb'^- \*\*' + q.encode() + rb'\*\*[^\r\n]*', re.M)
    match = pat.search(mm)
    if match is None:
        raise ValueError(f"此版没有 {q} 的索引行；不能据此断言该题不存在")
    line = match[0].decode('utf-8')
    print(line)
    if index_only:
        return
    links = re.findall(r'\]\(#([^\s)]+)\)', line)
    options = ([preferred] if preferred in links else []) + [
        a for a in links if a.lower().startswith(("partial-", "checked-", "mot-check-", "li-solved-")) and a != preferred
    ]
    for a in options:
        try:
            block(mm, a)
        except ValueError:
            continue
        excerpt(mm, a, 0, cap)
        break
    else:
        print("[未自动定位题级详解；按上方链接核原题和原解析，不把索引当完整题解。]")


def find(mm, words, limit):
    words = [word.lower().encode() for word in words]
    mm.seek(0)
    anchor, hits, line_no = "", 0, 0
    while line := mm.readline():
        line_no += 1
        if m := ANCHOR.fullmatch(line.rstrip(b"\r\n")):
            anchor = m[1].decode()
            continue
        if len(line) > 18000 or b";base64," in line:
            continue
        folded = line.lower()
        if all(word in folded for word in words):
            msg = line.decode().strip()
            print(f"{line_no} #{anchor or '(卷首)'}: {msg[:360]}{'…' if len(msg)>360 else ''}")
            hits += 1
            if hits >= limit:
                print("[达到上限；用更具体的关键词缩小范围。]")
                return
    if not hits:
        print("未找到同一行命中全部词的结果。可拆词重试；这不代表未收录。")


def figure(mm, name, out):
    start, end = block(mm, name)
    match = DATA.search(mm, start, end)
    if not match:
        raise ValueError("该段没有 PNG/JPEG/WebP 内嵌图")
    fmt, encoded = match.groups()
    raw = base64.b64decode(encoded, validate=True)
    good = ((fmt == b'png' and raw.startswith(b'\x89PNG\r\n\x1a\n')) or
            (fmt == b'jpeg' and raw.startswith(b'\xff\xd8\xff')) or
            (fmt == b'webp' and raw[:4] == b'RIFF' and raw[8:12] == b'WEBP'))
    if not good:
        raise ValueError("图像扩展类型与数据头不一致")
    out = Path(out)
    valid = {b'png':{'.png'},b'jpeg':{'.jpg','.jpeg'},b'webp':{'.webp'}}
    if out.suffix.lower() not in valid[fmt]:
        raise ValueError(f"请为 {fmt.decode()} 图像使用相应扩展名")
    with out.open('xb') as f:
        f.write(raw)
    print(f"已提取 #{name}：{out}（{len(raw)} 字节）")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kb', help='全集 Markdown 路径，放在子命令前')
    sub = p.add_subparsers(dest='mode', required=True)
    a = sub.add_parser('anchor'); a.add_argument('id')
    a.add_argument('--offset', type=int, default=0)
    a.add_argument('--chars', type=int, default=5000)
    b = sub.add_parser('question'); b.add_argument('id')
    b.add_argument('--chars', type=int, default=5000)
    b.add_argument('--index-only', action='store_true')
    c = sub.add_parser('find'); c.add_argument('words', nargs='+')
    c.add_argument('--limit', type=int, default=10)
    e = sub.add_parser('figure'); e.add_argument('id'); e.add_argument('--out', required=True)
    x = p.parse_args()
    if not 400 <= getattr(x,'chars',5000) <= 16000 or getattr(x,'offset',0)<0 or not 1 <= getattr(x,'limit',10)<=50:
        p.error('范围：--chars 400 至 16000，--offset 非负，--limit 1 至 50')
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    try:
        with source(x.kb).open('rb') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
            if x.mode == 'anchor':
                excerpt(mm,x.id,x.offset,x.chars)
            elif x.mode == 'question':
                question(mm,x.id,x.chars,x.index_only)
            elif x.mode == 'find':
                find(mm,x.words,x.limit)
            else:
                figure(mm,x.id,x.out)
    except (ValueError,OSError) as err:
        print(err,file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

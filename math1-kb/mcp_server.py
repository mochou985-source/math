#!/usr/bin/env python3
"""Read-only, local stdio MCP for the bundled Math I archive."""
# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=1.12,<2"]
# ///
from contextlib import asynccontextmanager
from pathlib import Path
import base64
import subprocess
import sys
import tempfile

from mcp.server.fastmcp import Context, FastMCP
from mcp.types import ImageContent
from bundle import ROOT, bundled_source

@asynccontextmanager
async def lifespan(server):
    with bundled_source() as path:
        yield path

server = FastMCP("math1-kb", lifespan=lifespan)

def run(ctx, *args):
    path = ctx.request_context.lifespan_context
    result = subprocess.run([sys.executable, str(ROOT / "scripts/query.py"),
                             "--kb", str(path), *args],
                            capture_output=True, encoding="utf-8", timeout=30)
    if result.returncode:
        raise ValueError(result.stderr.strip() or "检索失败")
    return result.stdout

@server.tool()
def find(ctx: Context, query: str, limit: int = 8) -> str:
    """按关键词找数一题库考点及锚点，多个关键词用空格分开。"""
    words = query.split()
    if not 1 <= len(words) <= 8 or len(query) > 240:
        raise ValueError("请输入 1 至 8 个关键词，总长度不超过 240 字")
    return run(ctx, "find", f"--limit={limit}", "--", *words)

@server.tool()
def question(ctx: Context, qid: str, chars: int = 5000) -> str:
    """按题号查真题或模拟题，例如 T-2026-Q22 或 M202-Q12；保留缺损标记。"""
    return run(ctx, "question", f"--chars={chars}", "--", qid)

@server.tool()
def anchor(ctx: Context, anchor_id: str, offset: int = 0, chars: int = 5000) -> str:
    """按资料锚点取题面、原解析、复核或勘误；可按字符位置续读。"""
    return run(ctx, "anchor", f"--offset={offset}", f"--chars={chars}", "--", anchor_id)

@server.tool()
def figure(ctx: Context, anchor_id: str) -> ImageContent:
    """取得指定锚点下的首张内嵌图。"""
    with tempfile.TemporaryDirectory(prefix="math1-figure-") as folder:
        for extension, mime in (("png","image/png"), ("jpg","image/jpeg"), ("webp","image/webp")):
            path = Path(folder) / f"figure.{extension}"
            try:
                run(ctx, "figure", "--out", str(path), "--", anchor_id)
            except ValueError as error:
                if "图像使用相应扩展名" in str(error):
                    continue
                raise
            if path.stat().st_size > 4 * 1024 * 1024:
                raise ValueError("该图超过 MCP 单图大小限制，可用 Skill 的 figure 命令提取原图")
            return ImageContent(type="image", mimeType=mime,
                                data=base64.b64encode(path.read_bytes()).decode("ascii"))
    raise ValueError("不支持的图像类型")

if __name__ == "__main__":
    server.run(transport="stdio")

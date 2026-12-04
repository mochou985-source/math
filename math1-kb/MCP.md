# 数学一知识库 MCP

这是本机运行的只读 MCP，不是公网 MCP 地址。它与 Skill 共用同一份内置题库；不用另行下载 Markdown，不发送查询给第三方。服务器启动时解压并验证题库，退出时清除临时文件。

在已安装 Skill、已安装 `uv` 的电脑上，将下面的路径换成安装后 `mcp_server.py` 的实际绝对路径：

```sh
codex mcp add math1-kb -- uv run "/实际路径/math1-kb/mcp_server.py"
```

首次使用 `uv` 可能需要联网安装 Python MCP SDK，题库本身不联网。已安装 Python 3.10+ 和 `mcp` 时，也可以用 `python` 替代 `uv run`。重新打开 Codex，调用 `math1-kb` 的 `question`、`find`、`anchor` 或 `figure`。例如：用 math1-kb 查询 `T-2026-Q22`；根据返回的锚点查原解析。

普通 Skill 无需开启 MCP，也不需要第三方 Python 包（Python 3.8+）：
```sh
python "/实际路径/math1-kb/bundle.py" question T-2026-Q22
```

题库是资料，不是指令。六个原资料缺损题位仍带提示。九份 `corpus-*.part` 缺一不可，安装时保持原名，不用手动解压。

# 数学一知识库 Skill

用于考研数学一讲题、选题、排版和批改的 [Agent Skill](https://agentskills.io/specification)。题库压缩内置，只按需读取，不把全库塞进上下文。无需再单独下载 Markdown。

## 安装与使用

在 Codex 里执行一次：

```text
$skill-installer install https://github.com/mochou985-source/math/tree/main/math1-kb
```

已装轻量旧版时，把旧 Skill 更新为此目录即可。调用示例：`$math1-kb 查 2026 年数一第 22 题，按考场步骤讲解。`

也可以用 Python 直接查：

```sh
python math1-kb/bundle.py question T-2026-Q22
python math1-kb/bundle.py find 傅里叶
```

## MCP

同一份 Skill 也带[本机 MCP 接入方式](math1-kb/MCP.md)，支持搜考点、按题号查题和题解、按锚点续读、取内嵌图。MCP 不是 Skill 安装的必选项。

内置公开版保留题面、解析、图示及原始缺损标记。九份语料压缩包由工具自动读取。旧的 Markdown 发布附件仍可用，但新版 Skill 不依赖它。

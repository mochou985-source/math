# 数学一知识库 Skill

一个用于考研数学一讲题、选题、排版和批改的 [Agent Skill](https://agentskills.io/specification)。可以独立使用，也能从你自己的 Markdown 题库按需取题，不把整库装进上下文。

## 在 Codex 中使用

可让 Codex 执行：`$skill-installer install https://github.com/mochou985-source/math/tree/main/math1-kb`。如果你的环境没有安装器，可下载仓库，把 `math1-kb` 文件夹放到所在项目的 `.agents/skills/` 目录。用 `$math1-kb` 调用。

例子：`$math1-kb 按考场步骤讲解我给的这道积分比较题。`

## 用演示题试查

```bash
python math1-kb/scripts/query.py --kb examples/demo.md question M1-Q1
python math1-kb/scripts/query.py --kb examples/demo.md find 积分 比较
python math1-kb/scripts/query.py --kb examples/demo.md anchor checked-m1-q1
```

有授权使用的个人题库时，改用自己的 Markdown 路径即可。格式见 [检索指南](math1-kb/references/retrieval.md)。无需网络或第三方 Python 库。仓库不包含私人题库、历年卷扫描件或付费教材，也不会自动下载它们。

## 结构

- [SKILL.md](math1-kb/SKILL.md)：短入口，负责识别任务和选择资料。
- [references/](math1-kb/references/)：按任务读取检索、讲题和批改规则。
- [scripts/query.py](math1-kb/scripts/query.py)：只读检索、分页和提图。
- [examples/demo.md](examples/demo.md)：不依赖私有题库的可运行示例。

参考 [OpenAI Skill Creator](https://github.com/openai/skills/blob/main/skills/.system/skill-creator/SKILL.md) 和 [Microsoft Skills 的组织说明](https://github.com/microsoft/skills/blob/main/.github/docs/skills.md)，将入口、按需参考和可执行脚本分开。

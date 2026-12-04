# 手机客户端连接数一知识库
使用已经部署的 HTTPS 服务，不在手机上手动安装题库。GitHub 仓库链接不是 MCP 服务器地址。

- 名称：数一知识库
- 传输类型：Streamable HTTP
- 服务器地址：部署方提供的 HTTPS 地址，以 /mcp 结尾
- 自定义请求头：名称 Authorization，值为 Bearer 后接一个空格与访问令牌

保存后在工具页应能看到 find、question、anchor、figure。试查 T-2026-Q22。访问令牌仅放在服务的环境变量和手机自定义请求头中，不提交到仓库。

## 部署
在 Render 建 Web Service，从这个仓库的 main 导入。使用 Free、Docker、根目录 math1-kb，Dockerfile 路径 ./Dockerfile，健康检查 /healthz。在环境变量中设置 MATH1_MCP_TOKEN（至少 32 个随机 ASCII 字符）；设置前不要公开或写在 URL 里。服务只包含与公开版 Skill 相同的题库，并在启动时校验完整性。免费实例闲置后首次请求可能需等约一分钟。

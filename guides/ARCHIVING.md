# Codex 归档与同步流程

## 推荐结构

```text
chats/<主题>/YYYY-MM-DD-主题.md
projects/<项目>/README.md
projects/<项目>/decisions/            # 重要决策及理由
guides/<流程>.md
templates/chat-summary.md
templates/project-context.md
CHANGELOG.md
```

## 每次归档

1. 在 Codex 中挑选有长期价值的对话，整理为摘要：问题、结论、关键决策、文件/提交引用、未完成事项。保留必要摘录即可。
2. 检查并删除密钥、访问令牌、个人信息、客户/公司机密、内部链接及不应外传的代码或数据。私有仓库仍会被所有有仓库权限的人看到，也可能被复制或泄露。
3. 把材料放入合适目录，补齐日期、项目名和来源；更新项目状态或 `CHANGELOG.md`（有意义时）。
4. 本地检查差异与敏感内容，再提交并推送：

```sh
git status --short
git diff --check
git diff --cached
git add README.md CHANGELOG.md chats projects guides templates
git diff --cached --check
git commit -m "archive: <简短说明>"
git push origin main
```

若默认分支不是 `main`，将命令中的分支名替换为实际分支。只添加审阅过的路径；不要用 `git add .` 盲目打包。

## 适合提交

- 经整理的对话摘要、可复用提示/流程和已验证的操作说明。
- 项目背景、决策、状态、公开或获准共享的代码片段和仓库内相对路径。
- 不含敏感数据的模板、目录规范、版本记录。

## 不应提交

- API key、密码、Cookie、SSH 私钥、访问令牌、`.env` 和凭据文件。
- 未脱敏的完整聊天导出、个人/客户数据、公司机密、受限制的源代码、数据库/生产数据、附件和二进制材料。
- 本机绝对路径、设备标识、日志、缓存、临时文件，以及无必要的截图或原始导出。

`.gitignore` 只是防误加，不是安全扫描器；检查暂存区和历史记录。误提交过的秘密应立即吊销/轮换；仅删除文件不足以从 Git 历史中清除。

## 确认同步成功

在本地运行：

```sh
git status -sb                 # 工作区干净，且没有 ahead 提示
git log -1 --oneline           # 看到刚创建的提交
git ls-remote origin refs/heads/main  # 远端分支 SHA
git rev-parse HEAD              # 本地 HEAD SHA；应与远端 SHA 相同
```

也可在 GitHub 仓库页面检查分支、文件路径及最新提交。必要时重新克隆到临时目录，确认文件确实能从远端取回。若本地尚未配置远端，先设置 `origin` 为该私有仓库的 SSH 或 HTTPS 地址，再推送。

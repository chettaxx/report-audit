# 环保试验报告审核

## 复制给 Agent

请将 https://github.com/chettaxx/report-audit.git 的 main 分支浅克隆到新的临时目录，执行该目录中的 python -B install.py，确认用户目录 .agents/skills/report-audit 已安装并读取 SKILL.md。每次审核前执行其中的更新脚本，更新后立即重读规则。

## 使用条件

需要 Git、Python 3.10+ 和私有仓库读取权限。首次使用须完成 Git 凭据授权。浏览器登录与 Git 认证各自独立。Agent 需要能执行命令、访问 GitHub、写入技能目录。安装后可新开对话输入“用 report-audit 审核这个文件夹”。

## 更新与回退

每次按技能入口审核时查询 main 提交，有变化时下载同一提交中的 release.json 和 report-audit.zip。校验 SHA-256、版本、脚本语法和模块后自动安装更高版本。旧版保留在 ~/.agents/report-audit-backups。离线使用本地版。审核材料留在工作环境，不随更新发送。

## 维护者

解压 report-audit.zip 修改技能，在 references/manifest.json 提高版本号，重新打包时保留 report-audit 顶层目录，更新 release.json 中的版本和压缩包 SHA-256，一次提交到 main。只允许受信任的维护者写入。校验和仅防传输错误，不能抵御恶意仓库修改。不要提交业务材料。
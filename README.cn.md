# Overleaf Skills

[English](README.md)

在 **Codex**、**Claude Code** 或 **Antigravity** 中读取、编辑和编译 Overleaf 项目。共用一套 Python CLI，不需要 MCP 服务或额外 pip 依赖。

## 安装

需要 **Python 3.10+** 和 **Git**，且命令行能够找到它们。选择对应的 coding agent 安装，完成后重新打开会话。

| Coding agent | 安装位置 |
| --- | --- |
| Codex | `~/.codex/skills/overleaf-skills`，支持 `CODEX_HOME` |
| Claude Code | `~/.claude/skills/overleaf-skills`，支持 `CLAUDE_CONFIG_DIR` |
| Antigravity | `~/.gemini/config/skills/overleaf-skills` |

**Windows / PowerShell**

```powershell
# Codex
(Invoke-WebRequest https://raw.githubusercontent.com/YuanzAAi/overleaf-skills/main/install.py).Content | python - --agent codex
# Claude Code
(Invoke-WebRequest https://raw.githubusercontent.com/YuanzAAi/overleaf-skills/main/install.py).Content | python - --agent claude
```

**macOS / 终端**

```sh
# Codex
curl -fsSL https://raw.githubusercontent.com/YuanzAAi/overleaf-skills/main/install.py | python3 - --agent codex
# Claude Code
curl -fsSL https://raw.githubusercontent.com/YuanzAAi/overleaf-skills/main/install.py | python3 - --agent claude
```

以上命令会下载并执行本仓库的安装程序，可以先查看 [install.py](install.py)。在命令末尾加 `--update` 更新，或加 `--uninstall` 卸载；两者都保留账号状态和项目缓存。

Antigravity 将上述命令的参数换成 `--agent antigravity` 即可。只有 Codex 安装 `agents/openai.yaml`，只有 Claude Code 的入口添加 `allowed-tools`。

## 使用

直接告诉 coding agent：

```text
使用 overleaf-skills，把 Cookie 设为 overleaf_session2=...，Git token 设为 olp_...
列出项目，读取我选中的项目里的 main.tex。
修改引言，编译项目并下载 PDF。
```

云端创建或编辑项目时，默认交付本地编译成功的 PDF，并保留 Overleaf 云端项目、源码与历史；只有用户明确要求时才删除云端项目或移入回收站。多处修改合并为一次 Git 推送，同一版源码复用编译结果下载 PDF 和所需日志，避免重复查项目、拉取源码快照。编译失败由 agent 继续排障修复；成功后只清理任务本地临时文件及该任务已完整推送的本地 Git 工作区。明确要求的源码、日志或持久本地工作区照常保留，用户原有文件及未解决的工作不会被删除。

仅使用自己有权访问的凭据和项目。Cookie 用于项目管理、协作、读取和下载源码、编译；文件内容编辑与 Git 历史需要账号已具有 Overleaf Git 集成权限。重新设置一组凭据即可换号。

| 场景 | 功能 |
| --- | --- |
| 读取 | 项目、文件、LaTeX 章节，兼容 UTF-8 和 GBK 源码 |
| 编辑 | 精确文本替换、章节更新、新建与覆盖文件、二进制上传、删除 |
| 构建 | 编译、下载 PDF 与日志、导出源码 ZIP 或文件夹 |
| 审阅 | Git 同步、历史、差异，可选的可还原写入检查 |
| 管理 | 新建、复制与删除项目、替换凭据、清理项目缓存 |

支持项目设置、批量文件操作、ZIP 导入、归档与回收站、共享与协作审阅，并可复用编译产物。

完整命令见 [SKILL.md](SKILL.md)，或运行 `python <安装目录>/scripts/overleaf_skill.py --help`，macOS 使用 `python3`。

## 本地状态

每个 coding agent 使用各自的 `<agent-home>/overleaf-skills/state.json`，首次设置凭据时创建，包含**明文凭据**，请妥善保管。仓库不包含任何账号信息，`account show` 只显示脱敏值。凭据优先级为命令参数、`OVERLEAF_SESSION` / `OVERLEAF_GIT_TOKEN`、已保存状态。

默认缓存位于 `<agent-home>/overleaf-skills/cache`。可用 `OVERLEAF_SKILL_STATE_DIR` 和 `OVERLEAF_SKILL_CACHE_DIR` 指定状态及缓存位置。旧版 Windows 用户如需继续复用原缓存，可将 `OVERLEAF_SKILL_CACHE_DIR` 指向原位置。`OVERLEAF_BASE_URL` 和 `OVERLEAF_GIT_HOST` 可用于其他服务器。

## 致谢

本项目参考了 [overleaf-mcp-plus](https://pypi.org/project/overleaf-mcp-plus/) 和 [mjyoo2/OverleafMCP](https://github.com/mjyoo2/OverleafMCP)。与它们的 MCP 服务不同，这里通过 skill 调用标准库 Python CLI，使用 ZIP 快照读取源码，并为每个 coding agent 保存一组可替换凭据。不包含 overleaf-mcp-plus 的文献核验和 SyncTeX 页面布局分析工具。


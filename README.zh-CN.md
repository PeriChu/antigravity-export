# antigravity-export

[English](README.md) · [codex-export](https://github.com/PeriChu/codex-export) · [claude-code-export](https://github.com/PeriChu/claude-code-export)

把本机 Google Antigravity 对话导出为 **离线 HTML、Markdown、JSON、CSV**，也可以整理最近几轮对话，在新会话里接着聊。单文件工具，只用 Python 3.9+ 标准库，无需启动 Antigravity 或登录账号。

## 安装

macOS / Linux

```bash
pipx install "git+https://github.com/PeriChu/antigravity-export.git@macos"
```

Windows PowerShell

```powershell
pipx install "git+https://github.com/PeriChu/antigravity-export.git@windows"
```

两个分支共用同一份实现。安装后可用短命令 `agy-export`。也可下载源码，直接执行 `python3 antigravity_export.py list`，Windows 下用 `py` 替代 `python3`。

## 快速上手

```bash
antigravity-export list
antigravity-export export latest
antigravity-export export all --formats html md -o ./archive
```

打开 `exports/会话ID/session.html`，点击提问目录可跳到对应消息。默认按数据库及非空 WAL 文件的修改时间从新到旧排序。已有目录不会被覆盖，重新导出时可用 `-o` 指定新目录。

默认读取 `~/.gemini/antigravity/conversations/`。换数据目录时，给 `list` 和 `export` 都加上 `--home /path/to/antigravity`，路径指向包含 `conversations` 的上一级目录。

## 按需导出和续聊

把示例里的 `abc123` 换成唯一的 ID 前缀，`abc123-full-id` 换成完整 ID。

```bash
agy-export export abc123 --artifacts --tools -o ./review
agy-export seed ./review/abc123-full-id --turns 3 > context.md
```

- 默认只导出用户和助手的文字。HTML 内嵌样式，按纯文本显示正文。Markdown 保留原文。JSON 按步骤排序。CSV 对可能被当作公式的文本添加前导单引号。
- 新版会话始终包含 `metadata.json` 和 `transcript.jsonl`，可用 `--formats` 选择另外生成哪些格式。
- `--artifacts` 把 `brain/会话ID/` 顶层的 Markdown 文件复制到 `assets/`。不会遍历项目工作区。
- `--tools` 加入工具名称和调用参数，可能包含代码或敏感信息。可读导出不含工具返回值、内部推理、图片和其他非文本事件。
- `seed` 默认输出最近五轮问答。检查后粘贴到新会话即可，不会写入原生会话索引。

## 旧版会话和备份

```bash
agy-export list --raw
agy-export export all --raw -o ./backup
```

新版 `.db` 读取 SQLite 中的 protobuf 步骤。加上 `--raw` 后还会保存数据库快照，旧版 `.pb` 仅备份原文件和元数据，无法生成可读对话或续聊文本。同一 ID 优先选取数据库。尚未验证原生恢复。

原始备份可能包含敏感设置或隐藏事件，普通对话也可能包含密钥。分享前请检查内容，谨慎打开会加载外部资源的 Markdown。遇到活动日志文件报错，可关闭 Antigravity 后重试。批量导出遇到坏文件会继续处理其余会话，并返回非零退出码。

运行 `python3 -m unittest -v` 可执行合成数据测试。HTML 样式改编自 claude-code-export。MIT 许可，独立项目，与 Google 无隶属关系。

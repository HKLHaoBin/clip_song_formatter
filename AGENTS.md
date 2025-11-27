# Repository Guidelines

## Project Structure & Module Organization
- 根目录包含核心脚本 `clip_song_formatter.py`，提供剪贴板格式化与宏自动化两种模式。
- `README.md` 介绍使用方法；`AGENTS.md`（本文件）是贡献者指南。
- 暂无 tests/ 或 assets 目录；若添加测试，请放入 `tests/`，示例与样本数据置于 `assets/`。

## Build, Test, and Development Commands
- 安装依赖（推荐虚拟环境）：`pip install -r requirements.txt`（若无此文件，可直接运行 `pip install pyperclip pynput`）。
- 运行格式化监听模式：`python clip_song_formatter.py --mode format`
- 运行自动化模式（带宏、快捷方式触发）：`python clip_song_formatter.py --mode auto --shortcut "D:\\编程\\常用的python脚本\\识曲名转换\\听歌识曲.lnk"`
- 调试参数：`--timeout`（无歌重试秒数）、`--press-interval`（反引号间隔）、`--poll-interval`（剪贴板轮询）。

## Coding Style & Naming Conventions
- Python 3.10+，使用类型注解；模块级常量大写，函数/变量用小写加下划线。
- 4 空格缩进，避免非 ASCII 字符，除非已有内容需要（如路径提示）。
- 保持函数自解释，必要时添加简短注释；避免冗长注释。

## Testing Guidelines
- 目前无自动化测试；新增功能时应补充轻量单元测试（例如使用 `pytest`）放入 `tests/`。
- 建议为格式化逻辑添加纯函数测试，自动化流程可通过依赖注入的方式模拟（避免真实按键/剪贴板依赖）。

## Commit & Pull Request Guidelines
- 提交信息：简短祯述变更，如 `feat: add automation loop`、`fix: stabilize esc debounce`。
- PR 要包含：变更概要、动机/问题背景、测试说明（含命令或理由未测）、如涉及自动化操作需说明验证环境（OS、窗口焦点要求）。
- 若改动用户路径/快捷方式默认值，请在 PR 说明兼容性影响，并同步更新 `README.md`。

## Security & Configuration Tips
- 自动化模式会模拟键盘事件：确保前台窗口正确，避免误触其他软件。
- 快捷方式路径最好通过参数传入而非硬编码；提交前不要包含个人绝对路径的敏感信息。

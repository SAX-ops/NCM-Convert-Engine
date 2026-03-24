README.md 完整内容
Markdown
# NCM 音频转换引擎 (NCM Convert Engine) v1.0

![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-windows-lightgrey.svg)

这是一款基于 Python 开发的网易云音乐 NCM 格式解密工具。它拥有现代化的 GUI 交互界面，支持智能识别原始音频编码（MP3/FLAC），并采用流式分块解密技术，确保在处理超大文件时依然流畅稳定。

---

## ✨ 功能亮点

- **🚀 高性能内核**：采用 32KB 分块读写机制，解密速度快，且内存占用极低。
- **🔍 智能格式探测**：自动识别 NCM 内部封装的真实格式（FLAC 无损或 MP3），并精准自动补全文件后缀。
- **🎨 现代化 UI**：
  - **卡片式布局**：清晰区分配置区与执行区。
  - **沉浸式日志**：VS Code 风格的深色实时日志窗口，专业且护眼。
  - **立体质感**：保留 Windows 原生控件的立体感，非单薄的扁平化设计。
- **🛠️ 灵活操作**：支持单个文件转换，也支持选择整个文件夹进行深度递归批量处理。

## 📦 快速开始

### 1. 环境准备
确保你的电脑已安装 Python 3.8 或更高版本。

### 2. 安装依赖
本项目核心解密算法依赖 `pycryptodome` 库：
```bash
pip install pycryptodome
3. 运行程序
直接运行 GUI 主程序即可开始使用：

🔨 打包为独立 EXE (Windows)
如果你希望在没有 Python 环境的电脑上运行，可以使用 PyInstaller 进行打包：

📂 项目结构
Ncm_convert_engine.py：核心解密逻辑内核。

Ncm_convert_engine_gui.py：图形化界面主程序。

requirements.txt：项目依赖清单。

LICENSE：MIT 开源许可证。

README.md：项目说明文档。

⚖️ 免责声明
本工具仅供 个人学习与技术交流 使用，严禁用于任何形式的商业用途。

开发者 SAX-ops 不支持也不鼓励任何形式的数字版权侵权行为。

请在下载本工具后的 24 小时内将其从您的设备中彻底删除。

使用本工具产生的任何法律后果由使用者自行承担。

Copyright © 2026 SAX-ops


---

### 给小白的额外建议：

1.  **文件清单检查**：确保你的项目文件夹里现在有 `Ncm_convert_engine.py`、`Ncm_convert_engine_gui.py`、`README.md`、`requirements.txt`、`.gitignore` 和 `LICENSE` 这 6 个文件。
2.  **上传截图**：GitHub 上的 README 如果有一张软件运行截图（就像你刚才发给我的那张），会显得更专业。
3.  **依赖声明**：因为你的代码里使用了 `from Crypto.Cipher import AES`，所以 `requirements.txt` 里必须写上 `pycryptodome`，否则别人下载后无法运行。

文件都准备好了吗？如果你准备好了，我可以教你如何用 Git 命令把它们推送到 GitHub。
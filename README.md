# HTML-to-TXT

把 **AO3 下载的 HTML 作品**批量转换成干净、适合阅读的 TXT。

一个 HTML → 一个 TXT，自动按文章标题命名；保留标题、作者、Summary、章节和正文，去掉网页元数据、链接和 HTML 标签。

> 本工具只做本地格式转换：不下载、不抓取、不上传任何内容。

## 功能

- 支持单个 HTML 或整个文件夹批量转换
- 一个 HTML 对应一个 TXT，按文章标题命名
- 保留：标题、作者、Summary、章节标题、章节摘要、章末 Notes、正文、`#` 场景分隔、TBC / FIN、Afterword
- 删除：AO3 的 Rating、Tag、统计信息、网址、`See the end of the chapter for notes` 跳转提示、HTML 标签
- 自动去掉标题开头的 `【……】`、`［……］` 标签
- 可用 `--strip-tag` 去掉标题中间或结尾的 `【标签】`
- 同名文章自动加 `(2)`、`(3)`，不会在本次批量中互相覆盖
- 正文插图保留为 `[图片]` / `[图片：说明]` 占位
- 音乐卡片整理成 `[音乐] 曲名 — 歌手` 和 `[音频]`
- Twitter / 微博式帖子按用户名、正文、时间、回复分行
- 输出 UTF-8（无 BOM）、LF 换行，Windows 记事本可直接打开
- 纯本地运行，不联网

## 效果示例

输入：[`examples/sample.html`](examples/sample.html)

输出：[`examples/sample.txt`](examples/sample.txt)

```text
【示例】夏日来信

by

Sample Author

Summary

> 这是一个用来演示转换效果的摘要。
> 第二行摘要。

## Chapter 1: 开端

Chapter Summary

> 林夏在图书馆发现了一张没有署名的明信片。

#

七月的午后，图书馆里只剩风扇转动的声音。
```

## 环境要求

- Python 3.9+
- [lxml](https://lxml.de/)

Windows 用户可以直接用 `convert.bat`，脚本会自动查找 `py` 或 `python`。

## 安装

```bash
git clone https://github.com/hoshinokumi/HTML-to-TXT.git
cd HTML-to-TXT
pip install -r requirements.txt
```

也可以直接下载仓库 ZIP，解压后进入目录安装依赖。

## 使用

### Windows：拖拽或双击

1. 把要转换的 HTML 文件放进一个文件夹，例如 `D:\HTML`。
2. 把整个文件夹拖到 `convert.bat` 上，或双击 `convert.bat` 后粘贴路径。
3. 转换完成后，打开 `D:\HTML\converted`，里面就是生成的 TXT。

如果需要去掉标题中间/结尾的标签，可以在命令行里传参数：

```bat
convert.bat "D:\HTML" --strip-tag 标签名
```

### 命令行

```bash
# 处理整个文件夹（默认输出到该文件夹下的 converted 子目录）
python html_to_txt.py "D:\HTML"

# 指定输出目录
python html_to_txt.py "D:\HTML" -o "D:\TXT"

# 连子文件夹一起处理
python html_to_txt.py "D:\HTML" -o "D:\TXT" -r

# 处理单个 HTML
python html_to_txt.py "D:\HTML\story.html"

# 去掉标题结尾或中间的【标签】
python html_to_txt.py "D:\HTML" --strip-tag 标签名
```

macOS / Linux 把 `python` 换成 `python3`。

### 参数

| 参数 | 说明 |
| --- | --- |
| `input` | HTML 文件，或存放 HTML 的文件夹 |
| `-o, --output` | 输出文件夹；省略时输出到输入旁的 `converted` |
| `-r, --recursive` | 递归处理子文件夹 |
| `--strip-tag TAG` | 去掉标题中的 `【TAG】`，可重复使用 |
| `--version` | 显示版本号 |
| `-h, --help` | 显示帮助 |

## 文件名规则

TXT 文件名取自 HTML 里的文章标题：

```text
标题：【示例】夏日来信
文件名：夏日来信.txt
```

- 标题开头的 `【……】`、`［……］`、`[…]` 会自动去掉。
- 如果标签在标题中间或结尾，例如 `标题【标签】`，加 `--strip-tag 标签`。
- Windows 文件名不允许的符号（`/ \ : * ? " < > |`）会替换成空格。
- 本次批量中两篇文章标题相同时，第二篇自动加 `(2)`，第三篇 `(3)`。
- 重新运行时，输出目录里的同名 TXT 会覆盖旧文件，方便更新。

## 保留与删除

保留：

- 文章标题、作者、Summary
- 章节标题、章节摘要、章末 Notes
- 正文段落、`#` 场景分隔、TBC / FIN
- 结尾 Afterword

删除：

- AO3 的 Rating、Tag、统计信息等网页元数据
- 所有网址和链接
- “See the end of the chapter for notes”这类跳转提示
- HTML 标签

## 图片、音乐和帖子

- 正文插图变成 `[图片]` 或 `[图片：图片说明]`，表示这里原本有一张图。
- 头像、点赞/转发小图标等装饰性图片会省略，避免满屏 `[图片]`。
- 音乐卡片整理成 `[音乐] 曲名 — 歌手` 加 `[音频]`。
- Twitter / 微博式帖子按“用户名、正文、时间、回复”分行，去掉点赞转发数字。
- 图片和音频不会被下载，TXT 中只保留占位文字。

## 支持范围

本项目针对 **AO3 下载的 HTML 结构**（`#preface`、`#chapters`、`div.meta.group`、`div.userstuff`、`#afterword` 等）。

- 不提供网页抓取、登录、下载功能，只转换你本地已有的 HTML。
- 其他网站导出的 HTML 可能需要修改选择器。
- 不支持 PDF、EPUB、MOBI 等格式。
- 不识别图片里的文字，也不下载远程图片。

## 常见问题

**提示 `No module named 'lxml'`**

```bash
pip install -r requirements.txt
```

如果已经装了仍然提示，说明 `pip` 和实际运行脚本的 Python 不是同一个。用同一个解释器安装：

```bash
py -m pip install -r requirements.txt
# 或
python -m pip install -r requirements.txt
```

**提示 `lxml is not installed for this Python`**

`convert.bat` 找到的 Python 和你安装依赖的 Python 不一致。先确认：

```bat
py -c "import sys; print(sys.executable)"
py -m pip install -r requirements.txt
```

也可以设置环境变量 `HTML_TO_TXT_PYTHON`，指定要用的 `python.exe` 完整路径。

**提示找不到 Python**

安装 Python 3.9+，安装时勾选 “Add Python to PATH”。Windows 也可以使用 `py` 启动器。

**双击 `convert.bat` 后窗口一闪而过**

说明启动失败。可以在文件夹地址栏输入 `cmd` 回车，再运行：

```bat
convert.bat
```

这样能看到具体错误。

**有些 HTML 没有被转换**

默认只处理文件夹第一层的 `.html` / `.htm`。子文件夹请加 `-r`，或把文件移到同一层。

**文件名里还留着【标签】**

开头标签会自动去掉；中间或结尾的标签请用：

```bash
python html_to_txt.py "D:\HTML" --strip-tag 标签名
```

**会改动原来的 HTML 吗？**

不会。脚本只读取 HTML，只写 TXT。

## 项目结构

```text
HTML-to-TXT/
├─ html_to_txt.py
├─ convert.bat
├─ requirements.txt
├─ README.md
├─ LICENSE
├─ CHANGELOG.md
├─ .gitignore
├─ .gitattributes
└─ examples/
   ├─ sample.html
   └─ sample.txt
```

## 免责声明

- 本项目仅用于个人格式转换和阅读备份。
- 请遵守 AO3 的服务条款以及原作者的授权要求，不要转载、传播或商用他人的作品。
- 本项目与 Archive of Our Own 官方无关。
- 软件按“原样”提供，不附带任何担保。

## License

[MIT](LICENSE)

---

## English

A small Python tool that converts AO3-style HTML downloads into clean, readable TXT files.

- One HTML → one TXT, named after the work title
- Keeps title, author, summary, chapters, and chapter notes
- Removes site metadata, links, and HTML tags
- Preserves scene breaks and turns content images into `[图片]` placeholders
- Works locally; it does not download or upload anything

Quick start:

```bash
git clone https://github.com/hoshinokumi/HTML-to-TXT.git
cd HTML-to-TXT
pip install -r requirements.txt
python html_to_txt.py "path/to/html"
```

On Windows, drag a folder onto `convert.bat`.

Licensed under the MIT License.

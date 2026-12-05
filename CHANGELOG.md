# Changelog

## v1.0.0 - 2026-12-05

首个公开版本。

- 一个 HTML 转一个 TXT，按文章标题命名
- 保留标题、作者、Summary、章节、章节摘要、章末 Notes、正文和 Afterword
- 去掉 AO3 网页元数据、网址和 HTML 标签
- 支持文件夹批量、单文件、递归子文件夹和自定义输出目录
- 自动处理标题开头的【……】标签，支持 `--strip-tag` 去除中间/结尾标签
- 同名文章自动编号
- 保留正文插图占位，整理音乐卡片和 Twitter 式帖子
- 输出 UTF-8（无 BOM）、LF 换行
- 提供 Windows 拖拽启动器 `convert.bat`

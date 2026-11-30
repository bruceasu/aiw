# FD-121: Optional Universal Ctags symbol indexing

**Status:** Complete
**Revision:** 5
**Priority:** Medium
**Review policy:** Independent
**Evidence policy:** Markdown

## Problem

现有符号正则不能可靠区分同一文件内的嵌套类型和同名方法。用户希望使用随 AIW 分发的 Universal Ctags，无需自行安装。

## Solution

在生成器加入显式的 `--symbols ctags` 选项。由生成器传入已筛选的源文件，只使用随程序提供的对应平台二进制。按定义、类别、所有者和行号映射到既有 Symbol 字段，保留路由、框架分类和纯 Python 默认模式。打包时附带对应平台资源、来源及许可。

## Scope

生成器、开发入口、插件包资源与使用说明。沿用原有语言范围及 SQLite 导入格式。平台为 Windows x64 与 Linux x64，均使用源版本 ab95af1 的私有可执行文件。用户明确同意下载官方 Linux 发行物。

## Work items

- [x] 1.1 集成可选符号解析器，沿用索引契约、框架识别和现有默认行为。
- [x] 1.2 随插件内置平台资源与许可，记录用法，检查源码与安装目录的入口。
- [x] 1.3 核对代表性符号及路由，做 Python 编译检查和独立审查。

## Acceptance

显式模式从内置程序取得定义行和作用域；无法调用或解析失败时清楚报错并保留已有生成结果。默认模式无需启动子进程。现有路由输出及搜索入口继续可用。

## Verification

- 使用临时目录的一项离线 Windows 对照，按实际插件清单复制资源并通过生成器入口运行两个模式。Java 的 App 与 App.Inner 各自的 save 定位到第 5、7 行，Python 的 First 与 Second 各自的 save 定位到第 2、5 行，Go demo.Service.Save 定位到第 3 行，TypeScript Client.save 定位到第 2 行。Spring Controller 分类、/save 路由保留，路由与文件 JSONL 两种模式逐字节一致。
- 在同一次对照中移除临时副本内的 ctags.exe，显式模式以非零状态退出并保留上一次的符号文件。确认清单为两种系统标记了对应的可执行文件。对索引记录的消费者做静态检查，未启动全局 SQLite 搜索。
- 查看版本确认 Windows 支持 JSON。Linux 官方归档 SHA-256 匹配发布元数据，ELF 头为 x86-64，发行收据记载相同源版本。当前 Windows 主机未实跑 Linux。两个二进制、来源、源码归档及许可列于生成器 third_party/universal-ctags。
- 三个变更 Python 文件用 python -B 调用 compile() 完成无产物编译检查。未运行全库测试、最终打包、安装或发布。
- CLI 选项、私有二进制及包清单需要独立审查。
- 首轮独立审查请求修正 Ctags 模式对 TSX 扩展名的支持。详见 [审查报告](reviews/FD-121-review-1.md)。

- Worker 会话 fd121-worker-ctags-b13c27 已处理 FD-121-000003-changes-requested。显式将 .tsx 映射至 TypeScript。在独立的临时 Windows 样本中，通过源码插件入口生成包含 JSX 的 Panel.tsx 索引，Panel 位于第 1 行，Panel.render 位于第 2 行。修订后的生成器通过内存编译检查。

- 独立复核确认 `6a8f861` 已解决 TSX 问题并通过审查。详见 [复核报告](reviews/FD-121-review-2.md)。

## TODO

实现、样本对照及独立审查已完成，可归档。

## Sources

- Issue: none
- 参考 FD-055、CLI 插件与帮助规范，及 Universal Ctags 官方 JSON 输出和命令手册。

**Completed:** 2026-11-30
**Disposition reason:** Bundled Ctags implementation and focused independent review completed.

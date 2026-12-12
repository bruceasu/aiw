# FD-123: Fix Ctags indexing and generator failure handling

**Status:** Complete
**Revision:** 5
**Priority:** Medium
**Review policy:** Independent
**Evidence policy:** Markdown

## Problem

审查 FD-121 和 FD-122 的索引链路时发现，缺失或损坏的 JSONL 会被跳过，剩余记录仍会覆盖已有索引。已移动的仓库会提前终止整批更新。生成器还会漏掉部分 Ctags 定义，缺少签名时检索标题丢失所属类型。

## Solution

生成器按仓库相对路径筛选输入，区分 Ctags 的未处理文件、有效空结果和错误数据。保留可识别的定义、作用域及位置。导入器在写入前读取并检查三份 JSONL，逐仓库处理失败，沿用现有 SQLite 事务和表结构。

## Scope

仅处理两个 Python 脚本、关联的使用说明、导入规则和回归用例。沿用已有命令、选项、语言和索引文件结构。保留插件入口、打包方式、第三方文件及历史 FD。

## Work items

- [x] 1.1 修复生成器的输入筛选、符号映射、定义位置和解析错误处理。
- [x] 1.2 保护旧检索记录，隔离批量更新失败，保留无签名符号的作用域。
- [x] 1.3 补充回归用例和使用说明，核对调用链、差异及编译结果。
- [x] 1.4 根据首轮审查，确保新登记保存失败时回滚空索引或非空索引的替换。

## Acceptance

- 从被忽略目录下显式选择的仓库仍可扫描，仓库内部的忽略目录继续排除。错误根路径不能创建空索引。
- 自动模式仅对不可用的后端或未处理的文件回退。有效空结果保持为空，损坏的 Ctags 数据在写出前报错。强制模式和纯 Python 模式保留各自行为。
- 有作用域的同名方法在检索结果中可区分。Go 类型别名、接口方法和原有规则可识别的 TypeScript 常量箭头函数不会因为标签类别而丢失。
- 按用户确认，三份 JSONL 均须存在且格式正确，零字节文件有效。单仓库失败须保留旧记录，批量更新仍处理后续仓库并以非零状态结束。

## Verification

- 用户明确要求审查，生成与导入跨脚本，且涉及旧记录保护，采用独立审查。
- 用 `git diff a240247...HEAD` 核对原变更。源码插件经 runpy 进入两个脚本，安装包按清单复制同一实现并携带分平台资源。对照 Ctags 源码的 `makeFileTag`、Go 和 TypeScript 标签类型，区分了空文件、未处理文件和缺少文件标记的部分输出。
- 检查符号定义与检索标题的关联，修正纯 Python 遇到空行时的位置偏差。当前仓库加分按目录边界匹配，避免相邻同前缀目录误判。
- 三份 JSONL 的校验和记录转换在打开数据库前完成。失败时不新增登记。SQLite 插入失败关闭连接时回滚，批量更新捕获单仓库错误后继续。用户确认不再兼容缺少文件的旧索引，更新了稳定规格和恢复说明。
- 在 Windows 临时仓库、临时用户目录及 SQLite 上，按用户授权运行一次 `python -B -m unittest discover -s tests -p test_fd123_code_index.py`。退出码 0，6 项通过，耗时 2.673 秒。覆盖内置 Ctags、模拟回退与截断、缺失目录、JSONL 异常、有效空索引和数据库回滚。输出保留在本次会话，未另存日志。
- `python -B -c` 调用内存 `compile()` 检查两个脚本和该回归文件，退出码 0。根目录编译脚本只覆盖 Go。未在 Linux 运行，未执行全库测试、打包、安装、格式化或发布。提取完成后的多文件写出仍不保证原子性。
- 用 `git diff --cached --full-index --unified=2` 核对本次 9 个文件。基于 `38b8a80` 的测试快照对应生成器 `7362401a40ec`、导入器 `9d89a846f60f` 和回归文件 `b51c5258130c` 三个 Git blob。

- 首轮独立审查检查了 `f43c59e`。新仓库登记保存失败时，SQLite 可能已经替换记录，需修订后集中复核。详见[审查报告](reviews/FD-123-review-1.md)。
- Worker 会话 `fd123-worker-2c97b8e1` 已处理 `FD-123-000003-changes-requested`。两个快照分支共用事务边界，登记写入失败会回滚数据库。按授权复跑同一条命令，7 项全部通过。见[修订记录](reports/FD-123-implementation.md)。
- 独立复核确认 `1e6ccd8` 已解决首轮问题。登记写入失败会回滚空与非空快照的替换，数据库提交失败时尝试恢复原登记。复核通过，详见[复核报告](reviews/FD-123-review-2.md)。

## TODO

工作项和独立审查已完成，可本地归档。不推送。

## Sources

- Issue: none
- 审查基线为 `a2402472dd0084df307953d0f88a4bb25226fc3f`，目标为 `38b8a80bd2e558d68e25b122f151531c4b422c22`。参考 FD-055、FD-121 和 FD-122。
- 参考 `openspec/specs/` 的 cli-and-plugins、command-help-consistency 和 aiw-packages 规格，以及随包提供的 Ctags ab95af1 源码。

**Completed:** 2026-12-12
**Disposition reason:** 代码索引修复和文档已完成，7 项聚焦测试与独立复核通过。

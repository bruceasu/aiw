# FD-123 独立审查第一轮

**结论**　请求修订。需要解决新仓库登记失败后数据库已经提交的问题。

- 会话 `fd123-reviewer-1d4b99e08c`，源事件 `FD-123-000002-review-requested`，接收时 FD 修订号 2。
- 基线 `38b8a80bd2e558d68e25b122f151531c4b422c22`，审查提交 `f43c59ea69ba08e71f395a4998b6e8aa5b61b15e`。

## 需要修复

**中等风险。** `src/programs/ai-code-tools/ai-code-index` 第 375–384、433–440 行的 `insert_records` 已经提交删除或替换，然后 `scan_repo` 才保存新仓库登记。如果 `repos.json` 只读而数据库可写，首次扫描会报错，检索却能看到该仓库，后续 `update` 也不会刷新它。如果登记已经丢失但数据库还有旧记录，重扫失败也会替换或清空旧数据。这违反了 FD-123 对单仓库失败保留旧记录的要求。

建议在 `scan_repo` 管理 SQLite 提交。先完成三份输入检查和数据库写入，新增登记成功后再提交，登记写入失败时回滚未提交的更改。空快照和非空快照都要走这个顺序。可用模拟的登记写入错误检查失败前后的记录。

## 其余核对结果

- 三份文件的存在性、UTF-8、逐行对象与字段检查在数据库更新前完成，合法零字节文件可导入。目录不可用、生成器退出失败和 JSONL 校验异常会被批量处理捕获，后续仓库仍可执行。
- Ctags 文件标记区分未处理文件和有效空结果，已返回定义却缺少标记时会停止写出。Go、TypeScript 映射及作用域标题与实现、帮助和使用说明一致。未发现其他阻塞性的规格或仓库规范问题。
- 核对了三份 Git blob 与用例断言。实施会话获准的 Windows 聚焦测试为 6 项通过，未覆盖登记写入失败。未独立重跑测试、编译、构建、安装、发布或网络操作。Linux 执行及多文件写入中断恢复尚未验证。

## 审查操作

使用 `git status --short --branch`、`git rev-parse HEAD`、`git diff -U1 --full-index 38b8a80...f43c59e`、`git diff --name-status 38b8a80...f43c59e`、`git diff -U0`、`Get-Content` 和 `rg` 核对范围和调用路径。使用 `aiw fd --help`、`aiw fd claim --help`、`aiw fd emit --help`、`aiw fd show FD-123`、`Get-ChildItem` 与 `aiw fd claim` 确认并认领本轮审查，通过 `aiw fd emit FD-123 changes-requested` 交回。

# FD-123 登记失败路径复核

**结论**　通过。首轮提出的登记与提交次序问题已解决。

- 审查会话 `fd123-reviewer-1d4b99e08c`，源事件 `FD-123-000004-implementation-ready`，接收时 FD 修订号 4。
- 基线 `f43c59ea69ba08e71f395a4998b6e8aa5b61b15e`，复核提交 `1e6ccd8b47ab55292083ffb90bc1acf41699f981`。
- 范围限于[首轮发现](FD-123-review-1.md)、登记文件读写、数据库提交和回滚、相关用例及说明。其余实现沿用首轮审查结论。

## 复核证据

- `src/programs/ai-code-tools/ai-code-index` 的 `insert_records` 不再自行提交。空快照的删除与非空快照的删除、插入都在 `scan_repo` 的同一事务内。保存新登记抛出异常时，连接上下文回滚，随后关闭连接。原有登记无需重写。
- 登记写入使用同目录临时文件，写完关闭后才替换。如果数据库提交失败，代码尝试恢复原登记列表。已有登记文件无法读取、解析或通过结构检查时停止，避免以空清单覆盖旧登记。
- 核对 `tests/test_fd123_code_index.py` 的新增用例。它对空和非空快照模拟登记替换失败，以延迟外键约束触发提交失败，并核对损坏登记文件的保留情况。每条路径均检查旧记录。实施方在[修订记录](../reports/FD-123-implementation.md)中报告 Windows 同一测试文件 7 项通过及内存编译成功，本轮未再次执行。
- 仍有两个存储之间的异常中断风险。进程突然终止或恢复原登记时再次发生 I/O 错误，可能留下不一致的登记状态。修订记录已注明该边界。

## 执行范围

使用 `git rev-parse HEAD`、`aiw fd show FD-123`、`aiw fd claim`、`Get-Content`、`git diff --name-status f43c59e...1e6ccd8`、`git diff --full-index -U3 f43c59e...1e6ccd8` 和 `rg` 核对事件、差异与证据，以 `aiw fd emit FD-123 verification-passed` 交回。未执行测试、编译、构建、网络请求、提交或归档。

# FD-121 独立审查

- 审查结论为请求修改。审查范围为 `5192d2f^..555f8dc`。
- 原事件为 `FD-121-000002-review-requested`，Reviewer 会话为 `fd121-codex-i-review-555f8dc`。

## 发现

1. Ctags 模式会漏掉 TSX 文件的所有常规定义。生成器将 `.tsx` 列入支持范围，但 `src/programs/ai-code-tools/generate-ai-index` 第 884 行调用 Ctags 时沿用默认扩展名映射。随包源码 `parsers/typescript.c` 第 2525 行只登记了 `ts`，其他解析器与 optlib 也没有登记 TSX。结果是文件有索引记录，里面的类和方法却不会出现在符号检索里。请将 TSX 显式映射到 TypeScript，并核对一个带类方法和 JSX 的样本。此项影响 FD 对既有语言范围的承诺。

## 核对范围

- 检查开发入口、包清单、启用模式、按平台定位、输入文件列表、生成失败时的写入顺序、符号映射和既有路由路径。
- 用 `Get-FileHash` 核对二进制及源码归档，结果与第三方说明一致。用 `git ls-tree` 确认 Linux 程序可执行位。使用 `git diff`、`Get-Content`、`rg` 及 Python 标准库读取随包源码，比较支持的后缀。
- 已读取 Worker 的 Windows 样本结果、编译记录和未执行项。此次独立审查未运行生成器、测试或打包，Linux 运行行为仍未实测。

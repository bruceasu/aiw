# AI Code Tools

`generate-ai-index` 为仓库生成静态代码索引。`ai-code-index` 将索引导入本机的 SQLite 数据库，支持跨仓库搜索。两个工具都使用本目录中的脚本，无需第三方 Python 依赖。

## 在 AIW 中使用

在仓库根目录执行以下命令，即可生成、导入并检索当前仓库。

```powershell
aiw ai-code-index scan . --run-generator
aiw ai-code-index context "订单创建接口" --current-repo
```

`scan` 成功后会登记仓库。源码变化时可重复运行第一条命令。要刷新所有已登记仓库，执行 `aiw ai-code-index update --run-generator`。省略 `--run-generator` 时，`scan` 和 `update` 仅读取已有的 `.ai/` 索引。

AIW 插件包将两个脚本安装为 `plugins/aiw-ai-gen-index.py` 和 `plugins/aiw-ai-code-index.py`。Windows x64 和 Linux x64 各自的 Universal Ctags 随包安装在 `plugins/third_party/universal-ctags/`。直接运行本目录的生成器也可使用内置版本。

## `generate-ai-index`

扫描 Java、Go、Python、JavaScript 和 TypeScript 源文件，默认在仓库 `.ai/` 下生成以下文件。

```text
PROJECT_MAP.md
API_INDEX.md
symbols.jsonl
apis.jsonl
files.jsonl
metadata.json
```

根目录必须已存在。忽略规则从所选根目录开始计算。例如选择 `D:/build/demo` 时会扫描 `demo`，同时跳过 `demo/build` 和 `demo/node_modules`。以下命令只生成文件。

```powershell
aiw ai-gen-index --root D:/work/my-repo --out .ai
```

生成器执行静态扫描，不执行仓库代码，也不访问网络。自定义 `--out` 仅改变生成位置。全局检索工具固定读取仓库根目录下的 `.ai/`。

### 选择符号来源

| `--symbols` | 处理方式 |
|---|---|
| `auto`（默认） | 优先使用内置 Ctags。如果平台、可执行文件或所需接口不可用，整批使用纯 Python。如果只有部分文件未被处理，仅这些文件回退。 |
| `ctags` | 要求内置 Ctags 成功处理每个选中的源文件，否则报错。 |
| `builtin` | 仅使用纯 Python，跳过 Ctags 探测和调用。 |

已处理但没有定义的文件允许返回零个符号。Ctags 返回的定义缺少对应文件的完成标记，或输出无法解析时，生成器会在写出索引文件前报错。这个保护只覆盖生成前的解析阶段，写文件途中发生的磁盘错误仍可能留下不完整的输出。

生成器会保留 Ctags 识别的作用域和行号。例如没有签名时，两个类型的同名方法仍可显示为 `First#save` 和 `Second#save`。Go 类型别名和接口方法也会进入索引。对于 Ctags 标记为常量的 TypeScript 声明，生成器根据名称和行号识别 `const load = (n: number) => n` 这类箭头函数，普通常量不会被当作函数。

`scan` 和 `update` 使用 `--symbols` 时必须同时指定 `--run-generator`。

```powershell
aiw ai-gen-index --root . --symbols builtin
aiw ai-code-index update --run-generator --symbols builtin
```

API 路由和文件分类由生成器独立处理。Ctags 的版本、校验值和来源见[内置程序说明](third_party/universal-ctags/README.md)。

## `ai-code-index`

在用户目录维护已登记的仓库清单和 SQLite 检索库：

```text
~/.ai-code-index/repos.json
~/.ai-code-index/db.sqlite
```

常用命令：

```powershell
aiw ai-code-index repo add D:/work/my-repo
aiw ai-code-index repo list
aiw ai-code-index update --run-generator
aiw ai-code-index search "订单创建接口" --top 10 --current-repo
aiw ai-code-index context "订单创建接口" --top 8 --current-repo
aiw ai-code-index stats
```

`context` 输出候选文件及行号。`--current-repo` 会提高当前工作目录所属仓库的结果排名，名称前缀相同的相邻目录不参与加分。`--top` 控制返回数量。检索按符号、路径、API、关键词和少量中英文同义词评分。源码变化后，请先刷新索引再核实结果。

`repo remove` 会删除全局登记和该仓库的检索记录，不会删除仓库源码或 `.ai/` 文件。API 路由识别依赖有限的静态规则，空的 API 索引不一定表示仓库没有路由。

### 导入失败时如何恢复

每个仓库都需要完整的 `.ai/symbols.jsonl`、`.ai/apis.jsonl` 和 `.ai/files.jsonl`。每行必须是 UTF-8 编码的 JSON 对象，包含非空的 `file`。符号还需 `name`，API 还需 `path`。空白行、损坏的 JSON、错误的字段类型或无效行号会使导入失败。零字节文件表示该类记录为空。**三份文件都为空会清空该仓库的检索记录。**

生成器失败、仓库目录不存在或任一文件无法通过检查时，该仓库原有的检索记录保持不变。`update` 会继续处理其他仓库，最后只统计成功导入的记录。任一仓库失败，命令都会以非零状态退出。

首次扫描会先保存仓库登记，再提交检索记录。保存登记失败时，SQLite 会回滚本次替换。若 `repos.json` 本身已损坏，工具会停止读取清单，避免用空清单覆盖其他登记。请先从备份恢复该文件，再运行 `repo list` 核对路径。

遇到缺少文件的旧索引，或错误消息指出损坏的文件和行号时，先确认仓库路径，再重新生成并导入该仓库。

```powershell
aiw ai-code-index scan D:/work/my-repo --run-generator
```

如果仓库已迁移，用 `repo list` 核对登记路径，在新路径执行 `scan`，确认检索结果后再用 `repo remove` 移除旧路径。

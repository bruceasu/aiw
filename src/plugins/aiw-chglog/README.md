# 脚本使用说明

## 通过 AIW 调用

安装包含 `chglog` 插件的 AIW 后，可从目标 Git 仓库运行：

```sh
aiw chglog -r HEAD
aiw chglog --help
```

插件会把参数、标准输入输出和退出码转交给下方的独立脚本；原有直接
运行脚本的方式仍然可用。

## 从 Git 提交更新 ChangeLog

`update_changelog.py` 使用 Python 3.7+ 标准库和本机 Git，读取一个提交，更新目标仓库的 `docs/ChangeLog`，格式参考本仓库的 [ChangeLog](../docs/ChangeLog)。默认从当前工作目录自动检测 Git 仓库根目录，也可以使用 `-p/--path` 指定检测目录；无需安装 Python 第三方包。

在仓库根目录运行：

```sh
# 指定一个提交；支持完整或短 hash、tag、分支、HEAD 等单个提交引用
python scripts/update_changelog.py -r HEAD
python scripts/update_changelog.py -r release/v1.7.2

# 不传 -r：输出 LIST，输入编号选择提交
python scripts/update_changelog.py

# 指定目标仓库，-p 也支持仓库中的子目录
python scripts/update_changelog.py -p /path/to/repo -r HEAD
python scripts/update_changelog.py -p /path/to/repo/src

# 从当前仓库的任意子目录调用脚本，自动向上检测仓库根目录
python /path/to/update_changelog.py -r HEAD

# 使用 LLM 汇总上个 ChangeLog 版本之后的变更
python scripts/update_changelog.py -r HEAD --llm
python scripts/update_changelog.py -p /path/to/repo --llm
```

若本机 Python 3 的命令名为 `python3`，请使用 `python3`；Windows 也可使用 `py -3`。

`-p` 接受绝对路径或相对于当前工作目录的路径，含空格的路径需要加引号。脚本通过 `git -C <目录> rev-parse --show-toplevel` 获取仓库根目录，后续提交查询、tag 查询和 ChangeLog 写入均使用同一个目标仓库，并输出检测到的仓库和更新文件的完整路径。检测目录不存在或不属于 Git 工作树时会报错，不回退到脚本所在仓库。Git worktree、嵌套仓库按 Git 检测出的工作树根目录处理。

LIST 按当前 `HEAD` 可达历史从新到旧列出，每页 20 个提交，展示短 revision、提交日期、直接指向该提交的所有本地 tags 和消息标题。tags 显示在日期之后，包含 release 和其他标签；无标签时省略，不显示分支名称。例如：

```text
 1. 2cde36a8  2026-09-01  [tag: release/v1.7.2]  fix(bug):password length limits
```

输入编号选择，`n` 下一页、`p` 上一页、`q` 退出。其他分支上的提交可通过 `-r` 指定。一次生成或更新一个 revision 对应的条目；默认使用该提交消息，`--llm` 则汇总版本区间。`-r` 不接受提交范围。

### 标题与正文规则

- 读取完整 revision、短 revision、提交者日期（committer date，`YYYY-MM-DD`）和完整 commit message，包含多行正文。
- 检查直接指向所选提交的本地 `release/*` 标签，包含可解析为该提交的 annotated tag。存在标签时，取 `release/` 后面的完整内容作为标题，例如 `release/v1.7.2` 对应 `v1.7.2`，保留 `v`。
- 同一提交有多个 release 标签时，按 Git 的 `version:refname` 降序选择第一个，不依赖标签创建时间。不使用祖先提交的标签，也不执行 fetch。
- 没有 release 标签时，以 `日期-短revision` 为标题，例如 `2026-11-19-0bfb0728`。短 revision 至少 8 位，Git 为避免歧义可能输出更多位。
- 正文按现有 ChangeLog 风格缩进四个空格；默认写入原始消息，`--llm` 使用生成的汇总正文。

带标签的输出示意：

```text
v1.7.2
    Git tag: `release/v1.7.2` (`2cde36a8`, 2026-09-01)
    Git commit: `2cde36a823aa882b2d55d59fc549bcada7d8207a`
    fix(bug):password length limits
```

无标签的输出示意：

```text
2026-11-19-0bfb0728
    Git commit: `<完整revision>` (`0bfb0728`, 2026-11-19)
    docs: Set Version to sensitive-data-auditing-and-retention
```

### 更新已有条目

新提交的条目插入文件顶部。已有条目优先通过 `Git commit`、`Current Git commit` 或历史 `Git tag` 行中的 revision 匹配，并在原位置重新生成。没有 revision 元数据的旧条目按标题匹配；release 版本还兼容旧格式中省略 `v` 的标题。

匹配条目的标题、元数据和正文会被当前 Git 信息替换，因此该条目中手工编写的说明也会被重新生成；其他条目保留。重复运行同一提交不会追加重复条目。若后来给该提交打上 release 标签，再次运行会更新原条目的标题。

如果存在多个匹配条目，脚本报错并保留原文件，避免猜测应该覆盖哪一个。新生成条目不会自动按日期重排整个文件。

文件按 UTF-8 处理，保留已有 UTF-8 BOM 及 LF/CRLF 换行风格，通过同目录临时文件替换目标文件。无效 revision、读取失败或取消选择不会更新 ChangeLog。脚本不执行 Git 提交、打标签或构建；只有显式传入 `--llm` 才会启动模型 CLI，该 CLI 使用其已有配置访问模型。

### `--llm` 汇总规则

1. 解析目标仓库现有 ChangeLog 各条目的 revision。兼容 `Git commit`、`Current Git commit` 和旧 `Git tag` 行中的 hash；没有 hash 的旧条目尝试解析标签，包含只写版本标题的 `release/<标题>` 及数字版本的 `release/v<标题>`。
2. 在所选 revision 的祖先历史中，按 `git rev-list --topo-order` 的顺序选择第一个已记录的严格祖先作为上个版本。不会用当前 revision 自身、后续版本或非祖先提交作为基准，也不依赖 ChangeLog 条目的物理排列顺序。合并历史存在多条分支时，“最近”按上述 Git 拓扑遍历顺序确定。
3. 收集 `上个版本..所选revision` 的全部 commit messages（包含多行正文），排除上个版本，包含所选 revision。如果没有可解析的已记录祖先，则明确提示，并收集至所选 revision 的完整可达历史。
4. 收集同一区间每个提交涉及的文件路径并去重，包含删除路径和合并提交与各父提交比较涉及的路径。它是区间内曾涉及的路径集合，包含后来又撤销的变化，不是起止版本间的最终净差异；不读取源码文件内容或 diff 正文。
5. 将数据交给模型生成简体中文 ChangeLog 正文，按相关功能归纳；标题、revision、日期和标签仍由脚本生成。

模型命令按以下顺序选择：

- PATH 中有 `aiw`：使用 `aiw ai --timeout-seconds 660 -`，通过 UTF-8 stdin 传入提示词，在目标仓库根目录执行，以便使用该仓库的 AIW 配置。按 `aiw ai` 的要求，运行环境需有 Node.js 22.12+ 和已配置的 Provider。
- `aiw` 缺失或生成失败时，如果 PATH 中有 `codex`，使用 `codex exec --skip-git-repo-check --sandbox read-only --color never --output-last-message <临时文件> -`。提示词通过 stdin 传入，命令在独立临时目录执行，脚本从最终消息文件读取正文。
- 两者都没有：输出说明，使用所选 revision 最新的原始 commit message，不汇总整个区间。

命令失败、超过 660 秒、输出为空或无法读取时，脚本会打印原因并尝试下一个可用的模型命令。可用命令均未生成正文时，使用所选 revision 的原始消息。Git 数据读取失败时，脚本报错退出。

AIW 的总提示词限制为 65536 个 Unicode 码点。本脚本对两个后端统一使用该上限；完整输入超限时打印说明并回退，不静默截断提交消息或文件清单。生成内容受提交描述质量影响，脚本不把模型输出当作测试或部署结果。

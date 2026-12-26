# CLI plugins

## Purpose

为 AIW 提供 plugins 扩展

## Requirements

### Requirement: Local package plugin

AIW MUST expose the pkg plugin through the existing manifest/Python mechanism.
It MUST share the local package engine with build.py install, without changing
existing skills/plugin discovery or project/user-level Skill installation rules.
See aiw-packages/spec.md for its local install/remove/purge and package contract.

### Requirement: Built-in and plugin dispatch

The `say`, `ai-gen-index`, and `ai-code-index` commands MUST dispatch from
the main AIW executable ahead of same-name plugins. Code indexing MUST use
the embedded scripts and existing Python runtime selection. The SQLite and
generated index formats MUST remain compatible.

The built-in auxiliary commands research, prototype, edit-article and teach
MUST dispatch before same-name plugins and expose their own local help.
Their conversations and course artifacts are independent of Issue/FD state;
the detailed contract is in auxiliary-chat/spec.md.

AIW MUST dispatch built-in commands before external plugins. Unknown commands
MUST resolve through the `aiw-<name>` plugin convention. The removed `aiw wf`
command MUST NOT be advertised as available. Numbered FD worktrees MUST be
managed through `aiw git wt` in the `aiw-git` plugin, which directly creates
and records worktrees and provides status, commit, local-merge, and list
operations. No standalone `aiw wt` command is provided.

`aiw git wt delete <fd-id>` MUST remove only the conventional `.wt/<FD-ID>`
worktree registered on `feature/<FD-ID>` and that local branch. Worktree removal
MUST NOT force away uncommitted changes. If either resource is absent, the
command MUST report it and continue with the other resource. Workspace metadata
may be removed after cleanup succeeds; FD receipts MUST be retained.
`aiw git wt sync <fd-id> [branch]` MUST merge the primary worktree's current
local branch, or the named local branch, into the recorded FD worktree.
`aiw git wt cherry-pick <fd-id> <commit-id>` MUST cherry-pick the resolved
commit into the recorded FD worktree. Both commands MUST reject a dirty or
already conflicted FD worktree before starting and preserve Git recovery state
when an operation conflicts.

#### Scenario: Call an FD worktree command

- **WHEN** a user runs `aiw git wt add FD-001` or another supported `aiw git wt`
  operation
- **THEN** the plugin resolves the FD workspace record and performs that
  operation without creating or requiring a Task

#### Scenario: Delete an FD worktree and branch

- **WHEN** a user runs `aiw git wt delete FD-001`
- **THEN** the plugin removes the registered `.wt/FD-001` worktree and
  `feature/FD-001` branch when present, reporting an absent resource and
  continuing with the other one
- **AND** it preserves the worktree and branch if Git refuses safe removal
- **AND** it retains FD receipts

#### Scenario: Sync from a local branch

- **WHEN** a user runs `aiw git wt sync FD-001` or
  `aiw git wt sync FD-001 release`
- **THEN** the plugin merges the primary worktree's current branch or the named
  local branch into the recorded FD worktree
- **AND** it leaves merge conflicts available for resolution in that worktree

#### Scenario: Cherry-pick a commit

- **WHEN** a user runs `aiw git wt cherry-pick FD-001 <commit-id>`
- **THEN** the plugin resolves a commit object and cherry-picks it into the
  recorded FD worktree
- **AND** it leaves any conflict state available for recovery there

#### Scenario: Removed Task workflow command

- **WHEN** a user invokes the removed `aiw wf` command
- **THEN** AIW does not advertise it as a supported command

### Requirement: Manage ordinary Git worktrees without an FD

The Git plugin MUST extend `aiw git worktree` with exactly `new`, `status`,
`diff`, `save`, `sync`, `merge` and `delete` for ordinary linked worktrees.
It MUST NOT register the former top-level names or `wt-*` shortcuts.
The FD interface remains `aiw git wt`. Worktrees created by native Git are supported.
Each command that takes a target MUST accept a registered worktree root path or a local branch
name. A relative path is relative to the invoking directory. The commands
MUST reject ambiguous matches, the primary checkout, unregistered targets,
detached or locked targets and the reserved FD worktree paths and branches.
Directory aliases MUST be resolved when checking for ambiguous targets.
These commands MUST NOT require or create FD records. When index flags such
as assume-unchanged or skip-worktree can hide local contents, synchronization
and removal MUST preserve those files. Squash delivery MUST reject overlapping
primary edits without clearing the flags.

#### Scenario: Preserve native worktree commands

- **WHEN** the first argument after `aiw git worktree` is absent or does not exactly match an extension
- **THEN** the plugin MUST forward the complete argument list to `git worktree`, including native and unknown commands, options and help flags
- **AND** the plugin MUST preserve the invoking directory, standard streams and Git exit code
- **AND** invalid arguments to a recognized extension MUST fail locally without retrying as a native command.

#### Scenario: Create and inspect an ordinary worktree

- **WHEN** `aiw git worktree new <branch> <path>` runs
- **THEN** the plugin creates a branch from HEAD or `--base REV`, or checks out a local branch with `--existing`
- **AND** `--move-changes` keeps a safety stash when transferring local edits.

- **WHEN** `aiw git worktree status <target>` runs
- **THEN** it shows the target, the primary branch, ahead and behind counts, local changes and a warning for potentially hidden files.

- **WHEN** `aiw git worktree diff <target>` runs
- **THEN** it shows committed changes from the merge base with the primary HEAD to the target HEAD, optionally as `--stat` or `--name-only`
- **AND** neither inspection command may change the checkouts, indexes or branch tips.

#### Scenario: Save and synchronize an ordinary worktree

- **WHEN** `aiw git worktree save <target> "<message>"` succeeds
- **THEN** tracked changes and non-ignored untracked files are committed only in the target
- **AND** unresolved conflict entries MUST prevent automatic staging and committing.

- **WHEN** `aiw git worktree sync <target> [branch]` runs
- **THEN** Git merges the given local branch, or the primary checkout's current branch by default, into the clean target
- **AND** a conflict MUST remain in the target for resolution.

#### Scenario: Squash to the current primary branch

- **WHEN** `aiw git worktree merge <target>` delivers a clean target
- **THEN** the primary checkout MUST receive one squash commit with the original primary HEAD as its sole parent
- **AND** unrelated local changes and staging MUST be preserved and excluded from the commit
- **AND** overlapping local edits MUST stop delivery before checkout
- **AND** cleanup MUST verify the resulting tree, parent and `Worktree-Source` against the source commit before removing the worktree and branch
- **AND** retrying a verified delivery with the same source MUST NOT create another squash.

#### Scenario: Delete an ordinary worktree

- **WHEN** `aiw git worktree delete <target>` runs
- **THEN** both the worktree and branch MUST be retained if the target commit is not an ancestor of the primary checkout's current HEAD
- **AND** uncommitted, untracked or ignored files MUST prevent removal
- **AND** a successful operation removes the specified worktree and its local branch.

### Requirement: 代码索引按仓库完整导入

`aiw ai-code-index scan` 和 `update` 在替换某个仓库的检索记录前，MUST 确认该仓库
`.ai/` 中的 `symbols.jsonl`、`apis.jsonl` 和 `files.jsonl` 都存在且可完整解析。
零字节文件表示该类记录为空。每一行都必须是包含非空 `file` 的 UTF-8 JSON 对象。
符号记录还需要非空 `name`，API 记录还需要非空 `path`。

#### Scenario: 缺失或损坏的索引不覆盖旧记录

- **WHEN** 仓库目录不可用、指定的生成器失败、缺少任一索引文件或记录格式错误
- **THEN** 命令 MUST 报告失败并保留该仓库的旧检索记录
- **AND** `update` MUST 继续处理其他已登记仓库，并在处理结束后返回非零状态

#### Scenario: 有效空索引清除过期记录

- **WHEN** 三份索引文件都存在且均为零字节
- **THEN** 成功导入后，该仓库的检索记录 MUST 为空，其他仓库不受影响

### Requirement: Guided Git patch creation and application

`aiw git patch create FILE.patch` MUST export tracked staged and unstaged changes as a binary-capable patch and a companion Markdown guide with a change summary. `--staged` and `--worktree` MUST restrict the source to that respective diff. It MUST NOT silently include untracked files or overwrite an existing patch or guide. Empty diffs MUST fail clearly.

Repeatable `--include-untracked PATH` MUST add only matching untracked files under Git's standard ignore rules. An ignored file MUST be excluded even when explicitly named. Overlapping selections MUST be deduplicated. It MAY augment the default or `--worktree` diff. With `--untracked-only`, at least one path is required and only the selected new files MUST be exported. Both options MUST preserve the Git index and MUST be rejected with `--staged` or a commit range. `--untracked-only` MUST also be rejected with `--worktree`. The command MUST fail before writing output if the tracked diff and untracked selection affect the same path, or if the selection contains a directory symlink, embedded Git repository, or special file.

`--from A --to B` MUST accept two commit IDs or branch refs, resolve each to a fixed commit ID, and export the direct A-to-B tree diff. Both options MUST be supplied together and MUST NOT be mixed with `--staged` or `--worktree`. The companion guide MUST record both input refs and resolved IDs. Invalid refs MUST fail before writing output.

`aiw git patch apply FILE.patch` MUST check applicability before applying to the working tree. A failed check MUST NOT run the apply step; the command MUST report the Git error and recovery advice, including an already-applied hint when a reverse check succeeds. The command MUST NOT automatically stage, commit, use three-way merge, or accept partial application.

#### Scenario: Export selected new files with ignore rules

- **WHEN** a user runs `aiw git patch create new.patch --untracked-only --include-untracked src/new`
- **THEN** the patch adds the non-ignored untracked files under `src/new` and preserves the index

#### Scenario: Create a patch with guidance

- **WHEN** a user exports current changes or selects staged or unstaged changes
- **THEN** AIW writes the selected binary-capable diff and a companion usage and recovery guide without overwriting existing files

#### Scenario: Apply a patch that does not match

- **WHEN** a user applies a patch and Git's applicability check fails
- **THEN** AIW leaves the repository untouched by the apply step, reports the error, and suggests how to inspect or recover

#### Scenario: Export changes between two refs

- **WHEN** a user runs `aiw git patch create transfer.patch --from A --to B` with commit IDs or branches
- **THEN** AIW writes the direct A-to-B diff and records both fixed commit IDs in the guide, without including unrelated worktree changes

### Requirement: AI-assisted Git commands

`aiw git aic` MUST stage all changes, generate a concise Conventional Commit
message using the configured CZ text provider, and pass that message to
`git commit -F -` only after successful generation. Generation or Git failure
MUST return a non-zero result; generation failure MUST NOT run `git commit`.
`aiw git air` MUST review only the staged diff and MUST NOT modify repository
state. `aiw git aib [--base REF]` MUST summarize the commit history in
`BASE..HEAD`, defaulting to `main`, and include changed file statuses and a
short change summary from `merge-base(BASE, HEAD)..HEAD`. It MUST include at
most 8,000 characters of changed-file entries and
at most 12,000 characters of diff content; omitted content MUST be marked, and
the prompt MUST tell the model not to infer omitted details. `aib` MUST NOT
modify repository state. All three commands MUST use the CZ provider
configuration and fallback behavior.

#### Scenario: Generate a commit message

- **WHEN** a user runs `aiw git aic` with changes present
- **THEN** AIW stages all changes, asks a configured CZ provider for a
  Conventional Commit message, and commits only after receiving non-empty text

#### Scenario: Review staged changes

- **WHEN** a user runs `aiw git air` with a staged diff
- **THEN** AIW prints the review response and leaves the index, worktree, and
  commit history unchanged

#### Scenario: Summarize branch history

- **WHEN** a user runs `aiw git aib` or supplies `--base REF`
- **THEN** AIW summarizes one-line commits from `main..HEAD` or `REF..HEAD`,
  includes bounded changed-file and diff context, marks omitted content, and
  does not change repository state

### Requirement: 鎻掍欢鍙戠幇涓庡瓙杩涚▼缁撴灉

鎻掍欢鍙戠幇 MUST 鎼滅储鍙墽琛屾枃浠舵梺鍜屽綋鍓嶇洰褰曠殑 plugins锛堝惈涓€绾у瓙鐩綍锛夛紝浠ュ強 PATH 涓婂尮閰嶅悕绉扮殑鍊欓€夛紝骞舵寜鎵╁睍鍚嶄紭鍏堢骇閫夊彇銆傛墽琛?MUST 浣跨敤瀵瑰簲瑙ｉ噴鍣ㄦ垨鍙墽琛屾枃浠讹紝杩炴帴鏍囧噯杈撳叆杈撳嚭锛屽苟灏嗗惎鍔ㄩ敊璇垨闈為浂閫€鍑轰綔涓哄け璐ュ弽棣堛€?

#### Scenario: 鎻掍欢鍚姩澶辫触

- **WHEN** 鎻掍欢瑙ｉ噴鍣ㄤ笉瀛樺湪鎴栧瓙杩涚▼鏃犳硶鍚姩
- **THEN** AIW 鎶ュ憡鎵ц閿欒锛岃€屼笉鏄妸璋冪敤瑙嗕负鎴愬姛銆?

### Requirement: 鍩虹鍒濆鍖栦笌鍙€夎缃?

init MUST 鍒涘缓 OpenSpec銆乀ask 杩愯鐩綍銆佸伐浣滄爲鍙婄浉鍏虫寚浠ょ洰褰曪紝骞朵粎鍦ㄧ己澶辨椂鐢熸垚鍩虹鎸囦护鏂囦欢銆傚彲閫?prompts 鍚屾鎸夋樉寮忛€夐」鎵ц锛涘畼鏂?setup 鎻掍欢涓嶅彲鐢ㄦ垨澶辫触 MUST 缁欏嚭鎻愮ず骞跺厑璁稿熀纭€鍒濆鍖栦繚鐣欍€?

#### Scenario: 宸叉湁椤圭洰鎸囦护

- **WHEN** 鎵ц鍩虹 init 涓斿熀纭€鎸囦护鏂囦欢宸茬粡瀛樺湪
- **THEN** write-if-missing 璺緞涓嶈鐩栬鏂囦欢銆?

#### Scenario: 瀹樻柟 setup 涓嶅彲鐢?

- **WHEN** 鏈烦杩?setup锛屼絾鏃犳硶鍙戠幇鎴栬繍琛屽畼鏂规彃浠?
- **THEN** 绯荤粺鎶ュ憡璇ユ儏鍐碉紝缁х画淇濈暀宸插畬鎴愮殑鍩虹鍒濆鍖栥€?

### Requirement: ask 鐨勭郴缁熸彁绀轰笌璺緞杈圭晫

ask MUST 鎸夊懡浠よ鏂囨湰銆佸懡浠よ鏂囦欢銆佷釜浜?`~/.aiw/ask/config.toml` 鐨勯『搴忚В鏋愮郴缁熸彁绀恒€傛樉寮忓懡浠よ鏂囦欢鍙洿鎺ユ巿鏉冭鍙栵紱涓汉閰嶇疆寮曠敤鐨勫閮ㄦ枃浠?MUST 閫氳繃宸ヤ綔鍖恒€佷釜浜?ask 鐩綍銆乤llow-path 鎴栦氦浜掔‘璁よ幏寰楄鍙€?

#### Scenario: 闈炰氦浜掕鍙栧閮ㄩ厤缃枃浠?

- **WHEN** 閰嶇疆寮曠敤鐨勭郴缁熸彁绀烘枃浠朵綅浜庨粯璁よ寖鍥村锛屼笖娌℃湁 allow-path
- **THEN** 闈炰氦浜掕皟鐢ㄨ繑鍥炴巿鏉冮敊璇紝涓嶉潤榛樿鍙栬鏂囦欢銆?

### Requirement: ask 鐨勭粨鏋勫寲缁撴灉

ask MUST 鍚戝叡浜?AI 灞傝姹?ReadOnly 妯″紡骞舵牎楠屽搷搴?schema_version銆乻tatus銆乧apability 鍜?safety 绛夊凡瀹炵幇瀛楁銆傛棤鏁?JSON銆佹棤鏁堢姸鎬佹垨缂哄皯蹇呴渶瀵硅薄 MUST 淇濆瓨閿欒璁板綍骞惰繑鍥炲け璐ャ€?

#### Scenario: 杩斿洖鏃犳晥鍥炵瓟

- **WHEN** 妯″瀷杈撳嚭鏃犳硶閫氳繃 ask 鍝嶅簲鏍￠獙
- **THEN** 绯荤粺淇濈暀璇婃柇锛屼笉鑳藉皢鏃犳晥鍐呭鎵撳嵃涓烘甯告垚鍔熷洖绛斻€?

### Requirement: cz 鐨勬殏瀛樺尯涓庡闃?

cz MUST 鍦ㄧ敓鎴愭彁浜よ崏绋垮墠瑕佹眰瀛樺湪 staged changes銆傚畠 MUST 鏀寔 LLM 鑽夌鎴栦氦浜掑悜瀵硷紝骞舵妸鑽夌浜ょ粰 ReviewAndCommit 娴佺▼鍚庡啀璋冪敤鎻愪氦鍑芥暟銆?

#### Scenario: 娌℃湁鏆傚瓨鏀瑰姩

- **WHEN** staged changes 涓虹┖
- **THEN** cz 杩斿洖闇€瑕佸厛 git add 鐨勯敊璇紝涓嶇敓鎴愭彁浜ゃ€?

### Requirement: Git export 瀵煎嚭鎻愪氦寮曠敤

git export MUST 璋冪敤 `git archive --format=zip` 瀵煎嚭鎸囧畾 Git ref锛屾湭鎸囧畾鏃朵娇鐢?HEAD銆傚鍑哄唴瀹?MUST 鏉ヨ嚜璇ュ紩鐢ㄧ殑鎻愪氦鏍戯紝鑰屼笉鏄湭鎻愪氦鐨勫伐浣滃尯淇敼銆?

#### Scenario: 瀵煎嚭榛樿寮曠敤

- **WHEN** 涓嶆寚瀹?ref 鎵ц export
- **THEN** 瀵煎嚭褰撳墠 HEAD 鐨勫唴瀹广€?

#### Scenario: 鎸囧畾鍏朵粬鍒嗘敮銆佹爣绛炬垨鎻愪氦

- **WHEN** 鎻愪緵鍙В鏋愮殑 Git ref
- **THEN** 瀵煎嚭璇?ref锛屾棤闇€鎶婂伐浣滃尯鍒囨崲鍒拌鍒嗘敮銆?

### Requirement: Git merge-to uses an isolated worktree

The Git plugin MUST provide `merge-to <target_branch> [source_branch]` and
`merge-to --new <new_branch> <source_branch1> [source_branch2 ...]`.
Both modes MUST accept one optional `--push` before or after branch arguments.
Duplicate --push and unknown options MUST be rejected before Git state changes.
The invoking checkout, working files, and index MUST remain unchanged.
Sources MUST be validated before mutation; the command MUST NOT fetch and MUST
NOT push unless --push is present.

#### Scenario: Merge into an existing target

- **WHEN** the target is an existing local branch not checked out in any worktree
- **THEN** the plugin checks it out in a unique temporary worktree outside the invoking workspace and merges the explicit source, or the current branch when omitted.
- **AND** detached HEAD without an explicit source is rejected before mutation.

#### Scenario: Create a target from several sources

- **WHEN** `--new` names a nonexistent local target and one or more valid source branches
- **THEN** the target starts at the first source commit and the remaining sources merge sequentially.
- **AND** sources may be local or already available remote-tracking branches.

#### Scenario: Preserve an existing checkout

- **WHEN** an existing target is checked out in any worktree, including the invoking workspace
- **THEN** the command rejects the operation before mutation and reports that worktree path.

#### Scenario: Success and recovery

- **WHEN** all merges succeed
- **THEN** the temporary worktree is removed without force.
- **WHEN** a merge fails or is interrupted
- **THEN** the command returns failure, retains the worktree, and reports its absolute path and recovery commands.
- **AND** earlier successful merges and any newly created target remain; no automatic reset or abort occurs.
- **WHEN** worktree cleanup fails
- **THEN** the command returns failure and reports the remaining recovery path.

#### Scenario: Push the target after successful local completion

- **WHEN** --push is present and all source merges, temporary worktree removal and temporary directory cleanup succeed
- **THEN** the command pushes once to origin with the explicit `refs/heads/<target>:refs/heads/<target>` refspec.
- **AND** it MUST NOT force-push, follow tags, push submodules or set upstream configuration.
- **AND** --new with a single source is eligible after the same cleanup boundary.
- **WHEN** a merge, checkout or cleanup fails
- **THEN** the command MUST NOT push.

#### Scenario: Push failure preserves successful local merges

- **WHEN** the push returns a nonzero exit code
- **THEN** the command returns that exit code and reports that the local merges are retained.
- **AND** it MUST NOT retry, reset the target, repeat merges or recreate the cleaned worktree.
- **WHEN** push is interrupted or cannot start
- **THEN** the command returns failure and the already-reported successful local merges remain.


## 瀹炵幇渚濇嵁

- [涓诲叆鍙(../../../src/cmd/aiw/main.go)銆乕Task 鍒嗘淳](../../../src/internal/commands/task/command.go)銆?
- [鎻掍欢鍙戠幇](../../../src/internal/plugin/discover.go)銆乕鎻掍欢鎵ц](../../../src/internal/plugin/exec.go)銆乕鍒濆鍖朷(../../../src/internal/commands/task/init.go)銆?
- [ask 閰嶇疆](../../../src/internal/commands/ask/config.go)銆乕璺緞绛栫暐](../../../src/internal/commands/ask/path_policy.go)銆乕闂瓟鎵ц](../../../src/internal/commands/ask/command.go)銆?
- [cz](../../../src/plugins/aiw-cz/aiw-cz.py)；[Git export](../../../src/plugins/aiw-git/git-export.py)。

%% ReadOnly 鏄紶缁?provider 鐨勬墽琛岄厤缃紱澶栭儴 CLI 鐨勫疄闄呮枃浠惰闂殧绂讳粛鍙栧喅浜庡叾瀹炵幇锛宎llow-path 涓嶈兘琚硾鍖栦负鎵€鏈夊悗绔殑涓ユ牸璇诲彇鐧藉悕鍗曘€?

### Requirement: Manifest-based plugin discovery

A plugin package directory MAY contain `plugin.toml` with `schema = 1` and one or more `[[plugins]]` entries. Each entry MUST define a unique lowercase command `name` and a non-empty `description`. It MAY define multiline `help`, a package-relative `entrypoint`, and a `startup` mode from `auto`, `exec`, `python`, `node`, `typescript`, `bash`, or `powershell`.

When a package directory has no manifest, discovery MUST preserve the existing filename and extension behavior. When a manifest exists, its entries define the commands for that package. An omitted entrypoint MUST use the existing `aiw-<name>` lookup within that package; an omitted startup mode MUST preserve extension and shebang inference. Explicit entrypoints MUST resolve to files inside the package directory. Invalid manifests and unsupported startup modes MUST produce an actionable error that identifies the manifest.

Plugin help listings MUST use manifest names and descriptions. `aiw help <name>` MUST display non-empty manifest help; otherwise it MUST retain the existing plugin `-h` behavior. PATH plugin lookup, directory search order, argument forwarding, environment, standard streams, and exit status MUST remain compatible.

Ordinary explicit-entrypoint paths MUST NOT require Windows directory case enumeration
after a complete no-link ancestor inspection. Directory and entrypoint resolution
MUST use consistent absolute paths. Any symlink, junction-like irregular type or
other nonordinary component MUST retain physical resolution or fail closed;
resolution errors MUST NOT fall back to unchecked lexical paths. Existing physical
containment, missing/unreadable path and directory-entrypoint rejection remain mandatory.
The resolver MUST explicitly follow readable symlink and junction targets, including
Windows junction ancestors reported as ModeIrregular. After substituting a link
target it MUST inspect the target components in order, bound link traversal to 255 and reject
volume-relative targets. Unreadable or unsupported irregular links MUST fail closed
with path context. A junction installation alias and its physical target MUST yield
the same contained entrypoint; an entrypoint link escaping that root MUST be rejected.
Relative link targets and their `..` components MUST be processed against the
already resolved physical parent. They MUST NOT be lexically cleaned across
unresolved symlinks or junctions before physical traversal.

#### Scenario: Discover multiple commands from one package

- **WHEN** one package manifest declares multiple plugin entries
- **THEN** AIW discovers each command by its declared name and uses its description and help in help output

#### Scenario: Preserve legacy packages

- **WHEN** a package directory has no `plugin.toml`, or a matching manifest entry omits its entrypoint or startup mode
- **THEN** AIW uses the existing filename lookup and/or extension and shebang startup inference

#### Scenario: Reject invalid manifest configuration

- **WHEN** a manifest is malformed, contains duplicate names or an unsupported startup mode, or resolves an entrypoint outside its package
- **THEN** AIW reports the manifest path and configuration error instead of silently applying legacy scanning

#### Scenario: Discover an ordinary Windows plugin directory

- **WHEN** the plugin directory and explicit entrypoint have only ordinary file/directory ancestors
- **THEN** resolve their absolute paths without Windows case-enumeration dependency
- **AND** retain entrypoint containment and file checks
- **WHEN** any component is a link or nonordinary filesystem object
- **THEN** require physical resolution and retain rejection of escaping or unresolved targets

### Requirement: Materialize stage-specific shared Skill methods

Skill installation and synchronization MUST materialize the canonical
skills/workflow-methods.md beside an installed Skill when that entry SKILL.md
declares the reference, using the existing shared-resource copy mechanism.
Independently installed fd-workflow, issue-management, to-spec, fd-review and
code-review MUST not require a sibling Skill directory to read those methods.
This resource MUST NOT be discovered as a standalone Skill or imply execution
of a sibling Skill. Existing scopes, CLI arguments and other resource handling
remain unchanged.

### Requirement: Materialize optional shared testing methods

Installation/synchronization MUST copy canonical skills/testing-methods.md
beside each Skill that declares it in SKILL.md, using the existing shared
resource mechanism. fd-workflow, tdd, fd-test and fd-review MUST be able to
read that method without a sibling directory. This is an internal resource
declaration, not a new standalone Skill, command, flag or execution permission.


### Requirement: Share intake and design methods without duplicate entries

Domain clarification, decision dependencies and intake queue methods MUST be
sections of the existing shared workflow-methods.md resource. Standalone
domain-modeling and triage entries MUST declare it literally in SKILL.md so
existing installation materializes it without a sibling Skill dependency.
Issue/FD entries already declaring that resource MUST use only needed sections.
Snapshot domain-modeling MUST remain usable from its injected entry contract
without loading supporting files. The source/project wayfinder entry and
installed index item are retired; no thin alias or CLI argument is introduced.
Existing external maps, historical evidence and user-level installs are untouched.

### Requirement: Installed dotenv process defaults

Before any aiw command dispatch, including help/version and plugin discovery, aiw
MUST load only .env in the directory returned for its executable. A missing file
MUST be harmless; other load/expansion/export failures MUST stop dispatch with a
contextual error without logging values or file contents. Startup MUST NOT search
cwd/parent directories, AIW_ROOT overrides or profile files for this file.

Existing process variables, including empty values, MUST take priority during both
expansion and export. Windows defaults MUST honor case-insensitive environment
keys. The existing Go Loader quoting/export/expansion syntax and UTF-8 BOM files
MUST be supported; cycle failures MUST be returned as errors rather than panics.
Parsing MUST NOT execute shell commands. Other Loader users retain their ordinary
file-overlay semantics.

Built-ins and plugins launched through aiw MUST receive the effective environment
before use. Existing engine-owned invocation metadata, working directory, arguments
and streams MUST remain unchanged. Direct standalone plugin invocation does not run
this loader. build.py retains its separate checkout .env behavior.

Installed defaults are process environment and therefore precede the existing Go
LLM dotenv fallback maps; explicit LLM config precedence remains. Existing consumers'
empty-value fallback rules are not changed by preserving empty process variables.

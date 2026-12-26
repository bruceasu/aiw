# AIW Say

AIW Say translates text supplied as one argument, UTF-8 on stdin, from the system clipboard, or through an optional Zenity dialog. Plain CLI use writes only the completed translation to stdout and leaves the clipboard unchanged unless `--copy` is requested.

## Installation and configuration

`aiw say` is built into the main AIW executable. The `aiw-main` package puts
the sample configuration, profiles and hotkey scripts under `say/`.

Use the `aiw.toml` beside the AIW executable and add the desired settings from
`say/aiw.toml.example`. If the main file has no Say settings, AIW uses an
existing `plugins/aiw-say/aiw.toml`. Use `--config PATH` to select a specific
file. Set the model and provider for your account. Provider credentials come
from the environment.

## Profiles

Copy any desired sample from `say/profiles/` to the user's profile directory. Copy only when the destination does not already exist; AIW Say does not create or overwrite user profile files.

- Windows: `%APPDATA%/aiw/profiles/<name>.toml`
- Linux/WSL: `$XDG_CONFIG_HOME/aiw/profiles/<name>.toml`, or `~/.config/aiw/profiles/<name>.toml` when XDG is unset

For example, copy `say/profiles/ja-business.toml` to the matching user profile directory, then run:

```text
aiw say --profile ja-business "明日の会議を確認してください"
```

Settings merge in this order: built-in defaults, installation `aiw.toml`, selected profile, then explicitly supplied CLI values. Supported profile fields are `source`, `target`, `mode`, `style`, `polite`, `profanity`, `simplify`, `provider`, `model`, and `timeout`.

## Options

```text
aiw say [options] [text]
```

- `-t, --target`: `zh`, `ja`, or `en` (default `ja`)
- `-s, --source`: `auto`, `zh`, `ja`, or `en` (default `auto`)
- `--mode`: `realtime` or `written`
- `--style`: `spoken`, `teams`, `letter`, `document`, or `article`
- `-p, --polite`: `casual`, `polite`, or `formal`
- `--simple`: use simpler wording while preserving the source meaning
- `--profanity`: `mask`, `soften`, or `preserve`
- `--profile`, `--provider`, `--model`, `--timeout`, `--config`
- `--help`, `--version`

Use `--style document` for Markdown and technical documentation. The
translation prompt asks the model to translate explanatory text while
preserving Markdown structure and technical syntax. As with other prompt
instructions, this does not guarantee byte-for-byte preservation or
translation quality.

Choose exactly one input source: one positional text value, stdin, `--clipboard`, or `--dialog zenity`. Empty input, source conflicts, malformed TOML, missing profiles, missing API credentials, invalid CLI options, and failed or incomplete API responses return a non-zero exit status and write diagnostics to stderr. Invalid values for recognized configuration settings fall back to the lower-precedence value, then to the built-in default; unknown keys are ignored. The CLI buffers the complete response before writing it.

## Clipboard and dialogs

```text
aiw say --clipboard -t ja --copy
aiw say --dialog zenity -t en
```

`--clipboard` reads plain text. `--copy` writes only a successful translation; ordinary CLI use never changes the clipboard. A translation or provider failure leaves the original clipboard untouched. Clipboard access errors return a non-zero status.

- Windows uses the native Unicode clipboard API. No clipboard tools are needed for ordinary CLI use.
- Wayland Linux uses `wl-paste` and `wl-copy`. X11 uses the read/write pair from `xclip` or `xsel`. The matching tools are required only when clipboard flags are used.
- WSL uses Windows PowerShell (`powershell.exe` or `pwsh.exe`) through enabled Windows interop for clipboard reads and writes. The adapter passes text as UTF-8 through process streams; `clip.exe` is not used for reads.
- `--dialog zenity` requires Zenity and a graphical session. Windows needs a user-installed native `zenity.exe` on `PATH`. Linux and WSL need Linux Zenity; WSL also needs WSLg or a configured X display. Input cancellation ends before a provider request. A successful dialog translation is copied, then shown in a result window.

The dialog result window can be closed after the translation has been copied; that close is reported as a non-zero dialog-cancel result. A missing dialog or display does not affect headless CLI use.

## AutoHotkey v2 shortcuts

The package installs `aiw-say-hotkeys.ahk` and `aiw-say-hotkeys.ps1` in
`say/` below the AIW executable directory. Run the AHK script with AutoHotkey v2:

| Shortcut | Action |
| --- | --- |
| Ctrl+Alt+J | Translate clipboard to Japanese |
| Ctrl+Alt+E | Translate clipboard to English |
| Ctrl+Alt+B | Use the `ja-business` profile |
| Ctrl+Alt+T | Open `aiw say --dialog zenity` |

J/E/B pass UTF-8 text through process stdin and wait for the CLI status. They copy a result only after success and only if the clipboard still contains the text captured before translation. If the user copies something else while a translation runs, the new clipboard contents are kept. Text is not included in process arguments.

## Troubleshooting

- `model is required`: set `[say.llm].model` or pass `--model`.
- `OPENAI_API_KEY is required`: set the key in the process environment.
- `profile does not exist`: check the platform directory and the profile name; names allow letters, numbers, `_`, and `-` only.
- `option ... is not implemented`: file, output-file, and pair modes are outside this release.
- `clipboard access requires ...`: use the matching Linux clipboard tools in an active display session, or enable Windows interop in WSL.
- `Zenity is unavailable`: install the platform executable and start a supported graphical session; ordinary CLI commands do not require Zenity.
- `OpenAI rate limit reached`: wait and retry after checking API account limits.

The deterministic mock-provider scenarios are in `tests/test_fd036_say_blackbox.py`. They require a compiled executable path in `AIW_SAY_BIN`; their execution is governed by the repository's independent Tester authorization process.

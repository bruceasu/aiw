# Universal Ctags

AIW bundles the unmodified x64 programs for Windows and Linux from Universal Ctags. Both use source revision `ab95af198f8eaeb6d50dc96e3adf52e769d3e5f0`. The generator uses the bundled program by default and falls back to its Python parser when needed. Use `--symbols builtin` to skip Ctags. The generator uses JSON output and ignores user and repository Ctags options.

| File | Version and upstream source | SHA-256 of file |
| --- | --- | --- |
| `windows-amd64/ctags.exe` | [Windows release p6.2.20260920.0](https://github.com/universal-ctags/ctags-win32/releases/tag/p6.2.20260920.0) | `1db08b7b4777b81770c6521da2ff0e776bc0f7b12f6dc642461efea32387ab8f` |
| `linux-amd64/ctags` | [Linux release 2026.09.16](https://github.com/universal-ctags/ctags-nightly-build/releases/tag/2026.09.16%2Bab95af198f8eaeb6d50dc96e3adf52e769d3e5f0) | `92572584ec4502c54634bf4d63ff82c57f228241eb301411236e00d1dec9752a` |
| `ctags-ab95af1.tar.gz` | [Matching upstream source](https://codeload.github.com/universal-ctags/ctags/tar.gz/ab95af198f8eaeb6d50dc96e3adf52e769d3e5f0) | `cb1cded13468dca8ca2e84b8749de0d64b7a71cc6f691ff140bf312ae24beec5` |

The Windows binary was taken from the local Universal Ctags distribution with its original license directory. The Linux binary was extracted from `uctags-2026.09.16-linux-x86_64.release.tar.xz`, archive SHA-256 `2931931737ae357e5d0811e65143a04b2313a1810e25cf1872412830ed51df2a`.

Universal Ctags is licensed under GPL version 2 or later. Each platform directory includes the upstream license. The Linux notices also include the upstream build receipt and dependency recipes with source locations and checksums. Build instructions are maintained by the [Windows build project](https://github.com/universal-ctags/ctags-win32/tree/p6.2.20260920.0) and the [Unix build project](https://github.com/universal-ctags/ctags-nightly-build).

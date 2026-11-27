# FD-119: Expose changelog updater as an AIW plugin

**Status:** Complete
**Revision:** 2
**Priority:** Medium
**Review policy:** Self
**Evidence policy:** Markdown

## Problem

The changelog updater is available as a standalone script under
`src/plugins/aiw-chglog`, but it is not discoverable through AIW's plugin
dispatch. Users cannot invoke it as `aiw chglog`.

## Solution

Add an AIW Python plugin manifest and a thin launcher that forwards all
arguments, standard streams, and the child exit code to the existing updater.
The package collector discovers manifest-backed plugin directories
automatically, so no package-list change is needed.

## Scope

Scope: `src/plugins/aiw-chglog` manifest, launcher, and usage documentation.
Preserve standalone invocation and updater behavior. Exclude changes to the
changelog algorithm, package collector, dependencies, tests, and release output.

## Work items

- [x] 1.1 Add plugin manifest and forwarding launcher for `aiw chglog`.
- [x] 1.2 Document AIW invocation and statically verify package discovery inputs.

## Acceptance

`aiw chglog [options]` runs the existing updater with its arguments and current
working directory intact; stdout, stderr, and exit status are preserved. The
existing standalone script remains usable. The source package is included by
the manifest-based plugin collector.

## Verification

- Python in-memory compile-only and final diff inspection passed for the
  launcher and updater. No bytecode artifact was written.
- Static inspection confirmed `build.plugin_targets()` includes every
  `src/plugins/aiw-*` directory with `plugin.toml`, and
  `scripts/package_definitions.plugin_entries()` packages the complete plugin
  directory. No collector changes are needed.
- Review policy: Self; the change adds one discoverable plugin entry without
  changing the updater contract or shared plugin interfaces.
- Did not run the updater, tests, package build, or runtime discovery.
- The FD-118 runtime receipt collision was preserved; this work was allocated
  and archived as FD-119.
- Use Independent for material interface, permission, persistence, concurrency
  or cross-module effects, uncertain impact, or an explicit review request.
- FD-118 runtime receipts referenced another design file; they were preserved untouched. This work was reallocated to FD-119 before archival.

## TODO

FD-119 is archived Complete. Git staging/commit remains incomplete because
`git add -- src/plugins/aiw-chglog docs/features/archive/FD-119` was denied when
Git could not create `.git/index.lock`; no Git write was retried.

## Sources

- Issue: none

Link relevant specs and evidence used for decisions.
- `openspec/specs/cli-and-plugins/spec.md`

**Completed:** 2026-11-27

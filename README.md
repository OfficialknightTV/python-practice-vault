<p align="center">
  <img src="assets/mbani/MBANI_ICON_METALLIC_TRANSPARENT.svg" width="105" alt="MBANI icon">
</p>

# Python Practice Vault

Local Python tools for organizing learning repositories, generating learning metadata, and managing per-project environments.

**Status:** automation prototype. The tracked dependency manager identifies itself as V6; the learning system is V3. This repository contains management tools, not 138 original projects or a validated AI evaluation system. Earlier repository counts describe a local collection and are not a reproducible count of this checkout.

## Reviewer guide

- `download_projects.py`: GitHub discovery and cloning with a manifest and selection limits.
- `sort_projects.py`: heuristic classification and a preview/apply workflow.
- `learning_system.py`: learning metadata and progress files for sorted repositories.
- `dependency_manager.py`: discovery, environment setup/checking, reports, and maintenance menus.
- `undo_sort.py`: sorting recovery helper; inspect its manifest assumptions before use.

The tools use file-based reports and metadata. Downloaded repositories retain their own authorship and licenses; their presence is not a claim of authorship or completed learning. AI-assisted development is acknowledged in the historical notes.

## Setup and safe inspection

Use Python 3.10 or newer and Git. GitHub discovery uses the GitHub HTTP API; an optional `GITHUB_TOKEN` environment variable authenticates requests. Never commit its value. Start in a disposable clone:

```sh
python dependency_manager.py --help
python learning_system.py --help
python sort_projects.py --help
python download_projects.py --help
python dependency_manager.py --scan
```

The scan writes local reports but does not install dependencies. A fresh checkout may have no `sorted-projects` collection; that is expected. Review downloaded code and licenses before installation. Package setup may execute third-party build code. Installation needs network access or cached packages; local inspection does not make downloading or setup offline.

Preview sorting with `python sort_projects.py --source projects --destination sorted-projects`; `--apply` performs the operation. Inspect the preview and keep recovery metadata. `python learning_system.py --refresh` creates learning files once sorted projects exist. Run `python dependency_manager.py` for the interactive menu; environment removal and cache-clearing options are maintenance actions, not required setup.

## Testing, status, and limitations

No dedicated automated regression suite is tracked. Syntax compilation and command help are smoke checks only. Dependency setup across arbitrary repositories, recovery, classification quality, and supported Python versions require fixtures and repeatable tests. No measured learning outcomes or benchmark scores are claimed.

Heuristic difficulty labels are not validated assessments. Dependency files are not a complete environment lock. Some operations write reports, move project folders, install packages, or remove selected environments; inspect the chosen operation before running it. A full downloaded collection is not bundled.

Planned improvements: fixture-based tests, reproducible dependency manifests, documented recovery checks, and a license/provenance inventory for downloaded material.

## Documentation precedence

This README describes the inspected code. [Historical README](docs/HISTORICAL-README.md), older documentation files, the curriculum, and PDF guide preserve earlier context and may contain stale V5 labels, local paths, or repository counts. Treat those as history, not current verification. Do not publish local learning logs, environment reports, or third-party source collections without a privacy and rights review.

<p align="center">
  <img src="assets/mbani/MBANI_LABS_WORDMARK_METALLIC_TRANSPARENT.svg" width="540" alt="MBANI Labs">
</p>

# Python Practice Vault

This folder is a progressive, hands-on route from first programs to production-quality Python. It also includes a downloader for public GitHub repositories so that you can study real code locally.

## Start here

1. Install Python 3.12+ and Git.
2. Read [CURRICULUM.md](CURRICULUM.md) and work through one module at a time.
3. Complete each module's project *before* reading similar projects in `projects/`.
4. Run the downloader with a small batch first:

```powershell
python .\download_projects.py --level beginner --per-topic 5
```

5. Scale up when the first batch looks right:

```powershell
python .\download_projects.py --level all --per-topic 25 --max-total 200
```

The downloader only uses GitHub's public search API and `git clone`. It saves a manifest with repository URLs, stars, language, license, topic, and clone status. Re-running it skips repositories already recorded.

## Sort a mixed download folder

If you have repositories all in one folder, preview the automatic grouping first:

```powershell
python .\sort_projects.py --source .\projects
```

Then move them into `sorted-projects\basic`, `sorted-projects\intermediate`, and `sorted-projects\advanced`:

```powershell
python .\sort_projects.py --source .\projects --apply
```

The sorter uses README and project-file keywords, so check its preview before applying it.

## Safety and good study habits

- Treat downloaded code as untrusted: do not run install scripts, `setup.py`, Docker files, or programs until you inspect them.
- Respect each repository's license; the manifest records the license GitHub reports, but verify it in the repository before reusing code.
- Do not commit secrets. Make a fresh virtual environment per project and use `pip install --require-hashes` only when you understand its dependency lockfile.
- Large runs may hit GitHub's unauthenticated search limit. Set `GITHUB_TOKEN` to a personal token with no extra scopes if needed; it is never written to the manifest.

## Suggested study loop

For every repository: read its README, map the entry point, run its tests (if any), change one small behavior, add one test, then rebuild a small feature from memory. Keep notes in `learning-log.md`.

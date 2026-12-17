# Security

## Scope

This repository contains packaging automation for the upstream Hermes Agent
CLI:

- `PKGBUILD` / `aur/PKGBUILD`: recipes, no application code
- `.github/workflows/build.yml`: CI pipeline (bump, plan, build, smoke,
  wrapper, release)
- `scripts/`: bump automation, the AUR packages, the metadata check and the
  release-notes range

The packaged application itself lives at
https://github.com/NousResearch/hermes-agent. Report application
vulnerabilities there.

## Supply-chain notes

- Builds run in a fresh `archlinux:latest` container. The image is not pinned
  to a digest (rolling distro).
- The venv runs on Arch's `python` package (one minor version, pinned in
  `depends=()`), so interpreter fixes arrive with system updates. Python
  dependencies come from upstream's `uv.lock` (`uv sync --locked`). Node
  dependencies come from its `pnpm-lock.yaml` (frozen lockfile) through the
  pnpm that `pm/lock.json` pins. Both pnpm artifacts are checksummed in
  `PKGBUILD`. Install scripts run at most for the packages upstream's
  `allowBuilds` list in `pnpm-workspace.yaml` permits.
- GitHub Actions are pinned to commit SHAs (official `actions/*`), kept current by Dependabot (weekly, grouped).
- CI holds no AUR key and never pushes to the AUR. The maintainer pushes the
  wrapper (`aur/`, prepared by `scripts/aur-wrapper.py`) and the source package
  `hermes-agent` (`aur-source/`, generated from `PKGBUILD` and checked by
  `build`) by hand.
- A new version's release can take the package that the merged pull
  request's run built and smoke-tested instead of building it again on
  `main`. This only happens for a pull request from this repository whose
  run built exactly the pushed tree (`build-info`) while its artifact still
  exists (3 days). Fork pull requests and every other case build on `main`.
- `hermes-agent-desktop-bin`'s smoke job installs a pinned release artifact of
  this repository (version and sha256 hard-coded there, verified before
  install).
- `release` attests the package before it publishes it. The attestation names
  the release run. If a pull request's run built the package, the `plan` log
  names that run.
- `main` is protected: pull requests required, `build`, `smoke` and
  `wrapper` checks mandatory, force-push blocked.

## Reporting

To report a security issue in this repository's automation, open a private
vulnerability report with *Report a vulnerability* on the repository's
*Security* tab (or contact the maintainer through the AUR package page).

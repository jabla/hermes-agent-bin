# hermes-agent-bin

Prebuilt Arch Linux package of [Hermes Agent](https://github.com/NousResearch/hermes-agent) from Nous Research. Nothing is compiled at install time.

The source package [hermes-agent](https://aur.archlinux.org/packages/hermes-agent) builds the same recipe on your machine. The two conflict.

## Install

```bash
yay -S hermes-agent-bin
```

Hermes goes to `/opt/hermes-agent`, the launcher to `/usr/bin/hermes`. Update with your AUR helper, not `hermes update`. After an update, pacman restarts running Hermes services: a gateway once its running work is done, `hermes serve` and `hermes dashboard` services at once. Restart a gateway started in a terminal yourself.

## Optional features

Hermes cannot install optional Python packages into the root-owned tree, so the package ships these extras: `all`, `messaging`, `anthropic`, `edge-tts` (default TTS), `ddgs` (free web search), `doc-extract`, `keychain` (`hermes vault key migrate --to keychain`), `matrix-e2ee` (Matrix encryption) and the gateways `feishu`, `matrix`, `teams` and `google-chat`. Open an issue if you need another one.

### Browser tools

`browser_exec` drives a Chromium. It takes the first of these:

1. `browser.executable_path`: `hermes config set browser.executable_path /usr/bin/chromium`
2. Hermes' pinned Chromium in `~/.hermes/tools`, fetched once per user with `hermes pm install chromium`
3. A system browser on `PATH`: `google-chrome-stable`, `google-chrome`, `chromium`, `chromium-browser` or `brave` (packages `chromium`, `google-chrome` or `brave-bin`)

### Webapp

`hermes webapp` opens the browser-hosted desktop that the gateway serves. Turn it on first:

```bash
hermes config set webapp.enabled true
hermes webapp
```

### Desktop app

`hermes desktop` starts Hermes Desktop once [hermes-agent-desktop-bin](https://aur.archlinux.org/packages/hermes-agent-desktop-bin) or [hermes-agent-desktop](https://aur.archlinux.org/packages/hermes-agent-desktop) is installed.

## Troubleshooting

**`exists in filesystem` on an update**: files a root run wrote into `/opt/hermes-agent` (bytecode, Python packages) belong to no package. pacman stops when an update ships a file at the same path. These files are safe to replace:

```bash
yay -S hermes-agent-bin --overwrite '/opt/hermes-agent/*'
```

Run hermes as your own user to keep the tree clean.

## What differs from upstream

- `keep-venv-interpreter.patch`: processes Hermes starts (cron scripts, the gateway service) run on the package's venv, not on a Python from Hermes' tool store.
- `release-date-from-stamp.patch`: `hermes --version` and the banners show the release's date (upstream [#135223](https://github.com/NousResearch/hermes-agent/pull/135223)).
- `system-browser-fallback.patch`: the browser tools fall back to a system browser (see [Browser tools](#browser-tools)).
- `packaged-desktop-launch.patch`: `hermes desktop` starts the installed desktop app instead of building one (see [Desktop app](#desktop-app)).
- `gateway-unit-identity.patch`: Hermes Desktop starts a stopped or restarting gateway service instead of failing with `service_identity_unverified`.
- Hermes' tool store links the system's `node`, `npm`, `ffmpeg`, `ripgrep`, `python` and `uv` from the package's dependencies instead of downloading them. Processes Hermes starts get this node and npm first on `PATH`, ahead of nvm or volta, as upstream does with its downloaded tools.

## Verify the download

Releases since 1.0.6-1 have a [build attestation](https://docs.github.com/en/actions/concepts/security/artifact-attestations). With the [GitHub CLI](https://cli.github.com) you can check that a downloaded file comes from this repository's CI, here in yay's cache:

```bash
gh attestation verify ~/.cache/yay/hermes-agent-bin/hermes-agent-bin-1.0.6-1-prebuilt.tar.zst -R jabla/hermes-agent-bin
```

## Bugs

Packaging problems: open an issue here. Bugs in Hermes itself: [upstream](https://github.com/NousResearch/hermes-agent/issues).

## License

Repository content: [BSD Zero Clause (0BSD)](LICENSE). The packaged app is MIT (Nous Research).

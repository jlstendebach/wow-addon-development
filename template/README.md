# __TITLE__

An addon for World of Warcraft: Forever that does TODO: one paragraph on
what it's for and what a player gets from it.

## Install

Download the latest `__ADDON__-<version>.zip` from the repository's **Releases** and unzip it into `World of Warcraft\_forever_\Interface\AddOns\`. Or copy the `__ADDON__` folder there yourself. Everything in it is the addon. Everything outside it (this README, `tests/`, `scripts/`, `.github/`) is for development only.

```
__REPO__/
    __ADDON__/        <- the addon; copy this folder as-is
    tests/            <- stubbed-client tests
    scripts/          <- release versioning and version stamping
    .github/          <- the test and release workflows
    docs/             <- architecture and decisions
    deploy.bat        <- copies the addon into WoW (development)
    update.bat        <- brings your branch up to date with main, then deploys
    README.md
```

The folder must stay named `__ADDON__` to match `__ADDON__.toc`.

For development on Windows, `deploy.bat` mirrors the folder into AddOns and stamps the version from git. It shows the commit it deployed (and *+ uncommitted changes* when the addon has edits not committed yet). Run it, then `/reload` in game, or restart WoW if files were added or removed (it says which). It expects WoW in `C:\Program Files (x86)\World of Warcraft`; if yours is elsewhere, create a `deploy.local.bat` next to it (git ignores it) with one line:

```bat
set "ADDONS=D:\Games\World of Warcraft\_forever_\Interface\AddOns"
```

`update.bat` brings the branch you're on up to date with `main`, fetches the release tags, and runs `deploy.bat`. Run it after a pull request is merged.

## Using it

`/__SLASH__` says the version. TODO: every feature as the player sees it.

## How it works

TODO: what it hooks or reads from the game, and why.

Files, one folder per module (`docs/architecture.md`), in `__ADDON__/`:

**`Core/`**: what every part of the addon shares.

| File | What it does |
| --- | --- |
| `Core.lua` | The in-game text, the version and the slash command |
| `Events.lua` | The events bus: how modules tell each other news without calling each other |

Saved data: none yet.

## Tests

`tests/` loads the addon into a stubbed WoW client, running real Lua 5.1:

```powershell
pip install lupa
python tests/test.py
```

The stub is not the real client. Anything it passes still needs checking in game.

## Releases

Releases are automatic, and nobody sets the version by hand. `__ADDON__.toc` says `## Version: @project-version@`; the real version is worked out from the commit messages. Merging into `main` runs `.github/workflows/release.yml`, which, if anything in `__ADDON__/` changed since the last release, works out the version (`feat!:` major, `feat:` minor, anything else patch), runs the tests, stamps the version into the `.toc` inside the zip, and publishes the zip as a GitHub release with the commit messages as its notes.

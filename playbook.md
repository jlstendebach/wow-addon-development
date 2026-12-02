# How we build WoW: Forever addons

The method every one of Josh's addons follows, learned building Vendor
Profit for Auctionator. A session starting or changing an addon reads this
first, then `forever-notes.md` (what the game does that you wouldn't
expect) and `ui-principles.md` (how screens look and behave). The
`template/` folder is the starting point of a new addon, and `new-addon.py`
fills it in.

**Vendor Profit is the worked example**
(`C:\Users\Josh\Dropbox\Projects\personal\wow-addon-vendorprofit`): when
this says "a module's public API list" or "a temporary trace", that's where
to see a full-size one. Read it for examples; don't copy its features.

## What we aim for

In this order when they pull against each other:

1. **Correctness.** It does what it says, every time, or it says it can't.
   Data is recorded from what actually happened in the game, never from
   what was asked for. A number the player sees is one they can trust.
2. **Maintainability.** Anyone (a person or a new session) can find where
   something lives and change it without breaking something far away:
   modules with written boundaries, tests that check the boundaries, and
   docs that say why.
3. **Efficiency.** No work the player can feel: nothing on every frame
   that can wait for an event, nothing rebuilt that didn't change, nothing
   asked of the server one at a time that can be asked at once.
4. **Scalability.** It holds up with thousands of records or hundreds of
   events in a burst, and a new feature is a new module, not a change to
   five old ones.

And through all of it: **honesty about what's untested.** The tests run a
stub, not the game. Say what depends on game behavior nobody has seen yet,
and what to look for in game. Never claim something works in game unless
it was seen there.

## Repository layout

```
wow-addon-<name>/
    <AddonName>/      <- the addon, and only the addon: the release zips this folder
        <AddonName>.toc
        Core/  UI/  <Feature>/ ...   one folder per module
        Media/        textures and the like
    tests/            test.py + wowstub.lua: the addon in a stubbed client
    scripts/          next-version.sh, check-commits.sh, stamp-version.ps1
    .github/workflows/ test.yml (pull requests), release.yml (merges to main)
    docs/             architecture.md, decisions.md, and others as needed
    deploy.bat        copies the addon into WoW, version stamped
    update.bat        brings the branch up to date with main, then deploys
    CLAUDE.md         rules for every session (in git)
    CLAUDE.local.md   one developer's environment and handoff (gitignored)
    README.md
```

- **One folder ships.** Everything the addon needs is inside its folder;
  everything outside is for development. The folder name matches the
  `.toc`.
- **The `.toc` never holds the real version**: `## Version:
  @project-version@`. Releases and deploys stamp it into their copy. A
  pull request that changes that line fails.
- **The `.toc` lists files the game's way** (`Core\Core.lua`), in load
  order. A file can only use, as it loads, files above it; anything later
  is looked up when it's used, not captured at load.
- **Added or removed files need a WoW restart**, not `/reload`: the game
  reads the file list at startup. `deploy.bat` says which.
- **`.gitignore`**: `deploy.local.bat`, `CLAUDE.local.md`, `__pycache__/`.
  Personal tools stay out of git with `.git/info/exclude`.

## The documents

Each has one job, and every change keeps the ones it touches current.

- **README.md**: every feature as the player sees it, how it works, every
  file (grouped by module folder), and every saved field. A test checks
  that it lists every file under its folder.
- **docs/decisions.md**: why each feature works the way it does, with the
  date and who chose, including ideas tried and dropped and bugs with their
  real cause. Read before changing a feature, so a rejected idea isn't
  tried again by accident. Keep an "Open items" list at the end.
- **docs/architecture.md**: layers, the rules, each module's folder, saved
  data and events, the public API list (which the tests read), the events
  catalogue, and choices made along the way. A big refactor is planned
  here in numbered steps, each its own commit, with an in-game checklist
  that grows as the steps land.
- **docs/ui-design.md**, once there's a screen: this addon's own look
  rules, on top of `ui-principles.md`.
- **CLAUDE.md**: what a session must follow: the addon's rules, how we
  work, every change, releases, commands. The template's is the start.
- **CLAUDE.local.md**: the developer's environment (paths, connected
  folders, what the tools can't do), and where things stand. It's the
  handoff between sessions; keep "Where things stand" short and current.

## Architecture

Set out in each addon's `docs/architecture.md`; the template starts it.

- **Layers.** Features (one per tab or screen) on top, shared domain logic
  in the middle, and the foundation at the bottom: **Core** (text,
  formatting, the events bus, game watchers, shared services) and, once
  there's a window, the **UI kit** (window shell, scroll boxes, columns,
  buttons).
- **Calls go down.** A module may call the public API of a lower layer.
  One feature calls another only along a link written in the doc, never in
  a circle.
- **News goes up as events.** A small bus (`Events.Listen`, `Send`,
  `Unlisten`) with a catalogue of known names: a misspelt name is an error,
  not silence. Game watchers in Core turn game events into the addon's
  events; features listen. The sender never knows who listens.
- **Every module owns its saved data.** Each saved field has one owner; no
  other module reads or writes it. The doc lists who owns what.
- **Public APIs are written down and checked.** The doc lists, per module,
  the names other modules may use. The tests scan every file for calls into
  another module (directly or through a local alias) and fail a call that
  goes up, goes across without a link, or uses a name not on the list. They
  also fail a listed name the module doesn't define.
- **No global addon table.** Files share the addon's table through the
  `.toc`'s private namespace (`local _, ns = ...`). The only globals are
  what the game needs by name: saved variables, the slash command, named
  frames. The tests check.
- **The addon's own table is Core's.** Shared helpers sit on it; only Core
  puts names there, and other modules use only those Core lists.
- **Pages belong to their feature.** The window shell only hosts pages:
  each feature registers its own page and slash subcommand.
- **Test-only helpers** go under `Module._test`; the addon never uses
  them, and every one is used by a test. The tests check both.
- **One folder per module**, so the file tree reads like the architecture.
  The tests take a file's module from its folder.

An existing addon moves toward this in steps, not all at once: an audit
first (every call between files, which ones break the plan, drawn so the
tangle is visible), then one step per commit with no change in behavior
and all tests passing, then one in-game test pass at the end, with `git
bisect` over the step commits if something broke.

## Code

- **Each file starts with what it's for.** Comments say why: reasons, game
  quirks, what was tried before. Not what the code obviously does.
- **All in-game text in one table** (`L` in Core): every string there is
  used, nothing unused left behind. The tests check.
- **One way to format a thing.** Money, dates and the like each through
  one function; tables laid out by one helper so columns never touch.
- **Depend on as little as possible, and only read from it.** Use another
  addon's public API, plus as few documented internals as possible. Never
  change it. Wrap calls into it, and hooks it runs, in `xpcall` with the
  game's error handler, so our error is reported without breaking theirs.
- **No secure frames inside the addon's own windows.** A secure button
  makes its parent protected, and the game then blocks showing, hiding or
  moving the window in combat. Use a separate overlay, placed out of
  combat, hidden when combat starts.
- **Read the game's own code before guessing.** Forever's interface code
  is published (`forever-notes.md`, the first section). Before hooking or
  extending the game's UI, read how it really works, and list what the
  addon relies on, with the build, in its `docs/architecture.md`.
- **Other addons are references, not sources.** When unsure how an API
  behaves, read how an established addon does it and say what you found.
  Don't copy code (TradeSkillMaster's is all rights reserved).
- **Line endings.** Some files are CRLF (the `.bat` files must be). Edit in
  place and keep what the file has.

## Efficiency and scale

- **Events, not polling.** Work happens when the game says something
  changed. Bursts (bag updates while crafting or looting) are coalesced
  into one check a moment after the last one.
- **Don't rebuild what didn't change.** Modules expose a version counter
  or `OnChange`; views redraw when it moves, not on every event.
- **Build only what's visible.** A long list builds the rows that fit and
  refills them as it scrolls.
- **Compact saved data.** A long series is one string, not a table of
  thousands of entries; old detail is rolled up (summed per day, or
  thinned to each hour's low, high and last), so totals stay right while
  the file stays small.
- **Batch server requests**, and share one in-flight request between the
  features that need it.

## Testing

- **The addon runs in a stubbed client**: Python with `lupa` (real Lua
  5.1) loads the `.toc`'s files in order into `tests/wowstub.lua`, a
  minimal fake of the game, then drives events, clicks and the clock.
  The template's stub has frames, font strings, events, timers, the
  tooltip, items, menus (dropdowns, context menus and `Menu.ModifyMenu`)
  and the common globals; grow it as the addon uses more,
  copying pieces from Vendor Profit's when it already has them.
  `pip install lupa`, `python tests/test.py`; every check prints PASS or
  FAIL, then the count.
- **Every change adds tests** for what it changed. For a bug, write the
  test that reproduces it first, see it fail, then fix.
- **Check the test catches it**: take the fix out (or the line it guards)
  and run again; a test that still passes isn't testing the fix.
- **The rules are tests too** (the template has them all): module
  boundaries and public APIs, the events catalogue, every `L` string used,
  the `.toc` loading every file and only those, the README listing every
  file, no global addon table, `_test` helpers.
- **What the stub can't show is said, not assumed**: scroll clipping,
  mouse behavior, real server timing. Each change ends with what to check
  in game.
- **When a bug can't be reproduced, trace it.** Add a temporary trace to
  the saved data (the last few hundred lines, only around the activity in
  question, not shown in game), ask for a `/reload` after it happens, read
  the save, find the real cause, then take the trace out.

## Workflow

- **`main` is protected**: pull requests only, and the **Tests and
  commits** check must pass (`test.yml`: runs the tests, checks every
  commit is a Conventional Commit, checks the `.toc` placeholder, and notes
  what merging would release).
- **Releases come from commit messages.** Merging into `main` releases the
  addon if anything in its folder changed since the last release
  (`release.yml`). `next-version.sh` reads the commits since the last tag:
  `feat!:` or `BREAKING CHANGE` major, `feat:` minor, anything else that
  touched the addon patch, changes outside the addon folder none. The
  release zips the addon folder, checks every file the `.toc` loads is in
  it, and uses the commit messages as release notes.
- **So the commit type matters**: `feat` is something new a player can see
  or do; `fix` makes something work that didn't; `perf`, `refactor` same
  behavior; `docs`, `test`, `ci`, `chore` no player-facing change. One
  commit per change, written for players to read. Short, lowercase, no
  period.
- **Branches**: a personal branch (`<name>-dev`) merged with a merge
  commit, or one branch per change squash-merged; then the pull request's
  title is the commit message, so its type must match the biggest change.
- **Pull request title**: `<Type> - <Scope> - <Short description>`
  (`Feat - Best Crafts - Show investment`). **Summary**: a line on what
  it's for, a few bullets, and what merging releases.
- **Deploying**: `deploy.bat` mirrors the addon folder into WoW's AddOns
  (robocopy `/MIR`, so removed files go too), stamps the version from git
  (`1.26.0` on a release, `1.26.0-3` three commits past it), shows the
  commit deployed (and *+ uncommitted changes*), and says whether to
  `/reload` or restart WoW. A gitignored `deploy.local.bat` sets another
  AddOns folder. `update.bat` fetches `main` and the tags, merges `main`
  into the branch and deploys: run it after a merge.
- **Keep git simple**: add, commit, push. No amends, rebases or force
  pushes unless truly needed. Commands are given one per line (PowerShell
  5.1 has no `&&`), ending with `.\deploy.bat` only when the addon itself
  changed.

## Working with a Claude session

What made this go well (the template's `CLAUDE.md` has it):

- **Pick a side.** Recommend one option and say why; push back on a
  request with a problem. The developer may still choose otherwise.
- **Just do clear, cheap work.** Ask first only when a change is big or
  costly to redo or the request is ambiguous: a short plan, one question.
- **Explain causes.** For a bug, say what actually went wrong before the
  fix, and whether it's confirmed or only likely.
- **Short replies**: what changed (a few bullets), what to check in game,
  the release it makes and the test count, then the commands. No recap.
- **The session never commits, pushes or merges.** It suggests the
  commands; the developer runs them.
- **Big work is planned, then stepped.** Plan in a doc, agree, then one
  step per commit, each tested, with a checklist for the in-game pass.
- **Keep the handoff current.** Decisions go in `docs/decisions.md` as
  they're made, and `CLAUDE.local.md` says where things stand, so the next
  session starts where this one stopped.
- **Bring lessons back here.** Something new about the game goes in
  `forever-notes.md`; a better way of working goes in this playbook, and
  in `template/` if it's tooling.

## Starting a new addon

1. Make the new repository's folder from the template:
   ```
   python new-addon.py --addon EquipmentManagerPlus --title "Equipment Manager Plus" --slash emp ..\wow-addon-equipmentmanagerplus
   ```
   It copies `template/` and fills in the names everywhere (the folder,
   the `.toc`, the Lua table, the slash command, the deploy scripts, the
   workflows). Run its tests straight away: they should all pass.
2. Rewrite the TODO parts of `CLAUDE.md` and `README.md` for the addon (what
   it does, what it depends on, its own rules).
3. `git init`, commit, and push to a new GitHub repository. On GitHub:
   protect `main` (pull requests only, the **Tests and commits** check
   required), and let workflows create releases.
4. Write `CLAUDE.local.md` (gitignored) with the paths, connected folders
   and preferences for the machine you work on.
5. Build the first feature as a module of its own, with its tests, its
   public API in `docs/architecture.md` and its decisions in
   `docs/decisions.md`.

## Bringing an existing addon in line

1. Read this playbook, `forever-notes.md` and `ui-principles.md`.
2. Compare the addon with them: layout, docs, module structure, tests,
   tooling, code rules. List where it differs, briefly.
3. Propose closing the gaps in steps, smallest and safest first, one commit
   each, and ask once before starting.
4. Take tooling from `template/` (run `new-addon.py` into a scratch folder
   with the addon's names and copy what's missing), not from another addon.
   In the bridge's shell, a scratch folder outside the connected ones
   (`$HOME/scratch-<name>`) works; then compare file by file (`cmp`, `diff`):
   identical files need nothing, and a difference is either the template's
   newer version or the addon's own, decided one at a time. The stub and
   `test.py` are merged, not replaced: the template's harness and rule
   checks, with the addon's own pieces and tests added after them.

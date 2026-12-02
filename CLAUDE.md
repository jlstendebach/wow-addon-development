# WoW addon development

Not an addon: the shared method for Josh's World of Warcraft: Forever addons
(`playbook.md`), what we've learned about the game (`forever-notes.md`), the
look rules (`ui-principles.md`), and the template a new addon starts from
(`template/`, filled in by `new-addon.py`). `README.md` says what each is
for.

## Rules

- **Everything here is for every addon.** Something only one addon needs
  stays in that addon's repository; this holds the method and the general
  lessons. Vendor Profit (`wow-addon-vendorprofit`) is the worked example:
  point to it for a full-size version instead of copying its specifics in.
- **Say how a lesson was learned.** A note in `forever-notes.md` says what
  happens, what to do about it, which addon found it and whether it was seen
  in game or is only likely.
- **The template stays working.** After changing anything in `template/`,
  run its tests (`python template/tests/test.py`) and, for a bigger change,
  start a scratch addon with `new-addon.py` in a temporary folder and run
  its tests too. Keep each file's line endings (the `.bat` files are CRLF).
- **Placeholders**: `__ADDON__`, `__ADDON_UPPER__`, `__ADDON_LOWER__`,
  `__TITLE__`, `__TITLE_CAPS__`, `__SLASH__`, `__REPO__`. A new one needs
  `new-addon.py` to fill it in, and its docstring to list it.
- **Plain, short writing.** Each rule says what to do and why, in a few
  lines.

## How we work

Josh's usual way: pick a side and say why; just do clear, cheap work and
ask first only when a change is big or ambiguous; short replies ending with
what changed and the commands, one per line (PowerShell 5.1 has no `&&`).
Don't commit or push; suggest the commands. Commits are Conventional
Commits (`docs: ...` for the guides, `feat:`/`fix:` for the template and
`new-addon.py`); nothing here is released.

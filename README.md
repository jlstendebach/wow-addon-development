# WoW addon development

How Josh builds World of Warcraft: Forever addons: the method, what we've
learned about the game, and a template to start a new addon from.

| File | What it's for |
|---|---|
| `playbook.md` | The method: aims, layout, docs, architecture, code, efficiency, testing, workflow, working with Claude, starting or converting an addon |
| `forever-notes.md` | What WoW: Forever does that you wouldn't expect, and what to do about it |
| `ui-principles.md` | How every addon's screens look and behave |
| `template/` | A new addon's repository, with its names left as `__ADDON__`, `__TITLE__` and the like |
| `new-addon.py` | Copies `template/` into a new folder and fills the names in |

Vendor Profit for Auctionator (`wow-addon-vendorprofit`) is the worked
example: the full-size version of everything here.

## Using it

In a session for any addon, with this folder connected:

> Read `C:\Users\Josh\Dropbox\Projects\personal\wow-addon-development\playbook.md`
> and build it like that.

To start a new addon:

```
python new-addon.py --addon EquipmentManagerPlus --title "Equipment Manager Plus" --slash emp ..\wow-addon-equipmentmanagerplus
```

then follow the playbook's "Starting a new addon".

## Keeping it current

When an addon teaches us something, it comes back here: a game quirk to
`forever-notes.md`, a better way of working to `playbook.md`, a look rule to
`ui-principles.md`, and better tooling (deploy, release, test harness) to
`template/`, with its tests still passing:

```
python template/tests/test.py
```

The template's own tests run as they are: its placeholder names are valid
Lua and Python names, so a change to it can be checked before any addon
uses it.

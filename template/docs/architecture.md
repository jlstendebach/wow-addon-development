# Architecture

How __TITLE__ is split into modules, what each owns, and how they may call
each other. The tests read this document (the public API list and the
events table) and check the code against it, so keep it in step. The method
is the playbook's (wow-addon-development/playbook.md, "Architecture").

## Layers

```
 Features      (one per tab or screen)
                    |
 Shared        (domain logic several features use)
                    |
 Foundation    Core (with the events bus)        UI kit
```

- **Features** are what a player sees and does.
- **Shared** modules hold logic more than one feature needs.
- **Foundation**: Core (text, version, slash command, the events bus, shared
  helpers and services, game watchers) and, once there's a window, the UI
  kit.

## The rules

1. **Calls go down.** A module may call the public API of any module in a
   lower layer. Nothing calls up.
2. **Across only through an API, never in a circle.** One feature may call
   another feature's public API only along a link listed here. Allowed
   today: none.
3. **News goes up as events.** What a lower layer, or a feature with no
   link, needs to hear about is an event on the bus (below).
4. **Data has one owner.** Each module owns its saved data (Modules,
   below). No other module reads or writes it.
5. **Sealed internals.** A module keeps its insides as file-local `local`s
   and exports one table: its API. Module tables live in the addon's
   private namespace (`ns`), never in a global.
6. **Pages belong to their feature.** The window shell only hosts pages;
   each feature registers its own.
7. **Tests belong to the module they test.** Helpers only tests use go
   under `Module._test`, which the addon never uses. Tests touch saved data
   directly only to seed an older save or check what's saved.
8. **The rules are tested.** `tests/test.py` checks every call between
   modules against the layers, the allowed links and the public API list
   below; that every listed name exists; that only Core puts names on the
   addon's own table; and that every event is in the catalogue and is both
   sent and heard.

## Modules

| Module | Folder and files | Owns saved data | Listens to |
|---|---|---|---|
| **Core** | `Core/`: Core, Events | none | none |

## Public APIs

What each module offers the others: the only names another module may use.
`Table.*` means every field of a table of data; `__ADDON__.X` is a name on
the addon's own table, which only Core fills.

- **Core**: `Events.Listen`, `Events.Send`, `Events.Unlisten`, `__ADDON__.L`

## Events

| Event | Sent by | Arguments | When |
|---|---|---|---|

## Choices made along the way

Defaults chosen while planning, recorded so they can be changed on purpose.

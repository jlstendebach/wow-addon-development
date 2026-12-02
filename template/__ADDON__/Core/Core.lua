-- __TITLE__: what every part of the addon shares. The in-game text (L), the
-- version, and the slash command. Shared helpers (formatting and the like)
-- go here too, on the addon's own table, and are listed under Core in
-- docs/architecture.md's public APIs.

local ADDON_NAME, ns = ...

-- The addon's table, private to its files (each gets it from ns): no global,
-- so no other addon or macro can reach into it. The only globals are what
-- the game needs by name: saved variables, the slash command, named frames.
local __ADDON__ = {}
ns.__ADDON__ = __ADDON__

__ADDON__.VERSION = C_AddOns.GetAddOnMetadata(ADDON_NAME, "Version")

-- Every piece of text shown in game. Each one is used somewhere (a test
-- checks); take one out when nothing uses it any more.
__ADDON__.L = {
    VERSION = "|cffffd100__TITLE__|r %s",
}
local L = __ADDON__.L

-- /__SLASH__: says the version, until the addon has something better to do.
SLASH___ADDON_UPPER__1 = "/__SLASH__"
SlashCmdList.__ADDON_UPPER__ = function()
    print(string.format(L.VERSION, tostring(__ADDON__.VERSION)))
end

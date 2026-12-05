# WoW: Forever notes

What the game does that you wouldn't expect, learned the hard way. Each
note says what happens, what to do about it, and where it was found (the
addon's `docs/decisions.md` has the full story). Forever is a modern client
(Interface 16001, the retail APIs: `C_TradeSkillUI`, `ProfessionsFrame`,
`C_AuctionHouse`, `C_Item`, `C_Spell`) running Classic-era content, so
retail documentation is usually right about APIs and wrong about content.

Add a note whenever something surprises you, and say whether it was seen
in game or is only likely.

## Read the game's own code first

Forever's interface code is published at github.com/Gethe/wow-ui-source,
branch `forever` (a build per commit, `1.60.1 (71139)`). Forever's own
versions of shared files sit in `Camelot\` folders (a `.toc`'s `[Game]\`
means `Camelot\` there); the rest come from `Mainline\` and `Shared\`. A
sparse, blob-less clone of just the folders needed takes seconds. Before
hooking or extending the game's UI, read how it really works (which
functions, which lists, which events, which menu tags) rather than guessing
from retail, and list what the addon relies on, with the build, in its
`docs/architecture.md` ("The game's code we rely on"), so a patch that
changes it can be checked. (Equipment Manager Plus was built this way.)

- **Most `Mainline\` files load on Forever.** A Blizzard `.toc` line marked
  `[AllowLoadGameType mainline]` takes in Forever (game type `camelot`)
  unless it's also marked `[ExcludeLoadGameType camelot]`, so retail's
  windows are often the ones Forever shows (the battleground ready window
  is retail's `PVPReadyDialog`, `Blizzard_LFGUtil/Mainline/PVPHelper`).
  (BgQueueTimer, read in the game's code; the window in Josh's screenshot
  matches it.)

## Loading, login and saved data

- **Saved variables are written on logout and `/reload` only.** An edit to
  a save file made while the character is logged in is overwritten when the
  game writes it. Edit a save only with WoW closed, after copying it to a
  backup beside it. (Vendor Profit, seen.)
- **Added or removed addon files need a restart**: the game reads the
  `.toc`'s file list at startup, not on `/reload`. (Seen.)
- **Gold reads 0 around loading screens**: just after login for a few
  seconds, and while logging out or reloading. Retry a 0 at login (every
  second, for up to 30 seconds) before believing it, and record nothing
  between `PLAYER_LEAVING_WORLD` and the next `PLAYER_ENTERING_WORLD`.
  (Vendor Profit's gold log, seen: the first version saved a 0 at every
  `/reload`.)
- **Bag counts can read empty across a loading screen** (into or out of a
  battleground or instance). Don't believe them from `PLAYER_LEAVING_WORLD`
  until a grace period (10 seconds) after `PLAYER_ENTERING_WORLD`, then run
  what was skipped. (Vendor Profit's Post Queue was emptied by a
  battleground; likely cause, not confirmed.)
- **The realm name can be empty for the first moments after login**
  (`GetRealmName` returns ""). Ask again each second; only then fall back
  to what was saved before. (Vendor Profit, seen once.)
- **The second name value is a surname, not a realm.** `UnitName("player")`
  and `UnitFullName("player")` return the name and then the character's
  surname ("Josten", "Blackwolf"). The realm comes from `GetRealmName`
  only. (Vendor Profit, seen: it logged a character twice under its
  surname.)

## Items

- **Item info arrives late.** `C_Item.GetItemInfo` returns nil for an item
  the client hasn't cached. Ask once per item
  (`Item:CreateFromItemID(id):ContinueOnItemLoad`) and redraw once per
  batch when they arrive, not once per item. (Seen.)
- **`C_Item.GetItemCount(id)` is bags only**; `(id, true, false, true)`
  adds the bank and reagent bank, as of the last bank visit. Mail isn't
  counted.
- **A tooltip icon**: use `C_Item.GetItemInfoInstant` for an item's icon;
  some `Interface\Icons\` paths draw nothing on Forever
  (`INV_Misc_Coin_01` didn't). (Seen.)

## Mail

- **Record what arrived, not what was asked for.** A take can be requested
  twice and paid out once, or noted for an attachment slot that was already
  emptied. Note what a request should bring; record it when the gold
  (`PLAYER_MONEY`) or items (`BAG_UPDATE_DELAYED`) actually come. Share
  arriving items out among the waiting requests oldest first, as many as
  each lacks, so each item counts once; drop what isn't confirmed after
  about 10 seconds. (Vendor Profit: one sale was recorded twice, and 2 of
  38 returned items weren't queued, until it did this.)
- **Auctions of one item that come back together come in one mail**, a
  stack or an item to each attachment slot (38 Transformers as 20 and 18),
  and the game's Open All takes them slot by slot
  (`TakeInboxItem(index, slot)`); `AutoLootMailItem` takes them all. Read
  the slot being taken. (Seen.)
- **An auction that came back has no invoice.** Tell it by its subject,
  matched from the game's own text (`AUCTION_EXPIRED_MAIL_SUBJECT`,
  `AUCTION_REMOVED_MAIL_SUBJECT`, both "%s" patterns). (Seen.)

## The auction house

- **Price quotes and purchases only work from a hardware click.**
  `C_AuctionHouse.StartCommoditiesPurchase`, `ConfirmCommoditiesPurchase`
  and `PlaceBid` called from a timer or a retry are ignored or blocked
  ("Interface action failed because of an AddOn"). Never move them out of
  the click. (Seen, and moving them made things worse.)
- **The game is briefly busy after a request** and silently drops what's
  sent then: wait for `C_AuctionHouse.IsThrottledMessageSystemReady()`,
  and watch `AUCTION_HOUSE_THROTTLED_MESSAGE_DROPPED` to resend. (Seen.)
- **An auction can only be bought from the latest item search**, anyone's
  (the game's own window and other addons search too). Hook
  `SendSearchQuery` to know the latest, and search again first when it
  isn't yours. (Seen: every buy said "not found" until this.)
- **Look prices up in batches**: `C_AuctionHouse.SearchForItemKeys` takes
  100 items a request (the browse results are one shared slot: another
  addon's search replaces yours, so resend once). Much faster than a search
  per item. (Seen.)
- **Owned auctions are only known at the auction house**
  (`C_AuctionHouse.QueryOwnedAuctions`); keep a count from the last visit.

## Professions and crafting

- **Recipe details come only for the profession window that's open.** Save
  each profession's recipes when its window opens (and whenever its list
  changes), per character. Linked, guild and NPC windows aren't the
  player's. (Seen.)
- **A recipe's `numAvailable` isn't reliable on Forever**: count materials
  yourself from the bags and reagent bank. (TradeSkillMaster does the same.)
- **Crafting several at once** (`C_TradeSkillUI.CraftRecipe(id, count)`)
  only works if the button was pressed (mouse down) in an earlier frame
  than the click; otherwise it crafts one. (Seen; TradeSkillMaster works
  around it the same way.)
- **Opening a profession needs a secure button** casting its spell, and
  only out of combat. Keep it out of the addon's own window (see the
  playbook's "No secure frames").
- **A recipe's ID is its spell's**: `C_Spell.GetSpellInfo(recipeID).castTime`
  is its cast time in milliseconds (0 when the game gives none).
- **Professions the player dropped keep their saved recipes**; check the
  professions the game lists (`GetProfessions`), which is empty for a
  moment after login.

## Tooltips and menus

- **Tooltips draw themselves again without calling your hook.** Forever's
  tooltips are built by `TooltipDataHandler`: `GameTooltip:SetX(...)`
  fetches the data and draws it, and the tooltip later redraws itself
  (`TOOLTIP_DATA_UPDATE`) from that data without calling `SetX` again, so
  lines added from a `hooksecurefunc` on `SetX` can vanish. Add lines with
  `TooltipDataProcessor.AddTooltipPostCall(Enum.TooltipDataType.<Type>, fn)`,
  which runs on every build. What a tooltip shows is in
  `tooltip:GetPrimaryTooltipInfo()` (`getterName`, `getterArgs`), which is
  surer than the data's `id`. (Equipment Manager Plus, read in the game's
  code; not yet seen in game.)
- **Adding to the game's own menus**: a menu built with
  `MenuUtil.CreateContextMenu` and tagged (`rootDescription:SetTag`) can be
  extended with `Menu.ModifyMenu(tag, fn)`, called as `fn(owner,
  rootDescription, contextData)` after the game's own items. If a menu with
  that tag was already built, `fn` also runs at once on it. The callback
  isn't told which row of a list opened the menu unless the game passes it:
  find it another way (the row whose button is under the mouse). (Equipment
  Manager Plus, read in the game's code; not yet seen in game.)

## Battlegrounds

- **An invite's time left is all the game gives**:
  `GetBattlefieldPortExpiration(index)`, in seconds (whole seconds, per
  warcraft.wiki.gg), while `GetBattlefieldStatus(index)` is `"confirm"`.
  Not the window's length: note the time left when the status goes from
  `"queued"` to `"confirm"`. Not in the game's generated API docs.
  (BgQueueTimer; seen in game counting down a real invite.)
- **The game's battleground timer look** is `StartTimerBar`
  (`Blizzard_FrameXML/Timer.xml`): a 195 by 13 red
  `TargetingFrame\UI-StatusBar`, black at 50% behind, the
  `CastingBar\UI-CastingBar-Border` around it, 155 below the top of the
  screen (`TimerTracker`, 24 more for each). Build from those parts rather
  than inheriting the template: its scripts expect the game's timer data.
  (BgQueueTimer, from the code.)
- **Leave the ready window's Enter button alone.** `PVPReadyDialog`'s Enter
  calls `AcceptBattlefieldPort` from its click; add frames to the window
  as children, but write nothing onto it that the click reads, or it may
  be blocked by taint. (BgQueueTimer, from the code; likely, not seen.)

## Frames and the interface

- **A secure frame protects its parents**: in combat the game blocks
  showing, hiding or moving them. Use a separate overlay instead.
- **`HideUIPanel` does nothing in combat** for protected panels.
- **The game blames whichever addon touched things last** for a blocked
  action, not always the one at fault. Reporting `ADDON_ACTION_BLOCKED`
  once per action helps find the real one.
- **`SetCheckedTexture` takes no blend mode**, unlike `SetHighlightTexture`
  (a second argument is silently ignored; the generated API docs list only
  `asset`). For an additive glow (`Interface\Buttons\CheckButtonHilight`),
  set it on the texture: `tab:GetCheckedTexture():SetBlendMode("ADD")`, or
  its dark background covers the button's icon (Vendor Profit's side tabs:
  the selected one went black; fix not yet seen in game).
- **Text width**: measure with `GetUnboundedStringWidth` (fall back to
  `GetStringWidth`); unconfirmed whether a hidden font string measures the
  same as a shown one.

## Secret values

- **Some event text is secret, and an addon can't touch it at all.** Not
  read, print, concatenate, `:match`, or even compare with nil: `if text ==
  nil` raises "attempt to compare local 'text' (a secret string value,
  while execution tainted by '<addon>')". Storing it in a table and passing
  it on are fine. The generated API docs
  (`Blizzard_APIDocumentationGenerated`) say which events and fields: an
  event marked `SecretInChatMessagingLockdown` (`CHAT_MSG_SYSTEM`, say, and
  most chat events, 47 of 70 in build 71139; not `CHAT_MSG_LOOT` or
  `CHAT_MSG_MONEY`) has secret text during a PvP match (battlegrounds), a
  boss encounter or a Mythic+ run, and anywhere in a dungeon or raid;
  fields marked `NeverSecret` never are; other `Secret...` flags give
  other rules (the `UNIT_SPELLCAST_*` events only for units other than the
  player and pet). Check every event you register against those flags.
- **Ask before touching:** `canaccessvalue(value)` is true when your code
  may use the value (the game's own chat code checks it before running an
  addon's chat filter; `issecretvalue(value)` is the plainer test). Put it
  in one helper, called first in every handler that reads event text, and
  before `tostring` in any debug trace: `if not CanRead(text) or text ==
  nil then return end` (the order matters). Wrap the call in `pcall` and
  treat a refusal as "can't read"; a client with neither function has no
  secrets. Don't rely on a secret line for anything important: find a
  non-secret event that says the same.
- **Tests:** the stub can't make `==` on a value error, so give it a
  stand-in whose metatable errors on everything else (`__index`,
  `__tostring`, `__concat`, `__len`, `__lt`), make the stub's
  `canaccessvalue` and `issecretvalue` recognise it, and fire handlers with
  it inside `pcall`. Check the test fails against the old code. (Vendor
  Profit: 349 errors from `CHAT_MSG_SYSTEM` in one evening,
  2026-12-03; seen in game, fix not yet seen there.)

## Secure handlers and state drivers

- **A frame handle only works in combat while its frame is protected.** A
  snippet's frame refs (`SetFrameRef`, `GetFrameRef`) are handles, made
  once, the first time a frame is referenced. A handle to a frame that
  isn't explicitly protected (a plain frame that's only protected because
  of secure frames under it, like `CompactRaidFrameContainer`) works out of
  combat, but in combat only while the frame is protected at that moment;
  otherwise every method on it (`IsVisible`, `GetRect`, `SetPoint`) raises
  "Invalid frame handle" (`RestrictedFrames.lua`,
  `GetPossiblyForbiddenHandleFrame`). The raid container has nothing secure
  under it until the session's first raid makes group frames, so solo or
  in a party its handle fails in combat. Only touch such a handle when you
  know something secure is under it (first check the secure children
  themselves), or reference an explicitly protected frame instead. (Edit
  Mode Plus: about 2,400 errors in one evening; cause read in the game's
  code and reproduced in tests; the trigger being combat outside a raid is
  likely, not confirmed.)
- **A state driver repeats a snippet's error five times a second.**
  `RegisterStateDriver(frame, "visibility", ...)` re-sets `statehidden`
  every 0.2 seconds, and each set runs `_onattributechanged`. Restricted
  code has no `pcall`, so a snippet that fails fails every tick, and that
  many errors makes WoW offer to disable all addons. Guard it: set an
  attribute when the snippet starts and clear it at the end; if it's still
  set when the snippet next runs, the last run died, so set a "failed"
  attribute and return from then on, and let unrestricted code notice it
  out of combat. Restricted code can't read or set attributes starting
  with `_`. (Edit Mode Plus, 2026-12-03; the guard is tested in the stub,
  not yet seen in game.)

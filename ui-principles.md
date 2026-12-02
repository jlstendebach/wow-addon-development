# UI principles

How every addon's screens look and behave, so they feel like one family and
like the game. Each rule says what to do and why. An addon's own
`docs/ui-design.md` adds its specifics on top; when a change would break a
rule here, say so and decide on purpose: the change gives way, or the rule
is updated (here, if it's for every addon).

Vendor Profit's window is the reference for all of these.

## Look like the game, behave like the game

- **Borrow the game's behavior, not a mismatched look**: its menus
  (`MenuUtil`, dropdown checkboxes), its list highlight, its colors (gold
  headings, white values, gray notes, red for losses), its fonts
  (`GameFontNormal`, `GameFontHighlightSmall`).
- **Keep each addon consistent with itself.** New controls match the
  addon's own style (its panel buttons, small icon buttons, gold
  headings), not whatever another window uses.
- **One window per addon**, with pages as side tabs, rather than several
  windows. It comes to the front when opened or clicked, closes with
  Escape, and remembers where it was moved.
- **It never opens by itself.** The player opens it (a minimap button, a
  slash command); actions elsewhere say what they did in chat instead.

## Scroll boxes

Every scroll box looks and behaves the same.

- **Look:** a box a little darker than the window (black at 35%), reaching
  the page's edges. The items sit 6 pixels in from its edges. The scroll bar
  sits the same 6 pixels in from its right edge, its arrows inside the box.
- **Height:** as tall as its rows, up to its most rows; past that it
  scrolls. With nothing in it, there's no box.
- **Scroll bar:** only when there's more than fits. A bar that can't scroll
  says nothing.
- **Getting shorter:** never left scrolled past its new end.

## Tables

- **Sorting:** every column's heading sorts by it; clicking again reverses
  it. Names start A to Z, dates newest first, numbers most first. The
  sorted heading is white with an arrow for its direction. The sort is
  saved per character.
- **Spacing:** each column is as wide as its widest value or heading (with
  room for the arrow), measured in game, and columns are a gap apart, so
  nothing touches. Names are left-aligned and take what's left of the row;
  numbers are right-aligned. No hand-set column widths.
- **Text:** values in the game's small white font, headings in its small
  gold font.
- **Rows:** lit under the mouse with the quest log's highlight. Hovering
  shows a row's details in a tooltip.

## Item rows

A row naming an item shows its icon and name, then how many and any marks
(*(exact)*, *(250 in bags)*).

- **The name gives way, never the rest.** A name too long for the row is cut
  short with "..."; the count and marks after it always show in full, right
  after the name. They're what tell two rows of the same item apart.
- **The name gets the room there is.** With nothing on the right but its
  buttons, it reaches them; with text on the right, it stops short of it.

## Money

- **Silver and copper always two digits after a larger coin**, like a
  clock: *5s 07c*, so it can't be misread as 5s 70c. A zero silver still
  shows between gold and copper: *1g 00s 38c*, not 1g 38c, which reads as
  1g 38s at a glance.
- **Losses in red with a minus**; *no price* in gray rather than a 0.

## Buttons and feedback

- **Every button has a short label; its tooltip says the details**,
  including why it's grayed out when it is.
- **A button that just moved into the place of one that finished ignores
  clicks for half a second**, so a click meant for the old one doesn't land
  on it.
- **Busy states say so** on the button itself (*Opening...*, *Crafting...*,
  *Waiting a moment...*), and can't be clicked twice.
- **Empty sections keep their place**, saying in gray what they're for and
  when they fill, so the page keeps its shape.

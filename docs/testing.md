# Trying the vpp parts in the Neopin Player

Seven tables built from the vpp library: real pinball parts (posts, bumpers,
targets, flippers, lane guides, inserts, lamps and hardware) brought over from
the Blender Pinball Parts library. They are free to play, change and pass on:
licences/ says on what terms.

## Setting up

1. You need a Neopin Player for Windows of build 66504876 of 29 December 2026
   or newer. The first line of the Player's README.txt says which build it is.
2. Unpack this zip into the Player's folder, the one with neopin-player.exe in
   it. vpp.nplib and vpp_lite.nplib have to end up in the Player's "library"
   folder, and the seven tables in its "tables" folder.
3. Start neopin-player-dev.exe, not neopin-player.exe: V, which steps through
   each table's views of its parts, is one of its keys.
4. Pick a table from the list. ESC brings the menu back.

On the first five tables 1 starts a game, ENTER held and released launches the
ball and the Shift keys are the flippers. On every table V steps through the
views the table keeps, F flies the camera freely, and N drops a ball where the
mouse points.

## What to look at

**vpp-showcase**, a table to play, with one or more of every kind of part laid
out as a machine has them. Views: the whole table, the upper half, the lower
half.

**vpp-demo**, the library's parts gallery: posts, bumpers, gates, spinners,
targets, kickers and scoops in rows, with a game around them. Its views go to
each row close up.

**vpp-lamps**, the bulbs, flashers and inserts, lit. Views: the bulbs and
flashers, the inserts from above, the round inserts close.

**vpp-guides**, the lane guides, the inlane guides each beside its other hand,
and the screws, nuts and other hardware. A view for each.

**vpp-flippers**, twelve pairs of bats. Views: all of them from above, the
first pair close, and from straight above.

**vpp-fittings**, no game: rails, ramp starts and flaps, the trough, wooden
guides and the parts of a mechanism, on a board in rows. The first view is the
whole board, then one for each row.

**vpp-bats**, no game: the bats vpp-flippers has no room for, on a board, a
view for each row.

## On a weaker graphics card

vpp_lite.nplib is the same library with lighter models: about a third of the
triangles, the same parts and materials. The tables use vpp.nplib until you
swap them:

1. Close the Player.
2. In its "library" folder rename vpp.nplib to vpp_full.nplib, and
   vpp_lite.nplib to vpp.nplib.
3. Start it again: every table now shows the lighter models.

Rename them back the same way to return. Worth telling us: whether the light
one plays more smoothly on your computer, and any part that looks worse in it
than it should.

## What to report

- a part that looks wrong: a hole in it, a face turned inside out, dark or
  shining where it should not, too large or too small beside the others
- a ball that goes through a part, or stops against nothing
- a lamp or insert that is not lit, or lit in the wrong colour
- a table that is slow to play on your computer: say which graphics card

Say which table, which view, and what you did, and add the log of that run,
godot.log in %APPDATA%\Godot\app_userdata\Neopin Player\logs. A screenshot
helps with anything that looks wrong.

## If something is wrong

- **The parts are missing, or the table does not open**, and the log says
  `library not found: "vpp"`: vpp.nplib is not in the "library" folder beside
  neopin-player.exe.
- **The tables are not in the list**: they are not in the "tables" folder
  beside neopin-player.exe. "Browse…" under the list opens one from anywhere.
- **V does nothing**: this is neopin-player.exe; start neopin-player-dev.exe.

## Using the parts on your own table

vpp-using.txt, beside this file, says how.

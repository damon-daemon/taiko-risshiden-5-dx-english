"""Small exe layout hooks for English UI (code stubs in the .tl section).

CARD_LABEL: card list (title menu "Cards"): the category label (ui 1844-1849) was a
vertical text box 34 x 102 px on the card (English wrapped every 2 letters). Now a
horizontal box across the card, the text centered through the printf-style setter
0x140029dd4 (obj, flags 0, x = w/2, y 0, 0, 0, align 1 = center, "%s", text), like the
card's count line below it. The printf setter resets the colour: the stub sets it again
(0xE, or 7 when [r14 + [rbx+0x68]] != 0, as the original code before it).

CARD_READING: card detail panel (0x140463290) printed the kana reading above the name
(reading dispatcher 0x14036bfb0 via thunk 0x14002b585): that call returns "" instead.

SHOW: Power Map "Other" (0x140481d20): the 3 "Show" checkboxes (Merchant House / Ninja /
Pirates, ui 481/164/165) sat 148 px apart (later ones 34 px left), labels 68/102 px:
"Merchant House" ran into "Ninja". The x of each item (edi, checkbox at +0x1e, label at
+0x45) now comes from SHOW_X, and item 0's label pointer (array 0x142582C28) is set to
"Merchants" (ui 481 itself is used elsewhere). The hover frame (hit test loop
0x140483ff0, same formula) takes its x from SHOW_X too (SHOW_CURSOR_SITE).

BASEMAP: destination map / bases map panel (0x1406e0f00): header "Basic"+"Info" (ui 1344 +
1384) went through the pooled "%s%s" (0x140B4D044): now the lone "%s %s" at 0x140C12A48.
Its 4 checkboxes Castle/Town/Village/Fort (ui 179/180/183/184) sat 110 px apart from
x 0x24 (labels 34 px at +0x27): the checkbox x now comes from BASEMAP_X (index r12d),
the hover frame (0x1406e4fd0, index r14d) from the same table minus 6.

COLWIDTH: list column widths copied at first use from the runtime width table into
static column tables (e.g. 0x140638bc0: Bases list, Ninja Village tab, 32-byte entries).
Ninja Village: "14 (Medium)" ran into Backed Daimyo; Holder gives 25 px to Size.

BATTLE_TITLE: the field-battle title (0x140302400, shown when a battle opens) is built
in a 24-byte stack buffer [rbp+0xf] as place name + ui 3159 "の戦い" by four inline
copy loops (named battles ui 3160-3180, towns, seas, provinces). In English that read
"<place>Battle of " and anything over 23 characters ran over the stack cookie: the game
closed (exit code c0000409) when the Battle of Komaki-Nagakute began (issue #2). Now
each append site calls a stub that writes ui 3159 + place ("Battle of Komaki-Nagakute")
to a slot of the name ring buffer and stores the slot's address at [rbp+0x1f] (the
buffer's last 8 bytes; zero when no append ran, as the fixed titles ui 3158/3181 are
copied whole and must stay under 16 bytes: ui.LIMITS). The two readers of the buffer
take the string from that pointer; the first one (strlen for centring: x = 192 - 4 px
per character) gets the width in px / 8 from advance() instead of the length. A place
name alone must stay under 24 bytes (longest now: 18).

COUNT: "1 guns" -> "1 gun". Program strings are filled by printf, which cannot choose
between singular and plural ("Bought %y horses", "%6u%s" with the label " men"). Every
text box gets its text through 0x140694510 (obj, flags, text, r9b; 242 call sites; the
printf setters 0x140694440 and 0x140693ea0 end there too), which passes the text on
to 0x140694820 at once. The hook after its four pushes (names.py set_text hooks the
entry and returns there) looks for "1" (not after a digit, '.' or ',') followed by an
optional space and a word of COUNT_WORDS that ends there; when it
finds one, it copies the text to a slot of the name ring buffer (texts under 256 bytes)
and writes the singular there. Japanese text is unaffected: '1' is never part of a
Shift-JIS character. Messages and event text are not drawn this way (one text box per
character): they choose the word themselves (tl.PLURALS, evtl).

ORDER_UNIT: the smith's order messages (msg08@327-330, msg09@227-229; filled by
0x1405dd8b0, 0x1405ddf3c, 0x1405e0b20, bit 20 of the order flags = cannon) got the item
name in text slot 0 ({02}yd, ui 143 "Guns" / 1225 "Cannon") and the unit label in slot 1
({02}zd, ui 64 " guns" / 68 " cannon"). Slot 0 now gets the singular label (" gun", a
string here, or ui 68), and the English prints {02}od{01}C{FF}{01}, the count word that
shows slot 0 when the count is 1 and slot 1 otherwise (tl.PLURALS). No other message
these functions show reads slot 0 (msg08@257 sets its own).

WIDTHS: menu labels wider than their text box. A text box (0x1406a64a0: x, y, w, h, font)
breaks a line, letter by letter, where the next letter would pass w (layout loop
0x1406948ec). An ASCII text of 1-24 bytes never gets there: the names.py set-text hook
widens the box to the text first, so it runs past w into whatever is to its right. The
status panel, Fast Travel and Age labels below had free space there (the boxes are wider
now all the same); Release, the role names and the castle parts did not:
  - Status panels (layout tables 0x1425c75a0, 0x1425c7960, 0x1425c7da0, 0x1425c8140): the
    label boxes are 102 px (font 30) and "War Funds" (ui 104) needs 108, "Large Ship" (83)
    113. The value boxes start 138 px (or 170) to the right, so all 60 label boxes of
    these tables are now 136 px: every mov r9d, 102 of their four start-up functions.
  - Fast Travel (ui 3768, 124 px), map option checkboxes (0x1404b0bb0, 0x1406e5750): box
    120 -> 150 px at the same x 82 (the next checkbox is at x 234).
  - Age (ui 1318 "Age %2d", 85 px) on the person header (0x1403edec0): box 68 -> 100 px,
    both the layout entry (0x1425cb648) and the rect the other language branch uses;
    nothing else is on that row before x 584.
  - Button guide Turn L / Turn R / Release / Speed Up (0x1404d76c0): "Release" (ui 3652,
    83 px) had a 60 px box before the next icon. The row is laid out right to left from
    one x: the Release box is now 90 px and starts 30 px further left, the Release icon
    moved 30 px left and the Turn R icon and box 15 px (about 25 px between one label and
    the next icon instead of 40). The Turn L pair stays, at the left end of the bar.
  - Role selector between two arrows (0x1403e28c0, box 120 px): "Fierce General" (153 px)
    and "Administrator" (143). The arrows leave no room, so its printf call (0x140693ea0)
    now gets a width limit of the box width: the routine shrinks text that is wider.
  - Castle siege rows (0x140287be0, layout 0x1425dd360: row x 810, w 612): commander name
    at +0x14, castle part at +0x138, an arrow icon at +0x1a8, castle part at +0x1f3, row
    end at +612. The parts (ui 1562-1567, 1576, getter 0x140280320) had 112 px before the
    icon and 113 px before the row end at font 34; English needs up to 155 ("Second Ward",
    Japanese 102). The name column needs its 272 px and the window ends 52 px past the row,
    so both part names now draw at font 24 (up to 109 px), 5 px lower to stay centred.
  - Money "%6d kan %3d mon" (0x1406eaef0, font 30) at x 543, with the 112 px dial at 752:
    4 digits of kan (214 px) reached the dial, 6 digits (228) ran 19 px into it. The box
    moves 24 px left (layout 0x1425bd330 x 528 -> 504); the date box before it ends at 416.
  - Character sheet (0x140379dc0, 0x1403dcce0): "Wife's Nature" (141 px at font 30) in the
    left label column (x 487) ran 3 px into its value at 625. The column's 11 labels move
    6 px left, still 15 px inside their row bars (x 466).
  - Base info panel (0x14046fc30, values by 0x14046c1c7): "Backed Daimyo" (179 px, label x
    583) ran 21 px into the backing house's name at 741. Both value columns move 24 px
    right (741 -> 765, 1155 -> 1179); a 204 px value slot then ends 2 px inside its bar.
    The village info panel (0x140470210, e.g. a ninja village on the reinforcement map) has
    the same layout with labels at x 575: its value columns move 733 -> 757, 1147 -> 1171.
  - Card detail scenario rows (0x140463290): year at +0x28, scenario name at +0xa5, holder
    at +0x140. "Rising Dragon" (167 px) had 155. The name now starts at +0x95 (the year,
    60 px, ends at +0x64); the holder column stays at +0x140.
  - Goods list (0x14048ad60): "Processed Goods" (213 px) at x 1048 ran 6 px past its frame
    (right edge 1255). The goods column moves 10 px left (1425bf020-50 x 1048 -> 1038).
  - Two headers centred in a 102 px rect within a 132 px frame: Land Route / Sea Route
    (0x14047d280 and 0x14047c760, 139 / 125 px) and the card detail category (0x140463290, Techniques
    141 px). Centring stops at offset 0 for text wider than the rect, so these started at
    the rect's left edge and ran 4 to 22 px past the frame (HEADERS).
  - Battle command buttons (0x14024fca0 builds 13, 0x14024e470 labels them): a 104 x 44
    button with its label box at (22, 7), 60 px wide: Defend / Techniques / Flee / Move
    (ui 294, 245, 295, 1788). "Techniques" (122 px at font 30) ran 40 px past the button.
    The box now covers the button (x 0, w 104) and the label is printed centred on it with
    a width limit of 100 (0x140693ea0), so only Techniques shrinks (BATTLE_LABEL).
  - Gambling chips (constructor 0x14050c1a0, boxes built by 0x14050f6e0): five boxes of
    102 px at font 34, at x 526 + 185 per player and 265 for the player, each after a
    44 px chip icon, the next icon 141 px further on. "9999 chips" is 132 px (Japanese
    9999枚 94). The boxes are 136 px now and their 8 printf calls get the box width as a
    limit (FIT_PRINTF), so nothing reaches the next icon, even with 5 digits.
  - Travel list name column (0x14064a5db, column 0 of 262 or 292 px, label at +10): a
    person's full name, or "%s's Home" with it, up to 339 px ("Hatakeyama Yoshitsuna's
    Home"); 568 of the 1,304 names were wider than the column. The label is printed with
    the column width - 14 as its limit (HOME_TEXT).
  - Siege orders ward name (0x140267c20, printed at (48, 251), designed 136 px wide,
    layout 0x1425dce00): Second Ward 155, Fourth Ward 147. The print gets that 136 as its
    limit (WARD_MAXW).
  - Strings read from tables (traced by hand, 138 of them): four places did not fit.
    The council countdown panel's value box (End of council ran 7 px off the screen) moves
    16 px left; the ninja band info panel's value column (Backed Daimyo ran 11 px into
    it) moves 20 px right; the map base tooltip is 16 px wider (Direct after the longest
    holder names); a Merchant House's "%s Diplomacy" list gives Relation 22 px of
    Go-between's width (Backed Daimyo ran 26 px past it). See WIDTH_PATCHES, DIPLO_COLS.
  - Strings passed to list builders or formatted into buffers (traced by hand, 90 of them):
    the map region and sea tooltips are wider (a long ruler's crest ran into "Leading
    Daimyo" / "Ruling Power"), and the shop popup's shopkeeper name starts 8 px later. A
    Deliver job's long item name: the current-job Results row shrinks such a text to fit
    (RESULTS_TEXT), and the merchant job list gives Details 96 px of Job (JOBLIST_W). The
    event job's Site text, cut at 12 bytes in its record, is shown in full (SITE_GET).
    Words the Japanese joins with "%s%s" now have a space: the negotiation title
    ("Attackers' Demands", NEGO_FMT) and the unit setup menu ("Change Troops", UNIT_ITEMS).
  - Choice menus size themselves to their widest item, but at most 480 px of text; an event
    choice with a scenario name reaches 505 px ("Accept, make peace with Matsudaira
    Takechiyo"). The limit is 540 (WIDTH_PATCHES).
SHRINK: that routine (0x140693ea0) shrank too-wide text by the byte count: font half =
limit / bytes, as if every byte were half a cell, so English came out at about half the
size it needed. It now scales the font by limit / measured width (the same result for
Japanese, whose width is the character count times the font size), and moves the text
down by half the size it lost, so it stays centred on its line.
BUFFERS: English that no longer fits a fixed buffer the game copies or formats it into:
the Assign Workers names (17-byte slots, WORKER_NAME) and the Guild Contest rows (32-byte
stack buffers, the first one below the stack cookie, GUILD_FMT) now use a slot of the
name ring buffer. ("%8d cannons", 16 bytes into another cookie-guarded buffer, is fixed
in tl/ui.txt: see ui.NO_WIDTH.)
SAVE_HEADER: the save summary (0x6c-byte header written by 0x140444c30, shown only by the
save list's detail panel 0x140442220) has the house at +0x38 (12 bytes), the place at
+0x44 (16) and the battle site at +0x54 (24; when set, the panel shows it under "In Battle"
instead of the place under "Location"). English houses reach 17 bytes with the zero
("Tosa-Minato navy") and places 24 ("Yoshida-Koriyama Castle"): the house overwrote the
start of the place and a long place ran into the battle field. The writer now puts the
place in the 24-byte field at +0x54, and the battle site over it when there is one;
+0x52 = 1 marks this layout and +0x53 = 1 a battle. The house stays at +0x38 and may run
into the old place field, which marked headers no longer use (up to +0x51). For marked
headers the panel takes the location from +0x54 and "In Battle" from +0x53; headers without
the mark (older saves) are read as before. The location copy stops at 23 characters, so it
can never run past the header (the longest name has 23). The panel squeezes a text wider
than its row (0x140663950); at its font (14, half-width 8) every place fits the 154 px
location row (the widest is 147 px), but the house row (x 99, 100 px, set up by 0x14009cd10)
was 3-4 px short for Tosa-Minato navy and Kashiwazaki navy. It is 120 px now; the next
item on that line starts at x 223 (SAVE_HOUSE_W).
ALIGN: labels placed by 0x1406b57f0 in a rect, centred or right-aligned, were positioned
by byte count times half the cell (15 or 17 px), so English sat left of centre or short
of the right edge. They now use the width the routine already measured.
MAN: amounts of 10,000 or more were printed the Japanese way, in units of 10,000 (万) and
100,000,000 (億): a merchant's Funds read "36万 kan". They are now written as plain digits
with a comma every three ("360,000 kan"); smaller amounts are unchanged.
  - %t / %T of the emit-callback printf (0x1406edc60 / 0x1406edf30, both 0x1406edcc0: money
    in panels, "%t%s" with " kan", and the number fields of messages) wrote value / 10000,
    a 万 from a per-language table (0x14108e568), then the rest. The stub (MAN_T, after the
    sign) prints values from 10,000 up itself: digits with commas, padded to the field
    width as before, half-width also for %T, and leaves through the routine's own end.
    Below 10,000 the original code runs (its 2-byte digits for %T are kept: the "Until
    council" panel counts on them, see exepatch NUM_WIDE).
  - %k / %K of the buffer printf 0x140692080 (value counted in 10,000s; the message
    variables of types k / K, 0x14041a640 and 0x140417fbf) wrote "N億M万" with the
    program strings 0x140c7c680 / 0x140c7c684. The stub (MAN_K, after the sign) writes
    value x 10,000 with commas and goes on with the next format item.
  A %t amount keeps the digits the Japanese showed, with a comma where 万 stood, so it is
  never wider than the widest Japanese amount of the same size ("9999万9999" against
  "99,999,999"); only round amounts grow ("36万" -> "360,000"). A %k amount gains four
  zeros and its commas.
"""
import os, sys

sys.path.insert(0, os.path.dirname(__file__))

CARD_W = 176                  # box width = the card's width on screen
CARD_X, CARD_Y = 0, 0x70      # box offset on the card (was 0x24, 0x70)
CARD_H = 0x28                 # box height (was 0x66)
# (va, old bytes, new asm or None for the stub call)
CARD_PATCHES = [
    (0x14042E6CC, 'c7 45 6f 24 00 00 00 c7 45 73 70 00 00 00',
     'mov dword ptr [rbp + 0x6f], %d\nmov dword ptr [rbp + 0x73], %d' % (CARD_X, CARD_Y)),
    (0x14042E70C, 'c7 44 24 20 66 00 00 00 41 b9 22 00 00 00',
     'mov dword ptr [rsp + 0x20], %d\nmov r9d, %d' % (CARD_H, CARD_W)),
]
# card list tabs (0x14042eb70): box 102 x 34, text centered at x 51 via the printf setter;
# "Techniques" wrapped. Wider box, same center (text may start left of the box).
TAB_W = 0x90
CARD_PATCHES.append((0x14042EE8C, '41 b9 66 00 00 00', 'mov r9d, %d' % TAB_W))
CARD_TEXT = (0x14042E758, '45 33 c9 48 8b 45 bf 4e 8b 04 38 33 d2 48 8b cf e8 1f c9 bd ff')
CARD_STUB = """
push rbx
sub rsp, 0x50
mov rax, qword ptr [rbp - 0x41]
mov rax, qword ptr [rax + r15]
mov qword ptr [rsp + 0x40], rax
lea rax, [rip + fmt_s]
mov qword ptr [rsp + 0x38], rax
mov dword ptr [rsp + 0x30], 1
mov qword ptr [rsp + 0x28], 0
mov qword ptr [rsp + 0x20], 0
xor r9d, r9d
mov r8d, {half}
xor edx, edx
mov rcx, rdi
call 0x140029dd4
mov rcx, qword ptr [rbx + 0x68]
mov edx, 0xe
cmp dword ptr [r14 + rcx], 0
mov eax, 7
cmova dx, ax
mov rcx, rdi
call 0x14002c2af
add rsp, 0x50
pop rbx
ret
fmt_s:
.byte 0x25, 0x73, 0
"""

CARD_READING = (0x140463464, 'e8 1c 81 bc ff')
EMPTY_STUB = """
lea rax, [rip + empty]
ret
empty:
.byte 0
"""

SHOW_SITE = (0x140481F05, '41 8b c7 45 85 f6 0f 45 c1 41 8b fc 2b f8')
SHOW_CURSOR_SITE = (0x140484128, 'b8 22 00 00 00 0f 45 d0 8b c6 2b c2')
SHOW_CURSOR_STUB = """
lea rax, [rip + tbl]
mov eax, dword ptr [rax + r14*4]
ret
tbl:
{tbl}
"""
SHOW_ARRAY = 0x142582C28
SHOW_X = (-6, 170, 282)
SHOW_STUB = """
here:
lea rax, [rip + tbl]
mov edi, dword ptr [rax + r14*4]
test r14d, r14d
jne done
push rcx
lea rcx, [rip + here]
add rcx, {arr_rel}
lea rax, [rip + merch]
mov qword ptr [rcx], rax
pop rcx
done:
ret
tbl:
{tbl}
merch:
.byte {merch}
"""

BASEMAP_FMT = (0x1406E1006, '4c 8d 05 37 c0 46 00', 0x140C12A48)
BASEMAP_X = (16, 134, 238, 359)
BASEMAP_LABEL_DX = 0x24         # label x - checkbox x (was 0x27)
BASEMAP_LABEL = (0x1406E10E6, '41 8d 55 27 c7 44 24 20 22 00 00 00')
BASEMAP_LABEL_STUB = """
lea rax, [rip + tbl]
mov edx, dword ptr [rax + r12*4]
add edx, {dx}
mov dword ptr [rsp + 0x28], 0x22
ret
tbl:
{tbl}
"""
BASEMAP_BOX = (0x1406E114C, 'c7 44 24 20 20 00 00 00 41 b9 20 00 00 00 45 8d 41 32 41 8b d5')
BASEMAP_BOX_STUB = """
lea rax, [rip + tbl]
mov edx, dword ptr [rax + r12*4]
mov dword ptr [rsp + 0x28], 0x20
mov r9d, 0x20
mov r8d, 0x52
ret
tbl:
{tbl}
"""
BASEMAP_HOVER = (0x1406E50EC, '89 7c 24 28 c7 44 24 2c 4c 00 00 00')
BASEMAP_HOVER_STUB = """
push rax
lea rax, [rip + tbl]
mov eax, dword ptr [rax + r14*4]
sub eax, 6
mov dword ptr [rsp + 0x38], eax
mov dword ptr [rsp + 0x3c], 0x4c
pop rax
ret
tbl:
{tbl}
"""

# (site of "mov eax, [rip + d]" (6 bytes), width address it loads, delta)
COLWIDTH = [
    (0x140638D18, 0x1425C3318, -25),     # Ninja Village: Holder
    (0x140638D32, 0x1425C3338, +25),     # Ninja Village: Size
]
COLWIDTH_STUB = """
here:
lea rax, [rip + here]
add rax, {rel}
mov eax, dword ptr [rax]
add eax, {delta}
ret
"""

BT_SUFFIX = 0x14109F4A8         # char* variable holding ui 3159
BT_JOIN = 0x1403026FE
BT_APPENDS = (0x1403024DF, 0x140302571, 0x140302632, 0x1403026AE)
BT_APPEND_OLD = '48 8d 4d 0f 48 ff c9'      # lea rcx, [rbp+0xf]; dec rcx (then the append loop, 50+ bytes)
BT_LEN = (0x1403027D7, '48 8d 4d 0f 48 8b b4 24 c0 00 00 00 48 c7 c0 ff ff ff ff 66 0f 1f 44 00 00'
                       ' 48 ff c0 44 38 2c 01 75 f7')
BT_TEXT = (0x14030285C, '4c 8d 45 0f')      # lea r8, [rbp+0xf] -> mov r8, [rbp+0x1f]
BT_BUILD_STUB = """
here:
push rbx
sub rsp, 0x20
mov rbx, rcx
lea rcx, [rip + here]
add rcx, {ring_rel}
call {ring_alloc}
mov rdx, rax
lea r8, [rip + here]
add r8, {suffix_rel}
mov r8, qword ptr [r8]
p1:
mov cl, byte ptr [r8]
test cl, cl
je p2
mov byte ptr [rdx], cl
inc r8
inc rdx
jmp p1
p2:
mov r8, rbx
p3:
mov cl, byte ptr [r8]
mov byte ptr [rdx], cl
inc r8
inc rdx
test cl, cl
jne p3
mov qword ptr [rbx + 0x10], rax
add rsp, 0x20
pop rbx
ret
"""
BT_LEN_STUB = """
lea rcx, [rbp + 0xf]
cmp byte ptr [rcx + 0x10], 0
jne has
mov qword ptr [rcx + 0x10], rcx
has:
mov r10, qword ptr [rcx + 0x10]
xor r11d, r11d
wl:
movzx ecx, byte ptr [r10]
test ecx, ecx
je wd
inc r10
mov edx, 16
mov r8d, 8
call {advance}
add r11d, eax
jmp wl
wd:
lea eax, [r11 + 4]
shr eax, 3
ret
"""

ORDER_GUN = [(0x1405DDA0A, '48 8b 15 57 bc ab 00'),         # mov rdx, [ui 143] -> lea " gun"
             (0x1405DDF5A, '48 8b 15 07 b7 ab 00'),
             (0x1405E0EE1, '48 8b 15 80 87 ab 00')]
ORDER_CANNON = [(0x1405DDAEB, '48 8b 15 46 dd ab 00', 'mov'),   # [ui 1225] -> [ui 68]
                (0x1405DDF6F, '48 0f 45 15 c1 d8 ab 00', 'cmovne'),
                (0x1405E0EEA, '48 0f 45 15 46 a9 ab 00', 'cmovne')]
ORDER_CANNON_VAR = 0x141099410    # char* variable holding ui 68 " cannon"

# after the four pushes: names.py hooks the entry (set_text) and returns here
COUNT_SITE = (0x140694517, '48 83 ec 38 48 8b e9')     # sub rsp, 0x38; mov rbp, rcx
COUNT_WORDS = [(b'guns', b'gun'), (b'cannons', b'cannon'), (b'horses', b'horse'),
               (b'warhorses', b'warhorse'), (b'men', b'man'), (b'people', b'person'),
               (b'soldiers', b'soldier'), (b'troops', b'troop'), (b'officers', b'officer'),
               (b'retainers', b'retainer'), (b'students', b'student'), (b'ships', b'ship'),
               (b'ironclads', b'ironclad'), (b'castles', b'castle'), (b'villages', b'village'),
               (b'forts', b'fort'), (b'towns', b'town'), (b'places', b'place'),
               (b'days', b'day'), (b'nights', b'night'), (b'months', b'month'),
               (b'years', b'year'), (b'turns', b'turn'), (b'times', b'time'), (b'types', b'type'),
               (b'kinds', b'kind'), (b'chips', b'chip'), (b'books', b'book'), (b'shots', b'shot'),
               (b'arrows', b'arrow'), (b'characters', b'character'), (b'cards', b'card'),
               (b'items', b'item'), (b'pcs', b'pc'), (b'swords', b'sword'), (b'spears', b'spear'),
               (b'sets', b'set'), (b'bows', b'bow')]
# entry: r8 = text. single(text) -> text, or a ring slot holding the corrected copy.
# scan(text, apply) -> number of matches (apply: write the singulars in place).
# Word table: len(plural), len(singular), plural, singular; 0 ends it.
COUNT_STUB = """
here:
test r8, r8
je go
push rcx
push rdx
push r8
push r9
push r10
push r11
sub rsp, 0x28
mov rcx, r8
call single
add rsp, 0x28
pop r11
pop r10
pop r9
pop r8
mov r8, rax
pop rdx
pop rcx
go:
sub rsp, 0x38
mov rbp, rcx
jmp {back}
single:
push rbx
sub rsp, 0x20
mov rbx, rcx
xor edx, edx
call scan
test eax, eax
je s_ret
xor eax, eax
s_len:
cmp byte ptr [rbx + rax], 0
je s_copy
inc eax
cmp eax, 255
jb s_len
jmp s_ret
s_copy:
lea rcx, [rip + here]
add rcx, {ring_rel}
call {ring_alloc}
xor ecx, ecx
s_cp:
mov dl, byte ptr [rbx + rcx]
mov byte ptr [rax + rcx], dl
inc ecx
test dl, dl
jne s_cp
mov rbx, rax
mov rcx, rax
mov edx, 1
call scan
s_ret:
mov rax, rbx
add rsp, 0x20
pop rbx
ret
scan:
push rbx
push rsi
push rdi
mov rsi, rcx
mov ebx, edx
xor edi, edi
xor r9d, r9d
c_loop:
movzx eax, byte ptr [rsi + r9]
test eax, eax
je c_done
cmp eax, 0x31
jne c_next
test r9, r9
je c_left
movzx eax, byte ptr [rsi + r9 - 1]
lea ecx, [rax - 0x30]
cmp ecx, 9
jbe c_next
cmp eax, 0x2e
je c_next
cmp eax, 0x2c
je c_next
c_left:
lea r10, [rsi + r9 + 1]
cmp byte ptr [r10], 0x20
jne c_words
inc r10
c_words:
lea r11, [rip + words]
w_loop:
movzx ecx, byte ptr [r11]
test ecx, ecx
je c_next
xor edx, edx
w_cmp:
movzx eax, byte ptr [r10 + rdx]
cmp al, byte ptr [r11 + rdx + 2]
jne w_skip
inc edx
cmp edx, ecx
jb w_cmp
movzx eax, byte ptr [r10 + rcx]
or eax, 0x20
sub eax, 0x61
cmp eax, 25
jbe w_skip
inc edi
test ebx, ebx
je c_next
movzx edx, byte ptr [r11 + 1]
xor eax, eax
w_put:
cmp eax, edx
jae w_cut
lea r8, [r11 + rcx + 2]
movzx r8d, byte ptr [r8 + rax]
mov byte ptr [r10 + rax], r8b
inc eax
jmp w_put
w_cut:
sub ecx, edx
w_del:
test ecx, ecx
je c_next
lea r8, [r10 + rdx]
w_mv:
movzx eax, byte ptr [r8 + 1]
mov byte ptr [r8], al
inc r8
test eax, eax
jne w_mv
dec ecx
jmp w_del
w_skip:
movzx edx, byte ptr [r11 + 1]
lea r11, [r11 + rcx + 2]
add r11, rdx
jmp w_loop
c_next:
inc r9
jmp c_loop
c_done:
mov eax, edi
pop rdi
pop rsi
pop rbx
ret
words:
.byte {words}
"""

def count_words():
    b = b''.join(bytes([len(p), len(s)]) + p + s for p, s in COUNT_WORDS) + b'\0'
    assert all(len(s) <= len(p) <= len(s) + 1 for p, s in COUNT_WORDS)
    return ', '.join(str(c) for c in b)

def count(seg, ks):
    import names
    at, old = COUNT_SITE
    va = seg.add(b'', align=16, share=False)
    src = COUNT_STUB.format(back='0x%x' % (at + len(bytes.fromhex(old))), ring_rel=names.RING - va,
                            ring_alloc='0x%x' % names.RING_ALLOC, words=count_words())
    assert _stub(seg, ks, src) == va
    _patch(seg, ks, at, old, 'jmp 0x%x' % va, pad=False)
    return va

def order_unit(seg, ks):
    gun = seg.add(b' gun\0')
    for at, old in ORDER_GUN:
        _patch(seg, ks, at, old, 'lea rdx, [rip + 0x%x]' % (gun - (at + 7)))
    for at, old, op in ORDER_CANNON:
        n = len(bytes.fromhex(old))
        _patch(seg, ks, at, old, '%s rdx, qword ptr [rip + 0x%x]' % (op, ORDER_CANNON_VAR - (at + n)))

def battle_title(seg, ks):
    import names
    va = seg.add(b'', align=16, share=False)
    build = _stub(seg, ks, BT_BUILD_STUB.format(ring_rel=names.RING - va, suffix_rel=BT_SUFFIX - va,
                                                ring_alloc='0x%x' % names.RING_ALLOC))
    assert build == va
    for at in BT_APPENDS:
        _patch(seg, ks, at, BT_APPEND_OLD, 'lea rcx, [rbp + 0xf]', pad=False)
        o = seg.va2off(at + 4)
        b = bytes(ks.asm('call 0x%x\njmp 0x%x' % (build, BT_JOIN), at + 4)[0])
        assert len(b) <= 10          # the jump is short from the last site
        seg.exe[o:o + len(b)] = b
    at, old = BT_LEN
    _patch(seg, ks, at, old, 'call 0x%x\nmov rsi, qword ptr [rsp + 0xc0]'
           % _stub(seg, ks, BT_LEN_STUB.format(advance='0x%x' % names.ADVANCE)))
    _patch(seg, ks, BT_TEXT[0], BT_TEXT[1], 'mov r8, qword ptr [rbp + 0x1f]')

# WIDTHS: (function, size, number of mov r9d, 102 in it); each sets a label box width
LABEL_W_FUNCS = [(0x1401384A0, 0x891, 14), (0x140138F60, 0x9B3, 18), (0x140139B80, 0x84D, 16),
                 (0x14013A5E0, 0x721, 12)]
LABEL_W = 136
WIDTH_PATCHES = [
    # Council countdown panel (built by 0x1406dba50, drawn by 0x1406db370; 320 px at screen x
    # 1600, its right edge the screen's): the value box x = layout 0x1425bbe40 entry 3 x - 1600
    # + 8 = 175, w 150. "End of council" (ui 1949, 152 px at font 30) ended at 327, 7 px off
    # the screen. x - 8 = 159: it ends at 311; "Council day" 123 px, "Days: 120" 106 px.
    (0x1406DBB2B, '8d 41 08', 'lea eax, [rcx - 8]'),
    # Power info panel 0x1404728c0, ninja band: "Backed Daimyo" (ui 1246, 160 px at font 30,
    # label at row plate 0x1425c0140 x + 0x3c = 775) ran 11 px into its value at x 924. The
    # band's five value rects (0x1425c01f0 + 0x20 * k, set at start-up by 0x14011ecb0, read
    # only by the panel) move from x 924 to 944: a 9 px gap, the 408 px boxes still end
    # inside the 1371 row plate.
] + [(a, 'ba 9c 03 00 00', 'mov edx, 944') for a in (
    0x14011EF23, 0x14011EF6B, 0x14011EFA5, 0x14011EFED, 0x14011F035)] + [
    # Map base tooltip (0x1404a8e40, balloon 0x1406dc770): row 2 is the holder's full name at
    # x 36 and, right-aligned to w - 36, Lord / Resident / Direct (ui 577 / 578 / 1238) at
    # font 24. "Direct" left 203 px: Hatakeyama Yoshitsugu (205) and Yoshitsuna (204) touched
    # it as holders of a castle they do not live in. Balloon w 328 -> 344: 219 px.
    (0x1404A91F1, '41 b9 48 01 00 00', 'mov r9d, 344'),
    # Map region and sea tooltips (same balloon, clamped placement r8d = 1): a right-hand
    # cell with a power gets its 32 px crest 35 px left of the text, which is right-aligned
    # to w - 36. "Leading Daimyo" (ui 1478, 132 px at font 24) left room for names up to
    # 89 px (Hatakeyama 103): region balloons (0x140484e80, 0x140482cc4) 328 -> 360, names up
    # to 121 (the widest family name is 118). "Ruling Power" (ui 1476, 109 px) left 112
    # (pirate bands up to Tosa-Minato navy, 154): sea balloon (0x140484b90) 328 -> 376, 160.
    (0x140484FC0, '41 b9 48 01 00 00', 'mov r9d, 360'),
    (0x140482E0C, '41 b9 48 01 00 00', 'mov r9d, 360'),
    (0x140484D9D, '41 b9 48 01 00 00', 'mov r9d, 376'),
    # Shop popup 0x14046d040 (panel font 14, ASCII 8): "Shopkeeper" (ui 2772, 68 px from x 73)
    # ran 6 px into the shopkeeper's name at x 73 + 0x3e. The name starts at + 0x46 (143);
    # the popup's other rows keep + 0x3e.
    (0x14046D328, '8d 57 3e', 'lea edx, [rdi + 0x46]'),
    # Choice menus (builder 0x14066b120, used by the program's menus and by the event choice
    # op 15 at 0x1402e5b00): the widest item measured at font 4 (30 px), at most 480, + 46
    # becomes the menu width, centred. Event choices reach 505 px with a scenario name:
    # "Accept, make peace with \#01FA" (EFF16700) with Matsudaira Takechiyo (498 with
    # Motoyasu). The cap is 540; menus whose items are all 480 px or narrower are unchanged.
    (0x14066BD6C, 'b9 e0 01 00 00', 'mov ecx, 540'),
    # Fast Travel: w 120 -> 150, x = w - 0x26 stays 82
    (0x1404B1554, '41 b9 78 00 00 00 45 8b c6 41 8d 51 da', 'mov r9d, 150\nmov r8d, r14d\nlea edx, [r9 - 0x44]'),
    (0x1406E5CEB, '41 b9 78 00 00 00 45 8b c4 41 8d 51 da', 'mov r9d, 150\nmov r8d, r12d\nlea edx, [r9 - 0x44]'),
    # Age: w = 193 - 0x7d (68) -> 100; the other branch 0xbf - 0x7b -> 100
    (0x1400F396B, '44 8d 4a 83', 'lea r9d, [rdx - 0x5d]'),
    (0x1403EE231, '44 8d 4a 85', 'lea r9d, [rdx - 0x5b]'),
    # Button guide, edi = x of the next icon to the left (X = right end of the bar):
    # Release box X-330 w 60 -> X-360 w 90; Release icon X-380 -> X-410; Turn R box
    # X-490 -> X-505; Turn R icon X-540 -> X-555; Turn L box X-650 and icon X-700 stay
    (0x1404D7E43, '41 b9 3c 00 00 00 44 8b c6 8d 57 b0', 'mov r9d, 90\nmov r8d, esi\nlea edx, [rdi - 0x6e]'),
    (0x1404D7EB5, '81 ef 82 00 00 00', 'sub edi, 0xa0'),
    (0x1404D7EED, '8d 57 92', 'lea edx, [rdi - 0x5f]'),
    (0x1404D7F56, '81 ef a0 00 00 00', 'sub edi, 0x91'),
    (0x1404D7F91, '8d 57 92', 'lea edx, [rdi - 0x5f]'),
    (0x1404D7FFC, '8d 97 60 ff ff ff', 'lea edx, [rdi - 0x91]'),
    # Castle siege rows: both castle part names (font 5 -> 3), y + 3 -> + 8 (centred on the
    # 34 px row); edi is reloaded for every row at 0x140287C9A
    (0x140287D75, '83 c7 03', 'add edi, 8'),
    (0x140287DB7, 'c7 44 24 20 05 00 00 00', 'mov dword ptr [rsp + 0x20], 3'),
    (0x140287E00, 'c7 44 24 20 05 00 00 00', 'mov dword ptr [rsp + 0x20], 3'),
    # Money "%6d kan %3d mon" (layout 0x1425bd330, read only by 0x1406eaef0): x 528 -> 504
    (0x140116A3A, 'ba 10 02 00 00', 'mov edx, 504'),
    # Character sheet, left column labels (table 0x1425b8a50 rows 25 + 3k): x 487 -> 481
] + [(a, 'ba e7 01 00 00', 'mov edx, 481') for a in (
    0x140108BD0, 0x140108C3B, 0x140108CA4, 0x140108D0D, 0x140108D76, 0x140108DE5,
    0x140108E46, 0x140108EAF, 0x140108F1A, 0x140108F85, 0x140108FF0)] + [
    # ...where the compiler took y from the same register (y = x + d), d + 6 keeps y
    (0x140108C55, '44 8d 42 a9', 'lea r8d, [rdx - 0x51]'),
    (0x140108CBE, '44 8d 42 d3', 'lea r8d, [rdx - 0x27]'),
    (0x140108D27, '44 8d 42 fd', 'lea r8d, [rdx + 3]'),
    (0x140108D90, '44 8d 42 27', 'lea r8d, [rdx + 0x2d]'),
    (0x140108DF7, '44 8d 42 51', 'lea r8d, [rdx + 0x57]'),
    # y 610 = 0x1e1 + 0x81 does not fit a disp8: push/pop frees the room for mov r8d, 610
    (0x140108E53, '41 b9 78 00 00 00 48 8d 0d a0 fe 4a 02 44 8d 42 7b',
     'push 0x78\npop r9\nlea rcx, [rip + 0x24afea2]\nmov r8d, 610'),
    # Base info value columns (0x1425bfbc0 + 0x20k): x 741 -> 765 and 1155 -> 1179
] + [(a, 'ba e5 02 00 00', 'mov edx, 765') for a in (
    0x14011DCF4, 0x14011DD3C, 0x14011DD84, 0x14011DDCC, 0x14011DE14)] + [
    (0x14011DD9E, '44 8d 42 ae', 'lea r8d, [rdx - 0x6a]'),     # y = x + d: d - 24 keeps y
    (0x14011DDE6, '44 8d 42 e8', 'lea r8d, [rdx - 0x30]'),
    (0x14011DE2E, '44 8d 42 22', 'lea r8d, [rdx + 0xa]'),
] + [(a, 'ba 83 04 00 00', 'mov edx, 1179') for a in (
    0x14011DE64, 0x14011DEA6, 0x14011DEF0, 0x14011DF3A, 0x14011DF84)] + [
    # Village info panel (0x140470210; value rects 0x1425bf8c0-0x1425bf9a0 set at start-up by
    # 0x14011d0d0), the same layout as the Base info panel with labels at x 575: "Backed
    # Daimyo" (ui 3070, 179 px) ran 21 px into the backing house's name at 733. Both value
    # columns move 24 px right (733 -> 757, 1147 -> 1171); a 204 px value slot then ends 2 px
    # inside its bar (963, 1377).
] + [(a, 'ba dd 02 00 00', 'mov edx, 757') for a in (
    0x14011D481, 0x14011D5F1, 0x14011D637, 0x14011D687)] + [
    (0x14011D60B, '44 8d 42 9c', 'lea r8d, [rdx - 0x7c]'),     # y = x + d: d - 24 keeps y
    (0x14011D651, '44 8d 42 d6', 'lea r8d, [rdx - 0x42]'),
    (0x14011D699, '44 8d 42 10', 'lea r8d, [rdx - 8]'),
] + [(a, 'ba 7b 04 00 00', 'mov edx, 1171') for a in (
    0x14011D4CB, 0x14011D515, 0x14011D55F, 0x14011D5A9)] + [
    # Card detail scenario rows (0x140463290): name x +0xa5 -> +0x95, next column stays +0x140
    (0x1404641B0, '41 8d b6 a5 00 00 00', 'lea esi, [r14 + 0x95]'),
    (0x14046425C, '8d be 9b 00 00 00', 'lea edi, [rsi + 0xab]'),
    # Goods list column (0x1425bf020 + 0x10k): x 1048 -> 1038
] + [(a, 'ba 18 04 00 00', 'mov edx, 1038') for a in (0x14011BC2F, 0x14011BC54, 0x14011BC79, 0x14011BC9E,
                                                 0x14011BCC3, 0x14011BD0D)]
# Role selector: the printf call's width limit [rsp+0x20] (was 0) = box width (r8d = w / 2)
ROLE_MAXW = (0x1403E2929, '48 89 44 24 20')
ROLE_MAXW_STUB = """
lea eax, [r8 + r8]
mov qword ptr [rsp + 0x28], rax
xor eax, eax
ret
"""
# Button text (class with vtable + 0x38 -> 0x140667450; draw 0x140666c87): a text that fits is a
# label object kept at [btn+0xb0], a wider one a scrolling sprite that leaves +0xb0 alone. With
# the flag [btn+0xbc] clear, a redraw frees the old label with its canvas but kept the pointer.
# The world map's Log and similar menus draw each button twice while building it (font 0, then
# font 4: [btn+0xb8] 1 -> 0) and then set the flag: a name that fits only in the first font
# ("Yamato-Koriyama Castle") left a dead pointer, freed again by the next redraw = crash on opening the
# Log tab (issue #9). A button whose text was wide with the flag set would free NULL. Now +0xb0
# is always cleared, and freed only if the flag is set and it is not NULL.
BUTTON_LABEL = (0x140666CAD, '44 38 a7 bc 00 00 00 74 13 48 8b 8f b0 00 00 00 e8 30 5b 9a ff'
                ' 4c 89 a7 b0 00 00 00',
                'xor ecx, ecx\nxchg rcx, qword ptr [rdi + 0xb0]\njrcxz 0x140666cc9\n'
                'cmp byte ptr [rdi + 0xbc], r12b\nje 0x140666cc9\ncall 0x14000c7f2')
# SHRINK: in 0x140693ea0, edi = measured width > ebp = limit, rsi = text box, r13d = y
# (stored to [rsi + 0x2a] at 0x1406941ae); the old byte-count block runs to 0x140694173
# with edi = the new width
SHRINK_AT = 0x1406940A3
SHRINK_OLD = ('48 8d 4c 24 40 e8 47 f8 97 ff 80 7c 24 40 00 48 8d 5c 24 40 44 8b f0 40 b7 01 74 5b 90'
              ' e8 a7 7e 99 ff 84 c0 74 10 0f b6 13 8d 4a 5f 80 f9 58 76')
SHRINK_STUB = """
movzx ebx, byte ptr [rsi + 0x2c]
mov eax, ebx
imul eax, ebp
xor edx, edx
div edi
cmp eax, 2
jae big
mov eax, 2
big:
mov byte ptr [rsi + 0x2c], al
mov ecx, eax
shr ecx, 1
mov byte ptr [rsi + 0x2d], cl
mov ecx, ebx
sub ecx, eax
shr ecx, 1
add r13d, ecx
imul eax, edi
xor edx, edx
div ebx
mov edi, eax
jmp 0x140694173
"""
# The aligned printf 0x140029dd4 (-> 0x140693ea0): (box, flags, x, y, [rsp+0x20] width
# limit, [rsp+0x28] colour, [rsp+0x30] align 0 left / 1 centre on x / 2 right, [rsp+0x38]
# format, arguments from [rsp+0x40]). It clears the box and puts the cursor at (x, y), as
# tb_set does at (0, 0), and sets the colour word [box+0x10], which the stubs pass on.
FMT_S = """
fmt_s:
.byte 0x25, 0x73, 0
"""
# Battle command buttons: label box x 22 -> 0 and w 60 -> 104 (the button) in 0x14024fca0;
# the label (tb_set at 0x14024e524: rcx box, r8 text) is printed centred at 52, limit 100
BATTLE_BOX = [(0x14024FDE0, '44 8b 0d f1 ac 38 02', 'mov r9d, 104'),
              (0x14024FDEE, '8b 15 dc ac 38 02', 'xor edx, edx')]
BATTLE_LABEL = (0x14024E524, 'e8 63 cb db ff')
BATTLE_LABEL_STUB = """
sub rsp, 0x58
mov qword ptr [rsp + 0x40], r8
lea rax, [rip + fmt_s]
mov qword ptr [rsp + 0x38], rax
mov dword ptr [rsp + 0x30], 1
movzx eax, word ptr [rcx + 0x10]
mov qword ptr [rsp + 0x28], rax
mov qword ptr [rsp + 0x20], 100
mov r8d, 52
xor r9d, r9d
xor edx, edx
call 0x140029dd4
add rsp, 0x58
ret
""" + FMT_S
# Gambling chips: box width [obj+0x228] 0x66 -> 136 in the constructor (read only by
# 0x14050f6e0), and the 8 tb_printf calls on these boxes (+0x358 + 8k) go through
# FIT_PRINTF_STUB: the same call with the box width [box+0x24] as the limit
CHIPS_W = (0x14050C7A8, 'c7 83 28 02 00 00 66 00 00 00', 'mov dword ptr [rbx + 0x228], 136')
# "%s Diplomacy" list of a Merchant House (constructor 0x14063d880, column table 0x1410686a0
# picked by 0x14063f720; 0x20-byte entries with the width at +0x10, static data read only
# by 0x140641140): Name 264, Feeling 226, Relation 144, Go-between 291. "Backed Daimyo"
# (ui 207, 160 px at font 30, cell drawer 0x14063c3d0, text at cell x + 10) ran 26 px past
# Relation, into the go-between name. Relation 166, Go-between 269: the total stays 925 (the
# list's width check 0x1406bede4), the widest person name (258 px + 10) still fits.
DIPLO_COLS = [(0x1410686F0, 144, 166), (0x141068710, 291, 269)]
# Current-job panel 0x140479750, Results row (0x14047a7a0: rect_text at 0x14047aae1, font 5 =
# 34 px, left at x 821; the row plate ends at 1353): "Handed over %s safely" (ui 1446) with a
# Deliver job's item reaches 617 px ("White Chrysanthemums Screen"); 7 of the 52 items the
# job generator 0x140629e50 can pick ran past the plate and the window. The stub measures the
# text (0x14002b62f: text, full, half) and draws it at font 4 (30 px), or 3 (24), only when it
# is wider than RESULTS_MAXW.
RESULTS_TEXT = (0x14047AAE1, 'e8 0f af ba ff')
RESULTS_MAXW = 1353 - 821 - 4
FIT_RECT_STUB = """
push rcx
push rdx
push r8
push r9
sub rsp, 0x28
mov rcx, rdx
mov edx, 34
mov r8d, 17
xor r9d, r9d
call 0x14002b62f
cmp eax, {maxw}
jbe fr_keep
mov dword ptr [rsp + 0x70], 4
mov rcx, qword ptr [rsp + 0x38]
mov edx, 30
mov r8d, 15
xor r9d, r9d
call 0x14002b62f
cmp eax, {maxw}
jbe fr_keep
mov dword ptr [rsp + 0x70], 3
fr_keep:
add rsp, 0x28
pop r9
pop r8
pop rdx
pop rcx
jmp 0x1400259f5
"""
# Merchant "Choose Job" list (dialog 0x140655a50, cells 0x140656190; column widths copied at
# first use by 0x140658c70 from layout 0x1425bc2f0): Job 236, Reward 144, Details 563, Budget
# 142. A Deliver job's "To Lord %s: %s x%u" (ui 1377, 30 px at cell x + 10) reaches 718 px and
# ran into the Budget cell's "---" and past the list. 96 px move from Job (the widest job,
# "Ship Goods", is 120 px + 10) to Details: the worst case ends 8 px before "---". The other
# job list (0x1406589e0) copies its widths from another table and is unchanged.
JOBLIST_W = [(0x140658D06, 0x142599B60, -96), (0x140658D7B, 0x142599BA0, +96)]
JOBLIST_W_STUB = """
here:
add ecx, {delta}
lea rax, [rip + here]
add rax, {rel}
mov dword ptr [rax], ecx
ret
"""
# Event job record (game + 0x14e20; written by 0x1402e01c0 / 0x1402e0300, read only through the
# getter 0x1402e1c40): the Site text (+0x19) is copied with a 12-byte limit (13-byte field,
# Results follows at +0x26). Longer English was cut: the default ui 1491 "Nothing special"
# (shown in the Sunomata castle job) and five person names set by event scripts (Takenaka
# Hanbee, Ando Morinari, Inaba Ittetsu, Ujiie Bokuzen, Torii Suneemon). The getter now returns
# the full text when the field holds exactly the first 12 bytes of ui 1491 or of an English
# full name longer than 12 bytes whose first 12 bytes no other name shares (SITE_TABLE). The
# record itself, and so the save files, are unchanged.
SITE_GET = (0x1402E1C8A, '48 8d 47 19 48 8b 5c 24 30')
# Words joined with the pooled "%s%s" (0x140B4D044), as the Japanese does, read glued in English.
# Negotiation panel title (0x140297c50): side (ui 100 Attackers / 99 Defenders) + ui 1783
# Demands / 1784 Offers -> "%s' %s" (a new string): "Attackers' Demands".
NEGO_FMT = (0x140297CA2, '48 8d 15 9b 53 8b 00')
# Unit setup choice menu (0x1402928a0, two copies of three items): ui 101 Troops / 102 Type +
# 1333 Change, ui 119 Skill + 588 Confirm ("TroopsChange") -> "%s %s" (0x140C12A48) with the two
# words swapped: "Change Troops", "Change Type", "Confirm Skill" (兵数変更, 兵種変更, 特技確認).
# Each item is 'mov r9, [second]; lea rdx, [fmt]; mov r8, [first]': the two loads swap
# registers (ModRM 0x0d <-> 0x05, each keeps its own address), the lea gets the new format.
SPACED_FMT = 0x140C12A48
UNIT_ITEMS = [0x1402929C8, 0x1402929E9, 0x140292A0E, 0x140292B20, 0x140292B41, 0x140292B66]
SITE_STUB = """
here:
mov rbx, qword ptr [rsp + 0x38]
lea rax, [rdi + 0x19]
cmp byte ptr [rax + 12], 0
jne st_done
lea r8, [rip + here]
add r8, {rel}
mov r9d, {count}
mov r10, r8
st_loop:
mov rdx, qword ptr [rax]
cmp rdx, qword ptr [r10]
jne st_next
mov edx, dword ptr [rax + 8]
cmp edx, dword ptr [r10 + 8]
jne st_next
movsxd rdx, dword ptr [r10 + 12]
lea rax, [r8 + rdx]
ret
st_next:
add r10, 16
dec r9d
jnz st_loop
st_done:
ret
"""

def site_table():
    """(entries, table bytes): 12-byte prefix + int32 offset of the full text, then the texts"""
    import collections, names, text, ui
    full = set()
    for r in names.load_tl().values():
        for k in ['en'] + [k for k in r if k[:1] == 's' and k[1:].isdigit()]:
            full.add(' '.join(p for p in r[k] if p).encode('ascii'))
    full.add(text.encode(ui.load_tl()[1491]))
    by = collections.defaultdict(set)
    for b in full:
        if len(b) > 12: by[b[:12]].add(b)
    keep = sorted((p, v.pop()) for p, v in by.items() if len(v) == 1)
    head, pool = b'', b''
    for p, b in keep:
        head += p + (16 * len(keep) + len(pool)).to_bytes(4, 'little')
        pool += b + b'\0'
    return len(keep), head + pool
FIT_PRINTF_SITES = [(0x14050CD9B, 'e8 98 b4 af ff'), (0x14050D0CF, 'e8 64 b1 af ff'),
                    (0x14050D7FE, 'e8 35 aa af ff'), (0x14050E147, 'e8 ec a0 af ff'),
                    (0x140510EE0, 'e8 53 73 af ff'), (0x140511170, 'e8 c3 70 af ff'),
                    (0x140513FA7, 'e8 8c 42 af ff'), (0x1405156D4, 'e8 5f 2b af ff')]
FIT_PRINTF_STUB = """
sub rsp, 0x68
mov rax, qword ptr [rsp + 0x98]
mov qword ptr [rsp + 0x50], rax
mov rax, qword ptr [rsp + 0x90]
mov qword ptr [rsp + 0x48], rax
mov qword ptr [rsp + 0x40], r9
mov qword ptr [rsp + 0x38], r8
mov dword ptr [rsp + 0x30], 0
movzx eax, word ptr [rcx + 0x10]
mov qword ptr [rsp + 0x28], rax
movzx eax, word ptr [rcx + 0x24]
mov qword ptr [rsp + 0x20], rax
xor r8d, r8d
xor r9d, r9d
call 0x140029dd4
add rsp, 0x68
ret
"""
# Travel list name column: tb_set(box rdi, 0, text r14, 0) at 0x14064a73c; rsi = the list,
# whose method +0x20 (0x14025a070) gives a column's width
HOME_TEXT = (0x14064A73C, 'e8 4b 09 9c ff')
HOME_TEXT_STUB = """
push rdi
push r12
sub rsp, 0x58
mov rdi, rcx
mov r12, r8
mov rax, qword ptr [rsi]
xor edx, edx
mov rcx, rsi
call qword ptr [rax + 0x20]
sub eax, 14
mov qword ptr [rsp + 0x20], rax
movzx eax, word ptr [rdi + 0x10]
mov qword ptr [rsp + 0x28], rax
mov dword ptr [rsp + 0x30], 0
lea rax, [rip + fmt_s]
mov qword ptr [rsp + 0x38], rax
mov qword ptr [rsp + 0x40], r12
xor r9d, r9d
xor r8d, r8d
xor edx, edx
mov rcx, rdi
call 0x140029dd4
add rsp, 0x58
pop r12
pop rdi
ret
""" + FMT_S
# Assign Workers panel (0x140525970): the person's full name (English, up to 22 bytes with
# its zero) was strcpy'd into a 17-byte slot (+0x50 + 17 * i) only to be passed on as the
# label text (r12 -> [rsp+0x28] of 0x140007c7f, which copies it at once). The fourth
# slot's overflow reached the widget pointers at +0x98. The full-name getter returns its
# text in a 256-byte slot of the name ring buffer, so the label now takes it from there.
WORKER_NAME = (0x140525A74, 'e8 1a f9 ae ff')
WORKER_NAME_STUB = """
mov r12, rdx
mov rax, rdx
ret
"""
# Guild Contest rows (0x140524310): "%s(%s)" (town with its suffix, power name: up to 39
# bytes in English) was formatted into 32-byte stack buffers, the first one right below the
# stack cookie (rbp+0x30, cookie at rbp+0x50). It now goes to a ring slot (ring_printf
# 0x140022a3e) kept in rdi, which these two stretches do not use, and the tb_printf after
# it takes the text from rdi.
GUILD_FMT = [0x140524983, 0x140524BDB]
GUILD_FMT_OLD = {0x140524983: 'e8 6d 06 b0 ff', 0x140524BDB: 'e8 15 04 b0 ff'}
GUILD_TEXT = [(0x1405249CB, '4c 8d 45 30'), (0x140524C26, '4c 8d 45 10')]
GUILD_FMT_STUB = """
here:
sub rsp, 0x28
lea rcx, [rip + here]
add rcx, {ring_rel}
call 0x140022a3e
mov rdi, rax
add rsp, 0x28
ret
"""
# Name entry reading field (issue #7): the edit loop 0x1406783d0 (all name entries: tea ware,
# shop, band, school, new officers) accepts a reading only when every character is hiragana
# (0x140008959), else it shows ui 3758 "Enter it in hiragana" and stays in the field. Without
# a Japanese input method nothing else can be typed, and the dialog has no cancel: a softlock.
# Fix: the error path itself (0x14067861a, reached only for a rejected reading) now replaces the
# reading in place with the hiragana placeholder なし ("none") and accepts it (the caller
# 0x1406724d0 reads the reading back from this same buffer, [[obj+0x30]+0x30]). Not emptied: on
# Done the caller refuses an empty reading ("A name is blank"), which only moved the softlock
# (seen in game 2026-12-07). The game turns typed Latin letters into full-width SJIS (ｋｕｒｏ), so
# an ASCII-only test did not catch them either. Any reading the check would refuse (Latin,
# katakana, kanji) becomes なし; hiragana passes the check as before and never gets here. The
# set-text hook blanks hiragana-only texts, so the placeholder is not shown in English mode.
READING_FAIL = (0x14067861A, '4c 8b 45 20 ba fc ff ff ff')
READING_ACCEPT = 0x1406786E4
READING_STUB = """
mov rax, qword ptr [rbp + 0x30]
mov rax, qword ptr [rax + 0x30]
mov dword ptr [rax], 0xB582C882
mov byte ptr [rax + 4], 0
jmp {accept}
"""
# Siege orders ward name: the aligned printf at 0x140267ca4 gets limit 136 (was r14 = 0)
WARD_MAXW = (0x140267C9C, '4c 89 74 24 20')
WARD_MAXW_STUB = """
mov qword ptr [rsp + 0x28], 136
ret
"""
# SAVE_HEADER (see the docstring). Writer 0x140444c30 (rsi = header): the place goes to +0x54
# (was strcpy to +0x44), the battle site's tail-jump strcpy to +0x54 also sets +0x53, and the
# "no battle" path no longer clears +0x54. Panel 0x140442220 (rbx = panel, [rbx+0x50] =
# header): the "In Battle" label test (je taken = "Location") and the location pointer (rcx).
SAVE_LOC_MAX = 23
SAVE_PLACE = (0x140444D72, '48 8d 4e 44 e8 18 06 bd ff')
SAVE_BATTLE = (0x140444DE8, 'e9 a6 05 bd ff')
SAVE_NO_BATTLE = (0x140444DF2, 'c6 46 54 00')
PANEL_BATTLE = (0x1404425A8, '48 8b 43 50 40 38 68 54')
PANEL_LOC = (0x1404425EE, '48 8b 43 50 b9 54 00 00 00 80 78 54 00 49 0f 44 cf 48 03 c8')
SAVE_HOUSE_W = (0x14009CDFA, '44 8d 4a 01', 'lea r9d, [rdx + 0x15]')     # house row width 100 -> 120 (x = edx = 99)
SAVE_COPY_STUB = """
mov rax, rcx
xor r8d, r8d
cp_loop:
cmp r8d, {max}
jae cp_end
mov r9b, byte ptr [rdx + r8]
test r9b, r9b
je cp_end
mov byte ptr [rcx + r8], r9b
inc r8d
jmp cp_loop
cp_end:
mov byte ptr [rcx + r8], 0
ret
"""
SAVE_PLACE_STUB = """
mov byte ptr [rcx - 0x10], 0
mov word ptr [rcx - 2], 1
jmp {copy}
"""
SAVE_BATTLE_STUB = """
mov byte ptr [rcx - 1], 1
jmp {copy}
"""
PANEL_BATTLE_STUB = """
mov rax, qword ptr [rbx + 0x50]
cmp byte ptr [rax + 0x52], 1
jne pb_old
cmp byte ptr [rax + 0x53], 0
ret
pb_old:
cmp byte ptr [rax + 0x54], 0
ret
"""
PANEL_LOC_STUB = """
mov rax, qword ptr [rbx + 0x50]
lea rcx, [rax + 0x54]
cmp byte ptr [rax + 0x52], 1
je pl_done
cmp byte ptr [rax + 0x54], 0
jne pl_done
lea rcx, [rax + 0x44]
pl_done:
ret
"""

def save_header(seg, ks):
    cp = _stub(seg, ks, SAVE_COPY_STUB.format(max=SAVE_LOC_MAX))
    _patch(seg, ks, SAVE_PLACE[0], SAVE_PLACE[1],
           'lea rcx, [rsi + 0x54]\ncall 0x%x' % _stub(seg, ks, SAVE_PLACE_STUB.format(copy=cp)))
    _patch(seg, ks, SAVE_BATTLE[0], SAVE_BATTLE[1], 'jmp 0x%x' % _stub(seg, ks, SAVE_BATTLE_STUB.format(copy=cp)))
    _patch(seg, ks, SAVE_NO_BATTLE[0], SAVE_NO_BATTLE[1], 'nop')
    _patch(seg, ks, PANEL_BATTLE[0], PANEL_BATTLE[1], 'call 0x%x' % _stub(seg, ks, PANEL_BATTLE_STUB))
    _patch(seg, ks, PANEL_LOC[0], PANEL_LOC[1], 'call 0x%x' % _stub(seg, ks, PANEL_LOC_STUB))
    _patch(seg, ks, *SAVE_HOUSE_W)
    return 6
# ALIGN: in 0x1406b57f0 (right / centre): strlen(text) * half cell -> measured width
ALIGN = [(0x1406B5860, '48 8b ce e8 8c e0 95 ff 8b 4b 08 0f af c7'),
         (0x1406B587B, '48 8b ce e8 71 e0 95 ff 8b 4b 08 0f af c7')]

# Header labels centred in a 102 px rect inside a 132 px frame (rect = frame x + 15): the
# English is wider than the rect, so centring stops at offset 0 and the text starts at the
# rect's left edge and runs past the frame. The stub widens the rect to the frame, centres
# at font 30 (4) and moves it 2 px down to stay centred on the line.
HEADER_STUB = """
sub dword ptr [r8], 15
add dword ptr [r8 + 8], 30
add dword ptr [r8 + 4], 2
mov dword ptr [rsp + 0x28], 4
mov dword ptr [rsp + 0x38], 1
jmp 0x1400259f5
"""
HEADERS = [
    # Land Route / Sea Route (0x14047d280): x = 1237 + (102 - 17 * bytes) / 2, at least 1237
    (0x14047D5CE, 'c7 44 24 20 05 00 00 00 e8 1a 84 ba ff', ''),
    # card detail category header (0x140463290): People / Titles / Sights / Battles / Techniques
    (0x140463680, 'c7 44 24 20 05 00 00 00 89 44 24 50 e8 64 23 bc ff', 'mov dword ptr [rsp + 0x50], eax\n'),
    # the same header on the other route screen (0x14047c760)
    (0x14047CAD3, 'c7 44 24 20 05 00 00 00 89 7d f8 44 89 7d fc e8 0e 8f ba ff',
     'mov dword ptr [rbp - 8], edi\nmov dword ptr [rbp - 4], r15d\n'),
]

# MAN (see the module notes). %t / %T: at 0x1406EDD44 rsi = the value without its sign,
# ebx = field width, ebp = characters written (the sign), r13b = full-width digits, rdi =
# emit callback (ecx = character). The original computes the printed length here
# (0x1406ECE60) for the padding.
MAN_T = (0x1406EDD44, '41 0f b6 d5 48 8b ce e8 10 f1 ff ff')  # movzx edx, r13b; mov rcx, rsi; call
MAN_T_LEN, MAN_T_END = 0x1406ECE60, 0x1406EDE88               # length helper; mov eax, ebp (epilogue)
MAN_T_STUB = """
    cmp rsi, 10000
    jae t_big
    movzx edx, r13b
    mov rcx, rsi
    jmp 0x%(len)x
t_big:
    add rsp, 8
    sub rsp, 0x40
    lea r12, [rsp + 0x40]
    mov r15, r12
    mov rax, rsi
    mov r10d, 10
    xor r11d, r11d
t_digit:
    cmp r11d, 3
    jne t_put
    dec r12
    mov byte ptr [r12], 0x2c
    xor r11d, r11d
t_put:
    xor edx, edx
    div r10
    add dl, 0x30
    dec r12
    mov byte ptr [r12], dl
    inc r11d
    test rax, rax
    jnz t_digit
    mov rsi, r15
    sub rsi, r12
    mov r14d, ebx
    sub r14d, esi
    mov ebx, r14d
t_pad:
    test ebx, ebx
    jle t_padded
    mov ecx, 0x20
    call rdi
    dec ebx
    jmp t_pad
t_padded:
    add ebp, r14d
    add ebp, esi
t_out:
    movsx ecx, byte ptr [r12]
    call rdi
    inc r12
    cmp r12, r15
    jb t_out
    add rsp, 0x40
    jmp 0x%(end)x
"""
# %k / %K: at 0x140692439 r15d = the value without its sign (in 10,000s), rdi + ebx = where
# the text goes on, ebx = its length so far; 0x14069226C takes the next argument and goes on.
MAN_K = (0x140692439, 'b8 ad 8b db 68')                         # mov eax, 0x68db8bad (÷ 10000)
MAN_K_NEXT = 0x14069226C
MAN_K_STUB = """
    mov eax, r15d
    imul rax, rax, 10000
    mov r8, rax
    xor ecx, ecx
    mov r10d, 10
k_count:
    xor edx, edx
    div r10
    inc ecx
    test rax, rax
    jnz k_count
    lea eax, [rcx - 1]
    xor edx, edx
    mov r11d, 3
    div r11d
    add eax, ecx
    movsxd rdx, ebx
    lea r9, [rdi + rdx]
    add ebx, eax
    add r9, rax
    mov byte ptr [r9], 0
    mov rax, r8
    xor r11d, r11d
k_digit:
    cmp r11d, 3
    jne k_put
    dec r9
    mov byte ptr [r9], 0x2c
    xor r11d, r11d
k_put:
    xor edx, edx
    div r10
    add dl, 0x30
    dec r9
    mov byte ptr [r9], dl
    inc r11d
    test rax, rax
    jnz k_digit
    jmp 0x%(next)x
"""

def man(seg, ks):
    _patch(seg, ks, MAN_T[0], MAN_T[1],
           'call 0x%x' % _stub(seg, ks, MAN_T_STUB % {'len': MAN_T_LEN, 'end': MAN_T_END}))
    _patch(seg, ks, MAN_K[0], MAN_K[1], 'jmp 0x%x' % _stub(seg, ks, MAN_K_STUB % {'next': MAN_K_NEXT}))

def widths(seg, ks):
    n = 0
    for f, size, count in LABEL_W_FUNCS:
        o = seg.va2off(f)
        old, new = bytes.fromhex('41 b9 66 00 00 00'), bytes.fromhex('41 b9') + LABEL_W.to_bytes(4, 'little')
        hits = [i for i in range(size - 5) if bytes(seg.exe[o + i:o + i + 6]) == old]
        assert len(hits) == count, (hex(f), len(hits))
        for i in hits:
            seg.exe[o + i:o + i + 6] = new
        n += len(hits)
    for at, old, src in WIDTH_PATCHES:
        _patch(seg, ks, at, old, src)
    _patch(seg, ks, ROLE_MAXW[0], ROLE_MAXW[1], 'call 0x%x' % _stub(seg, ks, ROLE_MAXW_STUB))
    _patch(seg, ks, SHRINK_AT, SHRINK_OLD, 'jmp 0x%x' % _stub(seg, ks, SHRINK_STUB))
    _patch(seg, ks, *BUTTON_LABEL)
    for at, old in ALIGN:
        _patch(seg, ks, at, old, 'mov eax, dword ptr [rsp + 0x80]\nmov ecx, dword ptr [rbx + 8]')
    hs = _stub(seg, ks, HEADER_STUB)
    for at, old, pre in HEADERS:
        _patch(seg, ks, at, old, pre + 'call 0x%x' % hs)
    for at, old, new in DIPLO_COLS:
        o = seg.va2off(at)
        assert int.from_bytes(seg.exe[o:o + 4], 'little') == old, hex(at)
        seg.exe[o:o + 4] = new.to_bytes(4, 'little')
    for at, old, src in BATTLE_BOX + [CHIPS_W]:
        _patch(seg, ks, at, old, src)
    _patch(seg, ks, BATTLE_LABEL[0], BATTLE_LABEL[1], 'call 0x%x' % _stub(seg, ks, BATTLE_LABEL_STUB))
    fp = _stub(seg, ks, FIT_PRINTF_STUB)
    for at, old in FIT_PRINTF_SITES:
        _patch(seg, ks, at, old, 'call 0x%x' % fp)
    _patch(seg, ks, HOME_TEXT[0], HOME_TEXT[1], 'call 0x%x' % _stub(seg, ks, HOME_TEXT_STUB))
    _patch(seg, ks, WARD_MAXW[0], WARD_MAXW[1], 'call 0x%x' % _stub(seg, ks, WARD_MAXW_STUB))
    _patch(seg, ks, WORKER_NAME[0], WORKER_NAME[1], 'call 0x%x' % _stub(seg, ks, WORKER_NAME_STUB))
    rs = _stub(seg, ks, READING_STUB.format(accept=hex(READING_ACCEPT)))
    _patch(seg, ks, READING_FAIL[0], READING_FAIL[1], 'jmp 0x%x' % rs)
    import names
    va = seg.add(b'', align=16, share=False)
    gs = _stub(seg, ks, GUILD_FMT_STUB.format(ring_rel=names.RING - va))
    assert gs == va
    for at in GUILD_FMT:
        _patch(seg, ks, at, GUILD_FMT_OLD[at], 'call 0x%x' % gs)
    for at, old in GUILD_TEXT:
        _patch(seg, ks, at, old, 'mov r8, rdi')
    _patch(seg, ks, RESULTS_TEXT[0], RESULTS_TEXT[1],
           'call 0x%x' % _stub(seg, ks, FIT_RECT_STUB.format(maxw=RESULTS_MAXW)))
    for at, dst, delta in JOBLIST_W:
        o = seg.va2off(at)
        old = bytes(seg.exe[o:o + 6])
        assert old[:2] == b'\x89\x0d' and at + 6 + int.from_bytes(old[2:], 'little', signed=True) == dst, hex(at)
        va = seg.add(b'', align=16, share=False)
        assert _stub(seg, ks, JOBLIST_W_STUB.format(delta=delta, rel=dst - va)) == va
        _patch(seg, ks, at, old.hex(), 'call 0x%x' % va)
    count, table = site_table()
    tv = seg.add(table, align=16, share=False)
    va = seg.add(b'', align=16, share=False)
    assert _stub(seg, ks, SITE_STUB.format(rel=tv - va, count=count)) == va
    _patch(seg, ks, SITE_GET[0], SITE_GET[1], 'call 0x%x' % va)
    fv = seg.add(b"%s' %s\0", share=False)
    _patch(seg, ks, NEGO_FMT[0], NEGO_FMT[1], 'lea rdx, [rip + 0x%x]' % (fv - (NEGO_FMT[0] + 7)))
    o = seg.va2off(SPACED_FMT)
    assert bytes(seg.exe[o:o + 6]) == b'%s %s\0'
    for at in UNIT_ITEMS:
        o = seg.va2off(at)
        b = bytes(seg.exe[o:o + 21])
        assert b[:3] == bytes.fromhex('4c 8b 0d') and b[7:10] == bytes.fromhex('48 8d 15') and b[14:17] == bytes.fromhex('4c 8b 05'), hex(at)
        assert at + 14 + int.from_bytes(b[10:14], 'little', signed=True) == 0x140B4D044, hex(at)
        seg.exe[o + 2] = 0x05
        seg.exe[o + 16] = 0x0D
        _patch(seg, ks, at + 7, b[7:14].hex(), 'lea rdx, [rip + 0x%x]' % (SPACED_FMT - (at + 14)))
    return n

def _stub(seg, ks, src):
    va = seg.add(b'', align=16, share=False)
    assert seg.add(bytes(ks.asm(src, va)[0]), share=False) == va
    return va

def _patch(seg, ks, at, old, asm_src, pad=True):
    o = seg.va2off(at)
    old = bytes.fromhex(old)
    if bytes(seg.exe[o:o + len(old)]) != old:
        raise SystemExit('uihooks: patch %X: expected %s, found %s' % (at, old.hex(), seg.exe[o:o + len(old)].hex()))
    b = bytes(ks.asm(asm_src, at)[0])
    assert len(b) <= len(old), (hex(at), len(b))
    seg.exe[o:o + len(old)] = b + (b'\x90' * (len(old) - len(b)) if pad else old[len(b):])

def apply(seg):
    import keystone
    ks = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_64)
    va = seg.add(b'', align=16, share=False)
    code = bytes(ks.asm(CARD_STUB.format(half=CARD_W // 2), va)[0])
    assert seg.add(code, share=False) == va
    for at, old, src in CARD_PATCHES:
        _patch(seg, ks, at, old, src)
    _patch(seg, ks, CARD_TEXT[0], CARD_TEXT[1], 'call 0x%x' % va)
    va = seg.add(b'', align=16, share=False)
    assert seg.add(bytes(ks.asm(EMPTY_STUB, va)[0]), share=False) == va
    _patch(seg, ks, CARD_READING[0], CARD_READING[1], 'call 0x%x' % va)
    va = seg.add(b'', align=16, share=False)
    src = SHOW_STUB.format(arr_rel=SHOW_ARRAY - va,
                           tbl='\n'.join('.long %d' % x for x in SHOW_X),
                           merch=', '.join(str(c) for c in b'Merchants\0'))
    assert seg.add(bytes(ks.asm(src, va)[0]), share=False) == va
    _patch(seg, ks, SHOW_SITE[0], SHOW_SITE[1], 'call 0x%x' % va)
    va = seg.add(b'', align=16, share=False)
    src = SHOW_CURSOR_STUB.format(tbl='\n'.join('.long %d' % x for x in SHOW_X))
    assert seg.add(bytes(ks.asm(src, va)[0]), share=False) == va
    _patch(seg, ks, SHOW_CURSOR_SITE[0], SHOW_CURSOR_SITE[1], 'call 0x%x' % va)
    at, old, target = BASEMAP_FMT
    _patch(seg, ks, at, old, 'lea r8, [rip + 0x%x]' % (target - (at + 7)))
    tbl = '\n'.join('.long %d' % x for x in BASEMAP_X)
    for (at, old), src in ((BASEMAP_LABEL, BASEMAP_LABEL_STUB), (BASEMAP_BOX, BASEMAP_BOX_STUB),
                           (BASEMAP_HOVER, BASEMAP_HOVER_STUB)):
        _patch(seg, ks, at, old, "call 0x%x" % _stub(seg, ks, src.format(tbl=tbl, dx=BASEMAP_LABEL_DX)))
    for at, src_va, delta in COLWIDTH:
        o = seg.va2off(at)
        disp = int.from_bytes(seg.exe[o + 2:o + 6], 'little', signed=True)
        assert seg.exe[o:o + 2] == b'\x8b\x05' and at + 6 + disp == src_va, hex(at)
        va = seg.add(b'', align=16, share=False)
        code = bytes(ks.asm(COLWIDTH_STUB.format(rel=src_va - va, delta=delta), va)[0])
        assert seg.add(code, share=False) == va
        _patch(seg, ks, at, seg.exe[o:o + 6].hex(), 'call 0x%x' % va)
    battle_title(seg, ks)
    count(seg, ks)
    order_unit(seg, ks)
    widths(seg, ks)
    save_header(seg, ks)
    man(seg, ks)
    return (7 + 11 + len(COLWIDTH) + len(WIDTH_PATCHES) + 3 + len(ALIGN) + len(HEADERS)
            + len(BATTLE_BOX) + 1 + 1 + len(FIT_PRINTF_SITES) + 2
            + 1 + len(GUILD_FMT) + len(GUILD_TEXT) + len(DIPLO_COLS) + 1 + len(JOBLIST_W) + 1
            + 1 + len(UNIT_ITEMS) + 2)

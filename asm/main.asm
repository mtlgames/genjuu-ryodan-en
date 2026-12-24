; English text engine (docs/re/english-engine.md). Assembled onto the ROM by tools/build.py, which first writes the
; fonts, tables and text and passes their addresses in build/gen/layout.asm.
lorom
incsrc "../build/gen/layout.asm"

; --- free RAM (seeded and toured on the original ROM: never written) ---
!SHADOW = $7F0000               ; page 1 of the menu font, uploaded whole by the game's own font transfers
!WINMAP = $7F0000               ; + $F800: the text layer's VRAM words as the window lists left them ($400 words)
!OWNER = $7EFD00                ; per cell: address of the tilemap word that shows it, 0 = never used
!COVER = !OWNER                 ; rows of the font under the screen's own graphics, as bits; cell 0 is never in the pool
!PEND_S = !OWNER+$1E0           ; the last tile map sent from bank 7E: source, bytes (0 = none), VRAM word (cells F0-FF don't exist)
!PEND_N = !OWNER+$1E2
!PEND_V = !OWNER+$1E4
!WINLAYER = !OWNER+$1E6         ; VRAM word of the map that holds the texts of the windows
!BLANKED = !OWNER+$1E8          ; 1 = the screen is blank and a load of the new one was seen
!LEAVING = !OWNER+$1EA          ; byte: 1+ = some !SHOWN is 2
!SHOWN = $7EFF00                ; byte per cell: page of the VRAM map that shows it; 2 = replaced in a window, the list is not sent
                                ; yet; 1 = from an older screen; 0 = not sent yet, or in a window
!SCENE = $7EFC80              ; 4 names of the battle scene, $20 each: !NAME, then the tilemap words that show it
!V = $1850                    ; 46 free bytes in low RAM, also used as a direct page
!PX = !V+$00                    ; pen: pixel inside the current cell
!GW = !V+$02
!CELL = !V+$04                  ; current cell as an offset into the shadow, FFFF = none yet, FFFE = field full
!DEST = !V+$06                  ; tilemap address of the next cell
!BDEL = !V+$08                  ; from the upper to the lower word
!STEP = !V+$0A
!ATTR = !V+$0C
!MAXC = !V+$0E                  ; cells left in the field
!P = $10                        ; text pointer, 3 bytes: direct page only (D = !V)
!BUSY = !V+$13                  ; byte, not 0 = a text is half drawn: the NMI keeps the game's transfers back
!LIM = !V+$14                   ; characters left at most
!RING = !V+$16
!DIRTY = !V+$18                 ; one bit per row of 16 cells waiting for the NMI
!BASE = !V+$1A                  ; VRAM page of the font on this screen, FF = none yet
!T1 = !V+$1C
!T2 = !V+$1E
!CODE = !V+$20
!OWN = !V+$22
!NC = !V+$24                    ; cells used by the last name
!NAME = !V+$26                  ; type * 2 and id of the name the battle scene draws next
!CLIP = !V+$28                  ; QA: letters dropped because the field was full
!OVF = !V+$2A                   ; QA: cells taken although all were on screen
!S = !V+$2C

macro leave()
    SEP #$20
    STZ.w !BUSY
    PLD
    PLB
    PLP
endmacro

macro ret_m8()
    %leave()
    RTL
endmacro

macro enter()                   ; 16-bit, own direct page and data bank
    PHP
    PHB
    PHD
    PHK
    PLB
    SEP #$20
    INC.w !BUSY
    REP #$30
    PHA
    LDA.w #!V
    TCD
    PLA
endmacro

; ============================================================ code
org !CODE_AT

; --- boot: fill the shadow font ---
boot:
    JSL $818A86                 ; displaced
    PHP
    PHB
    REP #$30
    LDX.w #!FONT_PAGE
    LDY #$0000
    LDA #$1FFF
    MVN $7F,!FONT_PAGE_BANK
    PHK
    PLB
    LDA #$0000
    LDX #$01FE
-   STA.l !OWNER,x
    DEX
    DEX
    BPL -
    LDX #$00FE
-   STA.l !SHOWN,x
    DEX
    DEX
    BPL -
    LDA #$FFFF
    STA.l !SCENE+$00
    STA.l !SCENE+$20
    STA.l !SCENE+$40
    STA.l !SCENE+$60
    JSR clear_winmap
    STZ.w !DIRTY
    STZ.w !RING
    STZ.w !CLIP
    STZ.w !OVF
    LDA #$00FF
    STA.w !BASE
    LDA #$FFFF
    STA.w !CELL
    PLB
    PLP
    RTL

clear_winmap:
    LDA #$0000
    LDX #$07FE
-   STA.l !WINMAP+$F800,x
    DEX
    DEX
    BPL -
    RTS

; --- a transfer record was read: remember where the font goes (A = VRAM page, M8) ---
font_load:
    LDA $8180F0,x               ; displaced
    PHA
    PHP
    PHX
    PHB
    PHK
    PLB
    REP #$30
    JSR sent                    ; the one before is in VRAM by now
    LDA.w $005C                 ; the first load since the screen went blank: a new screen, and whatever is older has only a
    AND #$00FF                  ; weak claim to its cell (see purge)
    BEQ ++
    LDA.l !BLANKED
    BNE ++
    SEP #$20
    LDX #$00EF
-   LDA.l !SHOWN,x
    BEQ +
    LDA #$01
    STA.l !SHOWN,x
+   DEX
    BNE -
    LDA #$01
    STA.l !BLANKED
    REP #$20
++
    LDA.w $006A                 ; $69-$6B source, $6C size
    AND #$FF00
    CMP #$7E00
    BNE +
    LDA.w $0069
    STA.l !PEND_S
    LDA.w $006C
    STA.l !PEND_N
    LDA $04,s                   ; page in the high byte
    AND #$FF00
    STA.l !PEND_V
    LDA.w $005C                 ; blank: the load follows at once
    AND #$00FF
    BEQ .graphics
    JSR sent
    BRA .graphics
+   CMP #$7F00
    BNE .graphics
    LDA $05,s
    AND #$00FF
    STA.w !BASE
    STZ.w !DIRTY                ; the whole shadow goes now
    LDY #$0000
    CMP #$0070                  ; screen 05 with the font at $7000 (world map, results, name entry): its graphics for codes
    BNE +                       ; 60-7F and E0-FF are loaded after the first texts are drawn, so keep off from the start
    LDA.w $0043
    AND #$00FF
    CMP #$0005
    BNE +
    LDY #$C0C0
+   TYA
    STA.l !COVER
    JSR clear_winmap
    BRA .done
; Graphics over rows of the font (the world map puts MAP and its digits on codes 60-7F): no letters there until the next font.
.graphics
    LDA.w !BASE
    CMP #$00FF
    BEQ .done
    LDA.w $006C
    CLC
    ADC #$01FF
    XBA
    AND #$00FF
    LSR
    TAY                         ; rows of 16 cells, $200 bytes each
    LDA $05,s
    AND #$00FF
    SEC
    SBC.w !BASE
    ASL
    TAX                         ; first row * 2, below 0 = far above $20
-   CPX #$0020
    BCS +
    LDA.l !COVER
    ORA.w bits,x
    STA.l !COVER
    LDA.w bits,x
    TRB.w !DIRTY
+   INX
    INX
    DEY
    BNE -
.done
    PLB
    PLX
    PLP
    PLA
    RTL

; --- the tile map !PEND_* is in VRAM: note the page on the cells it shows, release the cells it replaced (M16 X16) ---
; A cell's word in WRAM alone doesn't tell: the game fills one buffer for several maps, and leaves old texts in others.
sent:
    LDA.l !PEND_N
    BNE +
    RTS
+   STA.w !T2
    LDA.l !PEND_S
    STA.w !T1
    LDA.l !PEND_V
    STA.w !CODE
    LDA.w !T2                   ; pages it replaces: first and after the last
    LSR
    CLC
    ADC.w !CODE
    XBA
    AND #$00FF
    STA.w !NC
    LDA.w !CODE
    XBA
    AND #$00FF
    STA.w !S
    LDX #$01DE                  ; cell EF * 2
.cell
    LDA.l !OWNER,x
    BEQ .next
    SEC
    SBC.w !T1
    CMP.w !T2
    BCS .other
    LSR
    CLC
    ADC.w !CODE
    PHA                         ; its place in VRAM
    PHX
    LDA.l !OWNER,x
    TAX
    LDA.l $7E0000,x
    PLX
    EOR.w !TILES,x
    AND #$03FF
    BNE .gone
    PHX
    TXA
    LSR
    TAX
    LDA $03,s
    XBA
    SEP #$20
    STA.l !SHOWN,x
    REP #$20
    PLX
    PLA
    BRA .next
.gone
    PLA
.other
    PHX
    TXA
    LSR
    TAX
    LDA.l !SHOWN,x
    AND #$00FF
    CMP.w !S
    BCC +
    CMP.w !NC
    BCS +
    SEP #$20
    LDA #$00
    STA.l !SHOWN,x
    REP #$20
+   PLX
.next
    DEX
    DEX
    BNE .cell
    LDA.w !CODE                 ; the map of the windows: the mirror gets the words that were sent
    AND #$FC00
    CMP.l !WINLAYER
    BNE +
    LDA.w !CODE
    AND #$03FF
    ASL
    ORA #$F800
    TAY
    EOR #$FFFF                  ; bytes up to the end of the map, less one
    CMP.w !T2
    BCC ++
    LDA.w !T2
    DEC
++  LDX.w !T1
    PHB
    MVN $7F,$7E
    PLB
+   LDA #$0000
    STA.l !PEND_N
    RTS

; --- before each screen handler (A = screen, M16 X16): it may fill the buffer again that the NMI just sent ---
before_handler:
    AND #$00FF                  ; displaced
    ASL
    PHA
    LDA $65                     ; 0 = the queued transfer was sent
    AND #$00FF
    BNE +
    PHB
    PHK
    PLB
    JSR sent
    PLB
+   LDA $70                     ; 0 = the window list was sent: the letters it replaced are gone
    BNE +
    LDA.l !LEAVING
    AND #$00FF
    BEQ +
    SEP #$20
    LDX #$00EF
-   LDA.l !SHOWN,x
    CMP #$02
    BNE ++
    LDA #$00
    STA.l !SHOWN,x
++  DEX
    BNE -
    LDA #$00
    STA.l !LEAVING
    REP #$20
+   PLA
    RTL

; --- after each screen handler: the window list goes to VRAM next, mirror its text layer ---
main_loop:
    LDA $5C
    BNE +
    STA.l !BLANKED
+   LDX $72                     ; displaced
    STX $70
    BNE +
    RTL
+   PHP
    REP #$30
-   DEX
    DEX
    BPL +
    PLP
    RTL
+   LDA $7E2D10,x
    BIT #$0400
    BEQ -
    BIT #$0800
    BNE .second
    PHA
    AND #$FC00
    STA.l !WINLAYER
    PLA
    AND #$03FF
    ASL
    PHX
    PHA
    LDA $7E2F10,x
    PLX
    STA.l !WINMAP+$F800,x
    BIT #$0210                  ; the game shows a text again at another place: its cells belong there now (upper halves)
    BNE +
    PHX
    PHA
    AND #$01E0                  ; tile -> cell * 2
    PHA
    LDA $03,s
    AND #$000F
    ASL
    ORA $01,s
    PLX
    PLX
    PLX                         ; its place in the mirror
    PHX
    TAX
    BEQ ++                      ; !OWNER of cell 0 and of F0-FF: other variables
    CMP #$01E0
    BCS ++
    LDA $01,s
    ORA #$F800
    STA.l !OWNER,x
++  PLX
+   PLX
    BRL -
.second                         ; the summon list has a map of its own ($6C00): no mirror, note the page
    PHX
    PHA
    LDA $7E2F10,x
    BIT #$0210
    BNE +
    PHA
    AND #$01E0                  ; tile -> cell
    LSR
    PHA
    LDA $03,s
    AND #$000F
    ORA $01,s
    PLX
    PLX
    TAX
    BEQ +
    CMP #$00F0
    BCS +
    SEP #$20
    LDA $02,s
    STA.l !SHOWN,x
    REP #$20
+   PLA
    PLX
    BRL -

; --- NMI (M8 X16, D 0, bank 80) ---
; The game queues the transfer of a map before it draws the text into it, and its own drawing took less than a frame: while
; a text is being drawn, the queue waits. The palette and the split of the status bar can't: they are sent on every frame.
nmi:
    LDA.w !BUSY
    BNE .busy
    LDA $71                     ; displaced
    BNE .list
    RTL
.busy
    REP #$20
    PLA                         ; drop the return address (3 bytes)
    SEP #$20
    PLA
    JML $808618                 ; past the transfers
.list
    REP #$20
    PLA
    SEP #$20
    PLA
    JML $80860C

; Changed rows of the shadow go last, after the game's transfers and registers, for as long as the vblank lasts.
nmi_rows:
    STA $06A5                   ; displaced
    STA $420C
    LDX.w !DIRTY
    BNE +
    RTL
+   LDA.w !BASE
    CMP #$FF
    BNE +
    LDX #$0000
    STX.w !DIRTY
    RTL
+   PHB
    PHK
    PLB
    LDX #$1801
    STX $4300
    LDA #$80
    STA $2115
    LDA #$7F
    STA $4304
    STZ $2116
    LDX #$0000
.row
    REP #$20
    LDA.w bits,x
    BIT.w !DIRTY
    BEQ .next
    SEP #$20
    LDA $213F                   ; a row takes 4 lines: start it on line 225-255 only
    LDA $2137
    LDA $213D
    CMP #$E1
    BCC .full
    LDA $213D
    LSR
    BCS .full
    REP #$20
    LDA.w bits,x
    TRB.w !DIRTY
    TXA                         ; row * 2 -> row * $200
    XBA
    STA $4302
    LDA #$0200
    STA $4305
    TXA
    LSR
    CLC
    ADC.w !BASE
    XBA
    STA $2116
    SEP #$20
    LDA #$01
    STA $420B
.next
    INX
    INX
    CPX #$0020
    BCC .row
.full
    SEP #$20
    PLB
    RTL

bits:
    dw $0001,$0002,$0004,$0008,$0010,$0020,$0040,$0080,$0100,$0200,$0400,$0800,$1000,$2000,$4000,$8000

; --- NMI: the window word list, last entry first (M8 X16, D 0). The game's loop fits about 210 entries in a vblank, a
; widened window has up to 256: unrolled, with the PPU as direct page ---
macro window_word(at)
    LDA.w $2D10+<at>,x
    STA.b $16
    LDA.w $2F10+<at>,x
    STA.b $18
endmacro

window_list:
    LDX $70
    BNE +
    RTL
+   PHB
    PHD
    REP #$20
    LDA #$2100
    TCD
    SEP #$20
    LDA #$7E
    PHA
    PLB
    REP #$20
-   TXA
    AND #$000F
    BEQ .blocks
    DEX
    DEX
    %window_word(0)
    BRA -
.blocks
    TXA
    BEQ .done
    SEC
    SBC #$0010
    TAX
    %window_word(14)
    %window_word(12)
    %window_word(10)
    %window_word(8)
    %window_word(6)
    %window_word(4)
    %window_word(2)
    %window_word(0)
    BRA .blocks
.done
    PLD
    PLB
    STZ $70
    STZ $72
    SEP #$20
    RTL

; --- wait until the NMI has sent every row (16-bit, own bank) ---
flush:
    LDA $005C
    AND #$00FF
    BNE .done                   ; forced blank: the font transfer of the screen takes the shadow
    LDY #$0000                  ; about 10 frames at most: never hang
-   LDA.w !DIRTY
    BEQ .done
    NOP
    NOP
    DEY
    BNE -
.done
    RTS

; ============================================================ letters
; Draw the letter in A at the pen. put_code: + $100 = the letter of the story font.
put:
    AND #$00FF
put_code:
    STA.w !CODE
    TAX
    LDA.w !WIDTHS,x
    AND #$00FF
    BEQ .rts
    STA.w !GW
    LDA.w !CELL
    CMP #$FFFF
    BNE +
    JSR newcell
    LDA.w !CELL
+   CMP #$FFFE
    BEQ .rts
    LDA.w !PX
    ASL
    TAX
    JSR (.first,x)
    JSR dirty
    LDA.w !PX
    TAY                         ; Y = shift of this letter
    CLC
    ADC.w !GW
    CMP #$0008
    BCS .over
    STA.w !PX
.rts
    RTS
.over
    SBC #$0008
    STA.w !PX
    LDA #$FFFF
    STA.w !CELL
    LDA.w !PX
    BEQ .rts
    DEC                         ; one pixel is the gap after the letter, only signs 8 wide fill it: in a full field nothing is cut
    BNE +
    LDA.w !GW
    CMP #$0008
    BEQ +
    LDA.w !MAXC
    BEQ .rts
+   PHY
    JSR newcell
    PLA
    LDX.w !CELL
    CPX #$FFFE
    BEQ .rts
    ASL
    TAX
    JSR (.second,x)
    JMP dirty

.first
    dw f0,f1,f2,f3,f4,f5,f6,f7
.second
    dw s0,s1,s2,s3,s4,s5,s6,s7

; One pass over the 16 rows; the wanted byte ends up in both bit planes.
macro rows(shift, second)
    LDA.w !CODE
    ASL #4
    TAY
    LDX.w !CELL
    LDA #$0010
    STA.w !T2
?row:
    LDA.w !FONT-1,y
    AND #$FF00
    BEQ ?blank
    if <shift> > 0
        LSR #<shift>
    endif
    if <second>
        AND #$00FF
    else
        AND #$FF00
    endif
    STA.w !T1
    XBA
    ORA.w !T1
    ORA.l !SHADOW,x
    STA.l !SHADOW,x
?blank:
    INY
    INX
    INX
    DEC.w !T2
    LDA.w !T2
    BEQ ?end
    CMP #$0008
    BNE ?row
    TXA                         ; lower tile
    CLC
    ADC #$00F0
    TAX
    BRA ?row
?end:
    RTS
endmacro

f0: %rows(0, 0)
f1: %rows(1, 0)
f2: %rows(2, 0)
f3: %rows(3, 0)
f4: %rows(4, 0)
f5: %rows(5, 0)
f6: %rows(6, 0)
f7: %rows(7, 0)
s0: RTS
s1: %rows(1, 1)
s2: %rows(2, 1)
s3: %rows(3, 1)
s4: %rows(4, 1)
s5: %rows(5, 1)
s6: %rows(6, 1)
s7: %rows(7, 1)

; Mark the current cell's row; after drawing, so the NMI never clears the bit of a half-drawn letter.
dirty:
    LDA.w !CELL
    XBA
    AND #$001E
    TAX
    LDA.l !COVER
    EOR #$FFFF
    AND.w bits,x
    TSB.w !DIRTY
    RTS

; Take a free cell, clear it, show it at !DEST and step on.
newcell:
    LDA.w !MAXC
    BNE +
    INC.w !CLIP
    LDA #$FFFE
    STA.w !CELL
    RTS
+   DEC.w !MAXC
    INC.w !NC
    LDA.w !DEST
    STA.w !OWN
    CMP #$2F10                  ; the window list is reused: own the mirrored VRAM word instead
    BCC +
    CMP #$3110
    BCS +
    TAX
    LDA.l $7DFE00,x             ; its address, from the list at $7E:2D10
    PHA
    AND #$03FF
    ASL
    ORA #$F800
    STA.w !OWN
    PLA
    AND #$0800
    BEQ +
    INC.w !OWN                  ; odd: the map without a mirror
+   JSR alloc                   ; X = cell * 2
    LDA.w !OWN
    STA.l !OWNER,x
    LDA.w !TILES,x
    PHA
    ASL #4
    STA.w !CELL
    TAX
    LDA #$0000
    STA.l !SHADOW+$00,x
    STA.l !SHADOW+$02,x
    STA.l !SHADOW+$04,x
    STA.l !SHADOW+$06,x
    STA.l !SHADOW+$08,x
    STA.l !SHADOW+$0A,x
    STA.l !SHADOW+$0C,x
    STA.l !SHADOW+$0E,x
    STA.l !SHADOW+$100,x
    STA.l !SHADOW+$102,x
    STA.l !SHADOW+$104,x
    STA.l !SHADOW+$106,x
    STA.l !SHADOW+$108,x
    STA.l !SHADOW+$10A,x
    STA.l !SHADOW+$10C,x
    STA.l !SHADOW+$10E,x
    JSR dirty
    PLA
    ORA.w !ATTR
    PHA
    LDA.w !OWN
    CMP #$F800
    BCC +
    LSR
    BCS ++
    LDX.w !OWN                  ; the letter it replaces stays on the screen until the NMI sends the list
    LDA.l !WINMAP,x
    BIT #$0210
    BNE .new
    PHA
    AND #$01E0                  ; tile -> cell * 2
    PHA
    LDA $03,s
    AND #$000F
    ASL
    ORA $01,s
    PLX
    PLX
    TAX
    BEQ .new
    LDA.l !OWNER,x
    CMP.w !OWN
    BNE .new
    TXA
    LSR
    TAX
    SEP #$20
    LDA #$02
    STA.l !SHOWN,x
    STA.l !LEAVING
    REP #$20
.new
    LDX.w !OWN
    LDA $01,s
    STA.l !WINMAP,x
    BRA +
++  LDX.w !DEST
    LDA.l $7DFE00,x
    LDX.w !RING                 ; the cell alloc gave
    SEP #$20
    XBA
    STA.l !SHOWN,x
    REP #$20
+   PLA
    JSR word
    LDA.w !DEST
    CLC
    ADC.w !STEP
    STA.w !DEST
    RTS

; Tilemap word A and its lower half at !DEST.
word:
    LDX.w !DEST
    STA.l $7E0000,x
    ORA #$0010
    PHA
    TXA
    CLC
    ADC.w !BDEL
    TAX
    PLA
    STA.l $7E0000,x
    RTS

; A cell is taken while a map in VRAM shows it (!SHOWN) or its word in WRAM still names it (drawn, not sent yet - or left over
; from an old screen: when no other cell is free, purge gives those back).
alloc:
    JSR .search
    BCC +
    JSR purge
    JSR .search
    BCC +
    JSR replaced
    JSR .search
    BCS ++
+   RTS
++  INC.w !OVF
-   LDA.w !RING                 ; all on screen: reuse the oldest
    INC
    AND #$00FF
    STA.w !RING
    TAX
    LDA.w !POOL,x
    AND #$00FF
    BEQ -
    TXA
    ASL
    TAX
    BRA .take
.search
    LDY #$0100
.next
    LDA.w !RING
    INC
    AND #$00FF
    STA.w !RING
    TAX
    LDA.w !POOL,x
    AND #$00FF
    BEQ .skip
    TXA
    LSR #3
    AND #$001E
    TAX
    LDA.l !COVER
    AND.w bits,x
    BNE .skip
    LDX.w !RING
    LDA.l !SHOWN,x
    AND #$00FE
    BNE .skip
    LDA.w !RING
    ASL
    TAX
    LDA.l !OWNER,x
    BEQ .take
    PHX
    TAX
    CMP #$F800
    BCS +
    LDA.l $7E0000,x
    BRA ++
+   LDA.l !WINMAP,x
++  PLX
    EOR.w !TILES,x
    AND #$03FF
    BNE .take                   ; the word shows something else by now
.skip
    DEY
    BNE .next
    SEC
    RTS
.take                           ; X = cell * 2
    PHX
    TXA
    LSR
    TAX
    SEP #$20
    LDA #$00
    STA.l !SHOWN,x
    REP #$20
    PLX
    CLC
    RTS

; Give back the cells of old screens (!SHOWN = 1), but not the 64 before the ring: a text may be drawn before its screen's font.
purge:
    LDX #$00EF
-   LDA.l !SHOWN,x
    AND #$00FF
    CMP #$0001
    BNE +
    TXA                         ; !RING - X
    EOR #$FFFF
    SEC
    ADC.w !RING
    AND #$00FF
    CMP #$0040
    BCC +
    PHX
    TXA
    ASL
    TAX
    LDA #$0000
    STA.l !OWNER,x
    PLX
    SEP #$20
    STA.l !SHOWN,x
    REP #$20
+   DEX
    BNE -
    RTS

; Still none: a long text is being replaced, and VRAM shows the old one until the new map is sent. Give back the cells whose word
; in WRAM shows something else by now (the old text may flicker, no text that stays is touched).
replaced:
    LDX #$01DE
-   LDA.l !OWNER,x
    BEQ +
    BIT #$0001                  ; the map without a mirror: no word to look at
    BNE +
    PHX
    TAX
    CMP #$F800
    BCS ++
    LDA.l $7E0000,x
    BRA +++
++  LDA.l !WINMAP,x
+++ PLX
    EOR.w !TILES,x
    AND #$03FF
    BEQ +
    PHX
    TXA
    LSR
    TAX
    SEP #$20
    LDA #$00
    STA.l !SHOWN,x
    REP #$20
    PLX
+   DEX
    DEX
    BNE -
    RTS

; New cell for the next letter.
break:
    STZ.w !PX
    LDA #$FFFF
    STA.w !CELL
    RTS

; ============================================================ strings
; [!P] may start with a kingdom code (1-6): the whole string is that name.
resolve:
    LDA [!P]
    AND #$00FF
    BEQ .rts
    CMP #$0007
    BCS .rts
    DEC
    STA.w !T1
    ASL
    ADC.w !T1
    TAX
    LDA.w !KINGDOMS,x
    STA.b !P
    LDA.w !KINGDOMS+1,x
    STA.b !P+1
    LDA #$0040
    STA.w !LIM
.rts
    RTS

; Name A of the table at Y (24-bit pointers) -> !P
name_ptr:
    AND #$00FF
    STA.w !T1
    ASL
    ADC.w !T1
    STY.w !T1
    ADC.w !T1
    TAX
    LDA.w $0000,x
    STA.b !P
    LDA.w $0001,x
    STA.b !P+1
    LDA #$0040
    STA.w !LIM
    RTS

draw:
    JSR resolve
-   LDA [!P]
    AND #$00FF
    BEQ .rts
    JSR put
    INC.b !P
    DEC.w !LIM
    BNE -
.rts
    RTS

; Pixel width of the string -> A
measure:
    JSR resolve
    STZ.w !T2
    LDY #$0000
-   LDA [!P],y
    AND #$00FF
    BEQ +
    TAX
    LDA.w !WIDTHS,x
    AND #$00FF
    CLC
    ADC.w !T2
    STA.w !T2
    INY
    CPY.w !LIM
    BCC -
+   LDA.w !T2
    RTS

; Draw [!P] in the field !DEST, !MAXC cells; A = 0 left, 1 right, 2 centred. Blanks fill the rest.
field:
    PHA
    LDA #$0040
    STA.w !BDEL
    LDA #$0002
    STA.w !STEP
    STZ.w !NC
    JSR break
    PLA
    BEQ .go
    STA.w !S
    LDA.w !MAXC
    ASL #3
    PHA
    JSR measure
    STA.w !T1
    PLA
    SEC
    SBC.w !T1
    BCS +
    LDA #$0000
+   DEC.w !S
    BEQ +
    LSR
+   PHA
    AND #$0007
    STA.w !PX
    PLA
    LSR #3
    BEQ .go
    TAY
-   JSR blank
    DEY
    BNE -
.go
    JSR draw
    JSR break
-   LDA.w !MAXC
    BEQ .rts
    JSR blank
    BRA -
.rts
    RTS

blank:
    PHY
    LDX.w !DEST
    LDA.w !ATTR
    STA.l $7E0000,x
    TXA
    CLC
    ADC.w !BDEL
    TAX
    LDA.w !ATTR
    STA.l $7E0000,x
    INC.w !DEST
    INC.w !DEST
    DEC.w !MAXC
    PLY
    RTS

incsrc "windows.asm"
incsrc "names.asm"
incsrc "story.asm"
assert pc() <= !CODE_END-$100   ; viewer.lua writes there

; ============================================================ hooks
org $818A1D
    JSL boot
org $80840D                    ; copied to WRAM with the main loop
    JSL font_load
org $808199                    ; so is this
    JSL before_handler
org $8081CD
    JSL main_loop
org $8085E1
    JSL nmi
org $808651
    JSL nmi_rows
    NOP
    NOP
org $808B65
    JSL window_list
    RTS

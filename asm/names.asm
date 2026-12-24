; Names drawn outside the windows. Each hook replaces the game's own letter loop; the frame tiles around the names stay the
; game's. A field is given as: type, cells, alignment (0 left, 1 right, 2 centred), colour.

macro setup(table, cells, attribute)
    LDY.w #<cells>
    STY.w !MAXC
    LDY.w #<attribute>
    STY.w !ATTR
    LDY.w #<table>
    JSR name_ptr
endmacro

; Terrain on the battle map's castle panel (M16, A = id)
terrain_panel:
    %enter()
    LDX #$52A4                  ; the whole panel, centred: the game started one cell in
    STX.w !DEST
    %setup(!TERRAIN_PTRS, !W_TERRAIN_PANEL, $2400)
    LDA #$0002
    JSR field
    %ret_m8()

; Unit name in a frame that is as wide as the name: $80:B144 and $81:CFDE (M16, A = id)
unit_panel:
    %enter()
    LDX #$53C8
    BRA +
unit_card:
    %enter()
    LDX #$57C4
+   STX.w !DEST
    PHY                         ; the caller's unit
    %setup(!UNIT_PTRS_SHORT, !W_UNIT_PANEL, $2400)
    JSR measure
    PHA
    LDA #$0000
    JSR field
    PLA
    DEC                         ; without the gap after the last letter: no piece of frame for a cell that holds only that
    AND #$0007
    BNE +
    DEC.w !NC
+   PLY
    %ret_m8()

; Summon list: name, then dots up to the price (M16, A = id, $17 = line). Returns Y = where the dots start.
summon_line:
    %enter()
    LDX $0017
    STX.w !DEST
    LDX $08F0
    LDY.w #!W_SUMMON
    STY.w !MAXC
    STX.w !ATTR
    LDY.w #!UNIT_PTRS_SHORT
    JSR name_ptr
    LDA #$0000
    JSR field
    LDA.w !NC
    ASL
    TAY
    %ret_m8()

; Column of unit names (M16, A = id, $22 = offset in the map at $7E:6662)
unit_column:
    %enter()
    PHA
    LDA $0022
    CLC
    ADC.w #$6672-(!W_UNIT_COLUMN*2) ; grows to the left; asar has no operator precedence
    STA.w !DEST
    PLA
    %setup(!UNIT_PTRS_SHORT, !W_UNIT_COLUMN, $2400)
    LDA #$0000
    JSR field
    %ret_m8()
unit_column_head:               ; the line above the names
    %enter()
    LDA $0022
    CLC
    ADC.w #$6672-(!W_UNIT_COLUMN*2)
    STA.w !DEST
    LDA #$0005
    %setup(!LABEL_PTRS, !W_UNIT_COLUMN, $2400)
    LDA #$0000
    JSR field
    %ret_m8()

; BATTLE TEST: terrain, unit, attack (X = offset in the map at $7E:60B2, A = id, M16)
test_terrain:
    %enter()
    JSR test_at
    %setup(!TERRAIN_PTRS, 12, $2400)
    BRA test_draw
test_unit:
    %enter()
    JSR test_at
    %setup(!UNIT_PTRS_SHORT, 9, $2400)
    BRA test_draw
test_attack:                    ; 12 cells after the unit
    %enter()
    PHA
    TXA
    CLC
    ADC #$0018
    TAX
    PLA
    JSR test_at
    %setup(!ATTACK_PTRS, 10, $2400)
test_draw:
    LDA #$0000
    JSR field
    %ret_m8()
test_at:
    PHA
    TXA
    CLC
    ADC #$60B2
    STA.w !DEST
    PLA
    RTS

; Unit list: name and state ($26 = offset in the map at $7E:5E62, A = id, M16). All 20 rows are drawn at once, more letters
; than there are cells: a text that an earlier row shows is not drawn again, its cells are shown twice. $22 = row,
; $0A57 = unit of each row (0 = none), $0A43 = its place in $0D25.
list_unit:
    %enter()
    PHA
    LDA $0026
    CLC
    ADC #$5E6A                  ; the number before it moved one cell to the left
    STA.w !DEST
    LDY $08F0
    STY.w !ATTR
    LDY.w #!W_LIST_UNIT
    STY.w !MAXC
    PLA
    LDY.w #!UNIT_PTRS_SHORT
    JSR name_ptr
    JSR list_row
-   CPY.w !S
    BCS list_draw
    LDA $0A57,y
    AND #$00FF
    STA.w !T1
    ASL
    ADC.w !T1
    TAX
    LDA.w !UNIT_PTRS_SHORT,x    ; equal names have one address
    CMP.b !P
    BNE +
    LDA.w !UNIT_PTRS_SHORT+1,x
    CMP.b !P+1
    BEQ list_copy
+   INY
    BRA -
list_draw:
    LDA #$0000
    JSR field
    %ret_m8()
list_copy:                      ; row Y, !S - Y rows of $80 up
    TYA
    EOR #$FFFF
    SEC
    ADC.w !S
    XBA
    LSR
    EOR #$FFFF
    SEC
    ADC.w !DEST
    TAX
    LDY.w !DEST
-   LDA.l $7E0000,x
    JSR .word
    LDA.l $7E0040,x
    PHY
    PHA
    TYA
    CLC
    ADC #$0040
    TAY
    PLA
    JSR .word
    PLY
    INX
    INX
    INY
    INY
    DEC.w !MAXC
    BNE -
    %ret_m8()
.word                           ; tile of A in this row's colour -> $7E:Y
    AND #$03FF
    ORA.w !ATTR
    PHX
    TYX
    STA.l $7E0000,x
    PLX
    RTS
list_row:                       ; !S = this row, Y = the first one
    LDA $0022
    AND #$00FF
    STA.w !S
    LDY #$0000
    RTS
list_state:
    %enter()
    PHA
    LDA $0026
    CLC
    ADC.w #$5E8E+!X_LIST_STATE
    STA.w !DEST
    LDY $08F0
    STY.w !ATTR
    LDY.w #!W_LIST_STATE
    STY.w !MAXC
    PLA
    AND #$007F
    STA.w !T2
    LDY.w #!STATUS_PTRS
    JSR name_ptr
    JSR list_row
-   CPY.w !S
    BCC +
    JMP list_draw
+   LDA $0A57,y
    AND #$00FF
    BEQ .next
    LDA $0A43,y
    AND #$00FF
    TAX
    LDA $0E15,x
    AND #$00FF
    CMP #$0080                  ; as at $81:E6AA
    BCC +
    LDA #$0005
+   CMP.w !T2
    BNE .next
    JMP list_copy
.next
    INY
    BRA -

; Battle scene. Who is drawn is set first, where later: $82:EB90 draws the left side, $82:EBC5 the right one.
scene_unit:                     ; M16, A = id
    AND #$00FF
    STA.l $000000+!NAME
    RTL
scene_attack:
    AND #$00FF
    ORA #$0100
    STA.l $000000+!NAME
    RTL
scene_draw:                     ; X = address of the first of 8 cells (M8)
    %enter()
    TXA
    LDY #$0000                  ; alignment
    CPX #$530A                  ; the right side ends where its 8 cells end
    BEQ .right
    CPX #$53D0
    BNE +
.right
    SEC
    SBC.w #!W_SCENE*2-16
    INY
+   STA.w !DEST
    LDA.w #!W_SCENE
    STA.w !MAXC
    LDA #$2400
    STA.w !ATTR
    LDA.w !NAME                 ; the slot of this field: type * $20 + side * $40
    AND #$0100
    LSR #3
    CPY #$0000
    BEQ +
    ORA #$0040
+   TAX
    PHX
    LDA.l !SCENE,x
    CMP.w !NAME
    BNE .new
    JSR scene_kept
    BCS .new
    PLX
    JSR scene_again
    %ret_m8()
.new
    LDA.w !DEST
    PHA
    PHY
    LDY.w #!UNIT_PTRS_SHORT
    LDA.w !NAME
    BIT #$0100
    BEQ +
    LDY.w #!ATTACK_PTRS
+   JSR name_ptr
    PLA
    JSR field
    PLY                         ; keep the words
    PLX
    LDA.w !NAME
    STA.l !SCENE,x
    LDA.w #!W_SCENE
    STA.w !T1
-   PHX
    TYX
    LDA.l $7E0000,x
    PLX
    STA.l !SCENE+2,x
    INX
    INX
    INY
    INY
    DEC.w !T1
    BNE -
    %ret_m8()

; The game draws the names again at every step of the bars, and builds the palette in the same frame: letters take too long
; for that. A name that is still in its cells is only shown again.
; Carry clear = every cell of slot X still belongs to its place in the field at !DEST.
scene_kept:
    PHY
    LDY.w #!W_SCENE
    LDA.w !DEST
    STA.w !T1
.cell
    LDA.l !SCENE+2,x
    AND #$03FF
    BEQ .next
    PHX
    PHA
    AND #$000F
    ASL
    STA.w !T2
    PLA
    AND #$03E0
    ORA.w !T2
    TAX                         ; tile -> cell * 2
    LDA.l !OWNER,x
    PLX
    CMP.w !T1
    BNE .lost
.next
    INX
    INX
    INC.w !T1
    INC.w !T1
    DEY
    BNE .cell
    PLY
    CLC
    RTS
.lost
    PLY
    SEC
    RTS

scene_again:
    LDA #$0040
    STA.w !BDEL
-   LDA.l !SCENE+2,x
    PHX
    BIT #$03FF
    BNE +
    JSR blank
    BRA ++
+   JSR word
    INC.w !DEST
    INC.w !DEST
    DEC.w !MAXC
++  PLX
    INX
    INX
    LDA.w !MAXC
    BNE -
    RTS

; Stats screen (X = address, M8, A = id)
stats_move:
    %enter()
    LDA $000E
    STX.w !DEST
    %setup(!MOVE_TYPE_PTRS, !W_STATS, $2400)
    BRA stats_draw
stats_attack:
    %enter()
    STX.w !DEST
    %setup(!ATTACK_PTRS, !W_STATS, $2400)
    BRA stats_draw
stats_skill:                    ; M16, A = id
    %enter()
    LDX #$6984
    STX.w !DEST
    %setup(!SKILL_PTRS, !W_STATS_SKILL, $2400)
    LDA #$0000
    JSR field
    LDA #$697A                  ; the word before it, at the left of the colon
    STA.w !DEST
    LDA #$0004
    %setup(!LABEL_PTRS, 4, $2400)
stats_draw:
    LDA #$0000
    JSR field
    %ret_m8()

; Stats screen, the unit's name in the story letters (X = address, M8, A = id). The upper part of this screen reads its tiles
; from VRAM $3000, not from the menu font: the letters are drawn in pool cells and copied there, to tiles 01-12 and 21-32
; (tile 0 fills the empty cells).
; Drawn only while the screen loads (its one caller, $81:D809, runs in forced blank), so the VRAM is open.
stats_name:
    %enter()
    STX.w !DEST
    PHX
    %setup(!UNIT_PTRS_SHORT, !W_STATS_NAME, $0000)
    LDA #$0040
    STA.w !BDEL
    LDA #$0002
    STA.w !STEP
    STZ.w !NC
    JSR break
    LDA #$0002                  ; the cursor's tip reaches into the first cell
    STA.w !PX
-   LDA [!P]
    AND #$00FF
    BEQ +
    ORA #$0100                 ; the story font and its widths follow those of the menu font
    JSR put_code
    INC.b !P
    BRA -
+   JSR break
    PLX
    LDA #$0080
    STA $2115                   ; and $2116, set below
    LDY #$0000
.cell
    CPY.w !NC
    BCS .done
    PHX
    LDA.l $7E0000,x             ; the pool cell, then the tile that takes its place
    AND #$03FF
    ASL #4
    PHA
    TYA
    CLC
    ADC #$2001
    STA.l $7E0000,x
    ADC #$0020
    STA.l $7E0040,x
    TYA
    ASL #3
    ADC #$3008
    STA $2116
    PLX
    JSR .tile
    TYA
    ASL #3
    ADC #$3108
    STA $2116
    TXA
    CLC
    ADC #$00F0
    TAX
    JSR .tile
    PLX
    INX
    INX
    INY
    BRA .cell
.done
    %ret_m8()
.tile                           ; 8 rows of the shadow from X on, in colour 1
    LDA #$0008
    STA.w !T1
-   LDA.l !SHADOW,x
    AND #$00FF
    STA $2118
    INX
    INX
    DEC.w !T1
    BNE -
    RTS

; The player's name and the sides' names (WRAM or a kingdom code)
best_name:                      ; [$17], X = offset in the map at $7E:4E62 (M8)
    %enter()
    TXA
    CLC
    ADC #$4E62
    STA.w !DEST
    LDA $0017
    STA.b !P
    LDA $0018
    STA.b !P+1
    LDA #$2400
    LDX.w #!W_BEST
    LDY #$0000
    JMP side
map_name:                       ; $0ACB on the army screen
    %enter()
    LDA #$57B0
    STA.w !DEST
    LDA #$0ACB
    JSR ram_ptr
    LDA #$2000
    LDX.w #!W_ARMY
    LDY #$0000
    JMP side
result_name:                    ; [$14], X = offset in the map at $7E:6662, $20 = side * 2 (M16)
    %enter()
    TXA
    CLC
    ADC #$6662
    LDY $0020
    BEQ +
    SEC
    SBC.w #!W_RESULT*2-16
    LDY #$0001
+   STA.w !DEST
    LDA $0014
    JSR ram_ptr
    LDA #$2400
    LDX.w #!W_RESULT
    JMP side
info_name:                      ; ($14), X = offset in the map at $7E:6662 (M8)
    %enter()
    TXA
    CLC
    ADC #$6662
    STA.w !DEST
    LDA $0014
    JSR ram_ptr
    LDA #$2400
    LDX.w #!W_INFO
    LDY #$0000
    BRA side
units_name:                     ; ($14) over the unit list (M8)
    %enter()
    LDA #$5EF6
    STA.w !DEST
    LDA $0014
    JSR ram_ptr
    LDA #$2400
    LDX.w #!W_UNITS_SIDE
    LDY #$0000
    BRA side
slot_name:                      ; [$14], a name in the save; $22 = offset of the slot in the map at $7E:576A (M16)
    %enter()
    LDA $0022
    CLC
    ADC #$576A
    STA.w !DEST
    LDA $0014
    STA.b !P
    LDA $0015
    STA.b !P+1
    LDA #$2400
    LDX.w #!W_SLOT_NAME
    LDY #$0000
side:
    STA.w !ATTR
    STX.w !MAXC
    LDA #$0008
    STA.w !LIM
    TYA
    JSR field
    %ret_m8()

; Name entry: one letter per cell over the six dashes ($7E:5E62 + $01DA), then the prompt
entry_name:                     ; M8
    %enter()
    STZ.w !RING                 ; always the same cells: those from 60 on are the buttons' tiles on this screen
    LDA #$2400
    STA.w !ATTR
    LDA #$0040
    STA.w !BDEL
    LDA #$0002
    STA.w !STEP
    LDA #$0006
    STA.w !MAXC
    LDA #$603C
    STA.w !DEST
    LDY #$0000
-   LDA $0ACB,y
    AND #$00FF
    BEQ +
    CMP #$0007                  ; the default name is a kingdom code
    BCC +
    PHY
    PHA
    JSR break
    PLA
    JSR put
    PLY
    INY
    CPY #$0006
    BCC -
+   LDA #!PROMPT_AT
    STA.w !DEST
    LDA #$0003
    %setup(!LABEL_PTRS, !W_PROMPT, $0000)
    LDA #$0002
    JSR field
    %ret_m8()

; Labels that were ready-made tilemap words
label_best_days:
    %enter()
    LDX #$4F76
    STX.w !DEST
    LDA #$0000
    BRA label_draw
label_journey:
    %enter()
    LDX #$5466
    STX.w !DEST
    LDA #$0001
    BRA label_draw
label_the_end:
    %enter()
    LDX #$0020                  ; this screen loads the font without a transfer record: font_load never saw it, and the cells
    STX.w !BASE                 ; and covered rows (!COVER, !PEND_N) of the screens before would leave none for its only text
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
    LDX #$6436
    STX.w !DEST
    LDA #$0002
label_draw:
    %setup(!LABEL_PTRS, !W_LABEL, $2400)
    LDA #$0000
    JSR field
    %ret_m8()

; Save slot, right side (M8): "Day 12" of a battle in progress, its digits at $08DB (units first), or "Cleared"
slot_day:
    %enter()
    JSR slot_at
    LDA #$0006
    %setup(!LABEL_PTRS, !W_SLOT_DAY, $2400)
    LDA #$0040
    STA.w !BDEL
    LDA #$0002
    STA.w !STEP
    JSR break
    JSR draw
    STZ.w !S                    ; not 0 = a digit is drawn, zeros count from here
    LDX #$0002
-   LDA $08DB,x
    AND #$000F
    BNE +
    CPX #$0000
    BEQ +
    LDY.w !S
    BEQ .skip
+   INC.w !S
    ORA #$0060
    PHX
    JSR put
    PLX
.skip
    DEX
    BPL -
    LDA #$0000                  ; !P is at the end of its string: only blanks
    JSR field
    %ret_m8()
slot_cleared:
    %enter()
    JSR slot_at
    LDA #$0007
    %setup(!LABEL_PTRS, !W_SLOT_DAY, $2400)
    LDA #$0000
    JSR field
    %ret_m8()
slot_at:
    LDA $0022
    CLC
    ADC #$5892
    STA.w !DEST
    RTS

; ============================================================ hooks
; asar takes the number in `BRA $B156` as the distance itself: branches into the game's code need a label.
at_80B156 = $80B156
at_80B195 = $80B195
at_80B1B7 = $80B1B7
at_81BA7E = $81BA7E
at_81BA9F = $81BA9F
at_81BABD = $81BABD
at_81CFEE = $81CFEE
at_81D02F = $81D02F
at_81D051 = $81D051
at_81DA3A = $81DA3A

pushpc
org $80AD99
    JSL terrain_panel
    JMP $ADCA

org $80B145                     ; A = id, M16
    JSL unit_panel
    BRA at_80B156
org $80B172                     ; one piece of frame per cell of the name
    LDA.w !NC
    BEQ at_80B1B7
    DEC.w !NC
    BRA at_80B195
org $80B1B2
    CPX.w #!W_UNIT_PANEL*2
org $80B1DD                     ; clears what a wider name left
    CPX.w #!W_UNIT_PANEL*2+2
org $80AFAB                     ; clears the frame and both of its sides when the cursor leaves the unit
    CPX.w #!W_UNIT_PANEL*2+4

org $81CFE0
    JSL unit_card
    BRA at_81CFEE
org $81D00C
    LDA.w !NC
    BEQ at_81D051
    DEC.w !NC
    BRA at_81D02F
org $81CFD3
    CPX.w #!W_UNIT_PANEL*2+4
org $81D04C
    CPX.w #!W_UNIT_PANEL*2
org $81D077
    CPX.w #!W_UNIT_PANEL*2+2

org $80DE41
    JSL summon_line
    JMP $DE71

org $80EC56
    JSL unit_column
    JMP $EC6A
org $80EC76                     ; its bytes at $80:ECBE stand between code
    JSL unit_column_head
    JMP $EC83

org $81BA46
    JSL test_terrain
    BRA at_81BA7E
org $81BA8D
    PHX
    JSL test_unit
    PLX
    SEP #$20
    BRA at_81BA9F
org $81BAA4                     ; no second weapon: attack 0, a blank
    REP #$20
    LDA #$0000
    BRA at_81BABD
org $81BABD
    PLX
    JSL test_attack
    SEP #$20
    RTS

org $81E52A                     ; unit list: "10." one cell to the left
    STA.l $7E5E64,x
org $81E532
    STA.l $7E5EA4,x
org $81E545
    STA.l $7E5E66,x
org $81E54D
    STA.l $7E5EA6,x
org $81E557
    STA.l $7E5EA8,x
org $81E56E
    JSL list_unit
    SEP #$20
    JMP $E5AE
org $81E6B0
    JSL list_state
    SEP #$20
    JMP $E6F1

org $82ED36
    JSL scene_unit
    SEP #$20
    RTS
org $82ED7A
    JSL scene_attack
    SEP #$20
    RTS
org $82ED45
    JSL scene_draw
    RTS
org $82EBAC                     ; the hearts moved by HEARTS (tools/engine.py) also fill there; Y = a number in their place
    LDX #$4EFA
org $82EBCC
    JSR $ED45
    LDX #$4F02
    LDY #$4F04
    JSR $EBEC
    NOP
org $82ECFB                     ; aligned the right side by counting blanks: scene_draw does it
    RTS
org $82FD6C
    JSL scene_unit
    SEP #$20
    JMP $FD7A

org $81D9F1                     ; A = unit
    JSL stats_name
    BRA at_81DA3A
org $81DA50
    JSL stats_move
    RTS
org $81DA5F
    JSL stats_attack
    RTS
org $81D979
    JSL stats_skill
    SEP #$20
    JMP $D993

org $81EE67
    JSL best_name
    JMP $EE98
org $81CE12
    JSL map_name
    JMP $CE48
org $81C5E5
    JSL result_name
    JMP $C625
org $81F51F
    PLY
    LDX $F5CC,y
    PHY
    JSL info_name
    JMP $F57A
org $81E4BA
    JSL units_name
    JMP $E4EA
org $81A429                     ; save slots (M16)
    JSL slot_name
    JMP $A459
org $81A532
    JSL slot_day
    SEC
    RTS
org $81A581
    JSL slot_cleared
    SEC
    RTS
org $81AA55
    JSL entry_name
    REP #$20
    JMP $AA89
; The letter grid of gfx.py (name_entry): its tiles, 7 rows instead of 9
org $81AA10
    LDA #$0BFF                  ; M16
org $81AA30
    dw $F400, $F400
org $81AC0F
    db $C9, $07                 ; CMP #7, M8
org $81AC67                     ; button FD, katakana: start over, then send the name and beep as for a letter
    JSR $AA34
    JMP $ABBB
org $81AD40
    db $C9, $20                 ; a name of spaces is no name
org $81EF39
    JSL label_best_days
    JMP $EF4F
org $81EDCE
    JSL label_journey
    LDX #$0612                  ; where the loop ended: the number follows
    JMP $EDE6
org $82D6C8
    JSL label_the_end
    LDX #$05E2
    JMP $D6E0
pullpc

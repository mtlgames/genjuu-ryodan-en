; Windows, descriptions and tutorial: a rewrite of $85:C1xx-$85:C5xx for proportional text.
; Same control codes, one new: F3 nn = go to cell nn of the line. F2 and F4 (kanji) are gone.
; Game variables kept: $17 line address, $08EC row length, $08F2 offset in the line, $08F4 step, $08F0 colour.

; A = window id (M8)
window:
    %enter()
    AND #$00FF
    PHA
    ASL
    STA.w !T1
    ASL
    ADC.w !T1
    TAX
    LDA.l $85C5F3,x
    STA $0017
    LDA.l $85C5F5,x
    AND #$00FF
    STA $08F4
    LDA.l $85C5F6,x
    AND #$00FF
    STA $08EC
    PLA
    LDY.w #!WINDOW_PTRS
text:                           ; A = id, Y = table; $17, $08F4 and $08EC are set
    JSR name_ptr
    JSR begin
-   JSR step
    BCC -
    JSR flush
    %ret_m8()

; Texts of the stats screen: one line every $80 bytes, 3 cells further left than the Japanese
unit_text:                      ; unit $0930
    %enter()
    LDA #$6A2A
    JSR bare
    LDA $0930
    LDY.w #!UNIT_PTRS
    BRA text
move_text:                      ; movement type $0E
    %enter()
    LDA #$6A6A
    JSR bare
    LDA $000E
    LDY.w #!MOVE_PTRS
    BRA text
effect_text:                    ; attack $095D
    %enter()
    LDA #$6A6A
    JSR bare
    LDX $095D
    LDA.l $8482EA,x
    LDY.w #!EFFECT_PTRS
    BRA text

bare:
    STA $0017
    LDA #$0002
    STA $08F4
    LDA #$0040
    STA $08EC
    RTS

begin:
    LDA #$0400
    JSR attribute
    STZ $08F2
    STZ $08EE                   ; and $08EF
newline:                        ; pen to the start of the line at $17
    STZ $08F2
    JSR break
sync:                           ; field variables from the game's
    LDA $08EC
    STA.w !BDEL
    LDA $08F4
    STA.w !STEP
    LDA $0017
    CLC
    ADC $08F2
    STA.w !DEST
    JSR inner
    STA.w !T1                   ; cells of the line
    LDA $08F2
    LSR
    LDX $08F4
    CPX #$0004
    BNE +
    LSR
+   STA.w !T2
    LDA.w !T1
    SEC
    SBC.w !T2
    BCS +
    LDA #$0000
+   STA.w !MAXC
    RTS

; Cells from the start of the line to the frame's right side; 24 where the text stands free
inner:
    LDA $08F4
    CMP #$0004
    BNE +
    LDA $0017                   ; the text entries start at $7E:2F12
    SEC
    SBC #$2F12
-   SEC
    SBC $08EC
    BCS -                       ; now start column * 4 - row length
    EOR #$FFFF
    INC
    LSR
    LSR
    DEC
    RTS
+   LDA #$0018
    RTS

; One character or control code. Carry set at the end of the text.
step:
    LDA [!P]
    AND #$00FF
    BNE +
    SEC
    RTS
+   INC.b !P
    CMP #$00F0
    BCS .control
    JSR put
.moved
    LDA.w !DEST
    SEC
    SBC $0017
    STA $08F2
    CLC
    RTS
.control
    SBC #$00F0
    ASL
    TAX
    JSR (.codes,x)
    BRA .moved
.codes
    dw c_high,c_page,c_none,c_goto,c_none,c_string,c_name,c_choice
    dw c_normal,c_usable,c_number,c_glyph,c_padded,c_name,c_centre,c_line

c_none:
    RTS

arg:                            ; next byte of the text
    LDA [!P]
    AND #$00FF
    INC.b !P
    RTS

pointer:                        ; next word of the text
    LDA [!P]
    INC.b !P
    INC.b !P
    RTS

c_high:
    LDA #$0800
    BRA colour
c_normal:
    LDA #$0400
; A cell has one colour, so the new one starts in a new cell: a space that follows is as wide as what is left of it.
colour:
    JSR attribute
    LDA.w !PX
    BEQ +
    LDA #$0008
    SEC
    SBC.w !PX
+   STA.w !T1
    JSR break
    LDA [!P]
    AND #$00FF
    CMP #$0020
    BNE .rts
    INC.b !P
    LDA.w !WIDTHS+$20
    AND #$00FF
    SEC
    SBC.w !T1
    BCC .rts
    STA.w !PX
.rts
    RTS

attribute:
    STA $08F0
    ORA #$2000
    STA.w !ATTR
    RTS

c_usable:
    LDA $08EF
    AND #$00FF
    TAX
    SEP #$20
    INC $08EF
    REP #$20
    LDA $0950,x
    AND #$00FF
    BEQ c_normal
    LDA #$0000
    BRA colour

c_page:
    SEP #$20
    LDA #$03
    STA $08EB
    REP #$20
    JMP break

c_goto:
    JSR arg
    LDX $08F4
    CPX #$0004
    BNE +
    ASL
+   ASL
    STA $08F2
    JSR sync
    JMP break

c_choice:
    LDA $0017
    CLC
    ADC $08EC
    STA $0017
    ADC $08EC
    STA $001A
    JMP newline

c_line:
    LDA $08EC
    ASL
    CLC
    ADC $0017
    STA $0017
    CLC
    ADC $08EC
    STA $001A
    LDA $004A                   ; the tutorial scrolls after four lines
    AND #$00FF
    BEQ +
    LDA $0043
    CMP $08F6
    BNE +
    SEP #$20
    INC $08EE
    LDA $08EE
    CMP #$04
    REP #$20
    BCC +
    SEP #$20
    LDA #$04
    STA $08EB
    REP #$20
+   JMP newline

c_string:                       ; 8 letters at most, from WRAM
    JSR pointer
    PEI (!P)
    PEI (!P+1)
    JSR ram_ptr
    BRA insert

c_name:                         ; type, address of the id
    JSR arg
    ASL
    STA.w !S
    JSR pointer
    TAX
    LDA $0000,x
    PEI (!P)
    PEI (!P+1)
    LDX.w !S
    LDY.w !NAME_TABLES,x
    JSR name_ptr
insert:                         ; draw !P, then take the text pointer back from the stack
    JSR draw
    PLA
    STA.b !P+1
    PLA
    STA.b !P
    RTS

c_centre:
    JSR pointer
    PEI (!P)
    PEI (!P+1)
    JSR ram_ptr
    JSR measure
    STA.w !T1
    JSR inner
    ASL #3
    SEC
    SBC.w !T1
    BCS +
    LDA #$0000
+   LSR
    PHA
    AND #$0007
    STA.w !PX
    PLA
    LSR #3
    PHA
    LDX $08F4
    CPX #$0004
    BNE +
    ASL
+   ASL
    CLC
    ADC.w !DEST
    STA.w !DEST
    LDA.w !MAXC
    SEC
    SBC $01,s
    STA.w !MAXC
    PLA
    JMP insert

ram_ptr:                        ; !P = WRAM address A, 8 letters
    PHA
    LDA #$7E7E
    STA.b !P+1
    PLA
    STA.b !P
    LDA #$0008
    STA.w !LIM
    RTS

c_glyph:
    JSR pointer
    TAX
    LDA $0000,x
    JMP put

; FA digits ptr: squeezed. FC digits ptr: padded with blanks, bit 7 squeezes. Digits - 1 is what the text holds.
c_number:
    JSR arg
    ORA #$0080
    BRA number
c_padded:
    JSR arg
number:
    PHA
    JSR pointer
    TAX
    LDA $0000,x
    AND #$00FF
    STA $000A
    PHD
    LDA #$0000
    TCD
    SEP #$20
    JSR $1D52                   ; digits to $08DB
    REP #$30
    PLD
    LDA $01,s
    AND #$007F
    TAX
.lead
    CPX #$0000
    BEQ .digits
    LDA $08DB,x
    AND #$00FF
    BNE .digits
    LDA $01,s
    AND #$0080
    BNE +
    PHX
    LDA #$006B                  ; blank as wide as a digit
    JSR put
    PLX
+   DEX
    BRA .lead
.digits
    PHX
    LDA $08DB,x
    AND #$00FF
    ORA #$0060
    JSR put
    PLX
    DEX
    BPL .digits
    PLA
    RTS

; --- tutorial: one letter per frame, the rest of the state stays in the game's variables ---
tutorial_begin:                 ; $4A = text + $80 (M16 in the game's code)
    %enter()
    LDA $004A
    AND #$003F
    LDY.w #!TUTORIAL_PTRS
    JSR name_ptr
    LDA.b !P
    STA $007D
    LDA.b !P+1
    STA $007E
    LDA #$251C
    STA $0017
    CLC
    ADC #$0040
    STA $001A
    LDA #$0002
    STA $08F4
    LDA #$0040
    STA $08EC
    JSR begin
    %ret_m8()

tutorial_step:                  ; carry set at the end
    %enter()
    LDA $007D
    STA.b !P
    LDA $007E
    STA.b !P+1
    LDA $08F2
    BNE +
    LDA.w !PX                   ; the game moved the line itself
    BNE +
    JSR break
+   JSR sync
    LDA $08F0
    JSR attribute
    JSR step
    PHP
    LDA.b !P
    STA $007D
    LDA.b !P+1
    STA $007E
    SEP #$20
    LDA #$12                    ; show the letter
    PHD
    PEA $0000
    PLD
    JSR $1E39
    PLD
    REP #$30
    PLP
    BCS +
    %ret_m8()
+   %leave()
    SEC
    RTL

tutorial_scrolled:              ; M8: blank the line that left, the last rows of its letters stand in the box
    LDA #$01
    STA $08EB                   ; displaced
    PHP
    REP #$30
    LDA $0017
    SEC
    SBC #$0200
    TAX
    LDY #$0040
    LDA #$0000
-   STA.l $7E0000,x
    INX
    INX
    DEY
    BNE -
    PLP
    RTL

; ============================================================ hooks
pushpc
org $85C228
    JSL tutorial_scrolled
    NOP
org $85C289
    JML window
org $85C22E
    JML move_text
org $85C23F
    JML effect_text
org $85C266
    JML unit_text
org $85C0C2
    JSL tutorial_begin
    JMP $C0F6                   ; past the pointer, line and colour set-up
org $85C17A
    JSL tutorial_step
    BCS +
    RTS
+   INC $08EB
    RTS
pullpc

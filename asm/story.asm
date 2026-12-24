; Story text (scenario, openings, ending, map and music names): one line at a time into the tile buffer at $7E:B000.
; $7E:2510 holds the letters of the line, 00 at its end; $08F2 is not used any more.

!LINE = $7E2510
!TILEBUF = $7EB000

macro text_start(table)         ; !P is not kept between frames: the pointer goes back to $7D
    %enter()
    LDY.w #<table>
    JSR name_ptr
    LDA.b !P
    STA $007D
    LDA.b !P+1
    STA $007E
    %ret_m8()
endmacro

scenario_start:                 ; A = $08EA (M8): bit 7 = scenario of a map, else chapter opening
    PHA
    AND #$80
    BNE +
    PLA
    %text_start(!OPENING_PTRS)
+   PLA
    AND #$7F
    %text_start(!SCENARIO_PTRS)
map_start:
    %text_start(!MAP_PTRS)
music_start:
    %text_start(!MUSIC_PTRS)
ending_start:
    %text_start(!ENDING_PTRS)

; Read a line. Carry set at the end of the text, clear at a line break. M8 for the game, 16-bit here.
story_read:
    %enter()
    LDA $007D
    STA.b !P
    LDA $007E
    STA.b !P+1
    LDX #$0000
.next
    LDA [!P]
    INC.b !P
    AND #$00FF
    BEQ .end
    CMP #$00FF
    BEQ .line
    CMP #$00FE
    BEQ .days
    CMP #$00FB
    BEQ .player
    JSR .store
    BRA .next
.store
    SEP #$20
    STA.l !LINE,x
    REP #$20
    INX
    RTS
.player
    LDA.b !P
    PHA
    LDA.b !P+1
    PHA
    LDA #$0ACB
    PHX
    JSR ram_ptr
    JSR resolve
    PLX
-   LDA [!P]
    AND #$00FF
    BEQ +
    JSR .store
    INC.b !P
    DEC.w !LIM
    BNE -
+   PLA
    STA.b !P+1
    PLA
    STA.b !P
    BRA .next
.days
    PHX
    LDA $0A87
    STA $000A
    PHD
    LDA #$0000
    TCD
    SEP #$20
    JSR $1D52
    REP #$30
    PLD
    PLX
    LDY #$0004
-   LDA $08DB,y                 ; skip leading zeros
    AND #$00FF
    BNE +
    DEY
    BNE -
+
-   LDA $08DB,y
    AND #$00FF
    ORA #$0060
    JSR .store
    DEY
    BPL -
    JMP .next
.end
.line
    LDA #$0000
    JSR .store
    LDA.b !P
    STA $007D
    LDA.b !P+1
    STA $007E
    DEC.b !P                    ; which of the two was it?
    LDA [!P]
    AND #$00FF
    BEQ .last
    %leave()
    CLC
    RTL
.last
    %leave()
    SEC
    RTL

; Draw the line centred, rows of 32 tiles, lower halves $200 further on.
story_centre:
    %enter()
    JSR story_width
    LDA #$0100
    SEC
    SBC.w !T2
    BCS +
    LDA #$0000
+   LSR
    LDY #$0200
    BRA story_draw
; Draw it from the left, rows of 16 tiles, lower halves $100 further on.
story_left:
    %enter()
    LDA #$0000
    LDY #$0100
story_draw:
    STA.w !PX                   ; pixel in the line
    STY.w !BDEL
    LDX #$05FE
    LDA #$0000
-   STA.l !TILEBUF,x
    DEX
    DEX
    BPL -
    LDX #$0000
.letter
    LDA.l !LINE,x
    AND #$00FF
    BEQ .done
    PHX
    JSR story_put
    PLX
    INX
    CPX #$0050
    BCC .letter
.done
    SEP #$20
    STZ $0020
    %ret_m8()

story_width:                    ; -> !T2
    STZ.w !T2
    LDX #$0000
-   LDA.l !LINE,x
    AND #$00FF
    BEQ +
    TAY
    LDA.w !STORY_WIDTHS,y
    AND #$00FF
    CLC
    ADC.w !T2
    STA.w !T2
    INX
    CPX #$0050
    BCC -
+   RTS

; One letter, 16 rows of one byte
story_put:
    STA.w !CODE
    TAX
    LDA.w !PX
    CMP #$00F8
    BCC +
    RTS
+   LSR #3
    JSR .tile
    STA.w !CELL
    LDA.w !PX
    LSR #3
    INC
    JSR .tile
    STA.w !OWN                  ; the tile to its right
    LDA.w !PX
    AND #$0007
    STA.w !GW
    LDA.w !STORY_WIDTHS,x
    AND #$00FF
    CLC
    ADC.w !PX
    STA.w !PX
    LDA.w !CODE
    ASL #4
    TAY
    LDA #$0010
    STA.w !S
.row
    LDA.w !STORY_FONT-1,y
    AND #$FF00
    BEQ .blank
    LDX.w !GW
    BEQ +
-   LSR
    DEX
    BNE -
+   PHA                         ; colour 1: the lower plane only
    XBA
    AND #$00FF
    LDX.w !CELL
    ORA.l !TILEBUF,x
    STA.l !TILEBUF,x
    PLA
    AND #$00FF
    BEQ .blank
    LDX.w !OWN
    ORA.l !TILEBUF,x
    STA.l !TILEBUF,x
.blank
    INY
    INC.w !CELL
    INC.w !CELL
    INC.w !OWN
    INC.w !OWN
    DEC.w !S
    BEQ .rts
    LDA.w !S
    CMP #$0008
    BNE .row
    LDA.w !CELL
    CLC
    ADC.w !BDEL
    SBC #$000F
    STA.w !CELL
    LDA.w !OWN
    CLC
    ADC.w !BDEL
    SBC #$000F
    STA.w !OWN
    BRA .row
.rts
    RTS
.tile                           ; column A -> offset of its upper tile
    PHA
    ASL #4
    LDY.w !BDEL
    CPY #$0100
    BNE +
    CMP #$0100                  ; 16 tiles a row: the next 16 stand behind the lower halves
    BCC +
    ADC #$00FF
+   STA.w !T1
    PLA
    LDA.w !T1
    RTS

; ============================================================ hooks
at_82C8AE = $82C8AE
at_82CA6E = $82CA6E
at_82CDD9 = $82CDD9

pushpc
org $829DEF
    LDA $08EA
    JSL scenario_start
    JMP $9E1C
org $82C896
    LDA $0ADD
    JSL map_start
    BRA at_82C8AE
org $82CA56
    LDA $08E5
    JSL music_start
    BRA at_82CA6E
org $82CDCB
    LDA #$00
    JSL ending_start
    BRA at_82CDD9
org $829E67
    JSL story_read
    RTS
org $829F96
    JSL story_left
    RTS
org $829FD4
    JSL story_centre
    RTS
pullpc

; El Cid. Work in the lower border after the last picture scanline.
; Only $be80..$beff is used by the script. See luces.py for the layout.
.macpack longbranch
.export _initLights, _animate

XLO   = $be80
XHI   = $be88
YBASE = $be90
INK   = $be98
PHASE = $bea0
PATH  = $bea8
SHAPE = $beb0

.bss
clock: .res 1
show:  .res 1
high:  .res 1
xpos:  .res 1
ypos:  .res 1
t:     .res 1
frame: .res 1

.rodata
mask:    .byte 1,2,4,8,16,32,64,128
swell:   .byte 2,1,0,0,1,2,3,3
flicker: .byte 0,1,2,1,3,0,2,3,2,1,0,3,1,3,1,2

.code
_initLights:
    lda #0
    sta $d017
    sta $d01b
    sta $d01c
    sta $d01d
    ldx #0
:   sta $c400,x
    sta $c500,x
    inx
    bne :-
    ldy #9
    ldx #27
:   .repeat 8,i
    lda SHAPE+10*i,y
    sta $c400+64*i,x
    .endrepeat
    dex
    dex
    dex
    dey
    bpl :-
    lda #0
    ; Paint the first frame before returning to the text engine.

_animate:
    sta clock
    lda #0
    sta show
    sta high
    ldx #7
actor:
    lda PATH,x
    beq next
    lda XLO,x
    sta xpos
    lda YBASE,x
    sta ypos
    lda XHI,x
    beq :+
    jsr set_high
:   lda PHASE,x
    clc
    adc clock
    sta t
    lsr
    lsr
    and #3
    sta frame
    lda PATH,x
    cmp #1
    beq glint
    cmp #2
    beq bird
    cmp #3
    beq fire
    cmp #4
    beq ripple
    cmp #5
    jeq mote
    cmp #6
    jeq rain
    cmp #7
    jeq fall
    cmp #8
    jeq ember
    ; Short flight between the orange trees.
    lda t
    cmp #100
    bcc flight
next:
    dex
    bmi :+
    jmp actor
:   lda high
    sta $d010
    lda show
    sta $d015
    rts
glint:
    lda t
    and #127
    cmp #16
    bcs next
    jmp draw
bird:
    lda t
    cmp #112
    bcs next
flight:
    lsr
    jsr shift
    lda t
    lsr
    lsr
    lsr
    and #7
    tay
    lda swell,y
    jmp sink
fire:
    lda t
    lsr
    lsr
    and #15
    tay
    lda flicker,y
    sta frame
    jmp draw
ripple:
    lda t
    and #63
    cmp #32
    bcs next
    lsr
    lsr
    jsr shift
    lda t
    lsr
    lsr
    lsr
    and #3
    sta frame
    jmp draw
mote:
    lda t
    and #63
    lsr
    lsr
    jsr shift
    jmp rise
rain:
    lda t
    and #63
    lsr
    sta t
    lda xpos
    sec
    sbc t
    sta xpos
    bcs :+
    lda mask,x
    eor high
    sta high
:   lda t
    asl
    bcc sink
fall:
    lda t
    and #15
    bpl sink
ember:
    lda t
    and #63
    cmp #40
    bcc rise
    jmp next
rise:
    lda t
    and #63
    lsr
    lsr
    eor #$ff
    sec
    bcs move
sink:
    clc
move:
    adc ypos
    sta ypos
draw:
    lda mask,x
    ora show
    sta show
    lda INK,x
    sta $d027,x          ; VIC ignores high nibble
    and #16
    lsr
    lsr
    ora frame
    ora #16
    sta $c3f8,x
    txa
    asl
    tay
    lda xpos
    sta $d000,y
    lda ypos
    sta $d001,y
    jmp next

shift:
    clc
    adc xpos
    sta xpos
    bcc :+
set_high:
    lda mask,x
    ora high
    sta high
:   rts

.export _present, _stamp, _video, _is_pal, _erase
.import _mark, _hue, _pixels
.importzp ptr1, ptr2

; VIC view: bank 3, colour matrix $c000, hires bitmap $e000.
; The CPU never reads the ROM-covered display RAM. Both CPUs write through it.
.code
_video:
.ifdef __C128__
    ; Tell the 40-column editor to leave the VIC-IIe registers alone.
    lda #$ff
    sta $d8
.endif
    lda $dd00
    and #$fc
    sta $dd00
    lda #$08
    sta $d018
    sta $d016
    lda #$3b
    sta $d011
    lda #0
    sta $d015
    sta $d020
    sta $d021
    rts

; Standard NTSC finishes line 262, PAL continues past line 280.
_is_pal:
    bit $d011
    bmi _is_pal
:   bit $d011
    bpl :-
:   lda $d012
    cmp #24
    bcs @pal
    bit $d011
    bmi :-
    lda #0
    rts
@pal:
    lda #1
    rts

; Clear only the picture, never touch $ff00 (128 MMU).
_erase:
    lda #0
    ldx #0
:   sta $c000,x
    sta $c100,x
    sta $c200,x
    sta $c300,x
    inx
    bne :-
    rts

_present:
    jsr _video
    ; Shutter the old picture first. Avoid new linework flashing through
    ; the previous scene's colours. Leave the text pane intact.
    ldx #127
    lda #0
:   .repeat 5,n
    sta $c000+128*n,x
    .endrepeat
    dex
    bpl :-
    ; Unveil each row after both planes are in place.
    .repeat 16,row
    ldx #0
:   lda $a800+320*row,x
    sta $e000+320*row,x
    inx
    bne :-
    ldx #63
:   lda $a900+320*row,x
    sta $e100+320*row,x
    dex
    bpl :-
    ldx #39
:   lda $bc00+40*row,x
    sta $c000+40*row,x
    dex
    bpl :-
    .endrepeat
    jmp _initLights
.import _initLights

; Column 32 of the last row starts at $ff00. On the 128 this is the
; MMU window followed by RAM IRQ stubs used even during disk operations.
; Hide all eight cells with black on black. Never write the underlying data.
_stamp:
    ldy #0
    lda _mark
    sta ptr1
    lda _mark+1
    ora #$c0
    sta ptr1+1
    cmp #$c3
    bne :+
    lda ptr1
    cmp #$e0
    bcc :+
    tya
    sta (ptr1),y
    rts
:   lda _hue
    sta (ptr1),y
    lda _mark+1
    asl ptr1
    rol a
    asl ptr1
    rol a
    asl ptr1
    rol a
    ora #$e0
    sta ptr1+1
    lda _pixels
    sta ptr2
    lda _pixels+1
    sta ptr2+1
    ldy #7
:   lda (ptr2),y
    sta (ptr1),y
    dey
    bpl :-
    rts


.ifdef __C64__
; Patched in the cartridge payload only. No probing or writes to attached
; expansions when the same PRG is started from floppy.
.export _cartridge, _fetch
_cartridge: .byte 0
.byte $43,$49,$44,$2d,$45,$46,$2d,$31
_fetch:
    ; The entire copy runs below $8000. Never execute code through the cart.
    sei
    clc
    adc #5
    sta $de00
    lda $01
    pha
    lda #$37
    sta $01
    lda #6
    sta $de02
    ldx #0
:   .repeat 23,p
    lda $8000+256*p,x
    sta $a800+256*p,x
    .endrepeat
    inx
    beq @tail
    jmp :-
@tail:
    lda #4
    sta $de02
    pla
    sta $01
    cli
    rts
.endif

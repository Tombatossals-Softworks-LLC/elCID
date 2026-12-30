.export _stamp, _video, _is_pal, _erase
.export _veil, _paintRow
.import _mark, _hue, _pixels, _mood
.importzp ptr1, ptr2, tmp1, tmp2, tmp3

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

; void __fastcall__ veil(unsigned char colours)
; Give the whole picture one pair of colours. Black hides it. Brown shows
; the drawing in ink, before the illuminator gets to it.
_veil:
    ldx #127
:   .repeat 5,n
    sta $c000+128*n,x
    .endrepeat
    dex
    bpl :-
    rts

; void __fastcall__ paintRow(unsigned char row)
; Colour one text row of the picture through the current mood.
_paintRow:
    tax
    lda rowlo,x
    sta ptr1
    sta ptr2
    lda rowhi,x
    sta ptr1+1
    clc
    adc #4
    sta ptr2+1
    lda _mood
    asl
    asl
    asl
    asl
    sta tmp1
    ldy #39
@cell:
    sty tmp2
    lda (ptr1),y
    tax
    and #15
    ora tmp1
    tay
    lda palettes,y
    sta tmp3
    txa
    lsr
    lsr
    lsr
    lsr
    ora tmp1
    tay
    lda palettes,y
    asl
    asl
    asl
    asl
    ora tmp3
    ldy tmp2
    sta (ptr2),y
    dey
    bpl @cell
    rts

.rodata
rowlo: .repeat 16,n
    .byte <($bc00+40*n)
    .endrepeat
rowhi: .repeat 16,n
    .byte >($bc00+40*n)
    .endrepeat
; What each of the sixteen colours becomes. See MOODS in cid.c.
palettes:
    .byte 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15
    .byte 0,14,6,14,6,11,6,3,9,0,4,0,6,3,6,14        ; night
    .byte 0,7,2,10,2,9,0,7,2,9,10,9,8,10,2,10        ; blood
    .byte 0,7,9,15,9,8,0,15,8,9,10,9,8,15,12,10      ; memory
    .byte 0,15,9,14,6,11,0,10,9,0,8,0,11,5,4,12      ; dusk
    .byte 1,0,13,2,13,10,7,6,3,3,6,15,11,2,9,11      ; lightning
.code

.ifdef __C128__
.export _engrave
; Copy the linework of the incoming picture from the buffer.
_engrave:
    lda #0
    sta ptr1
    sta ptr2
    lda #$a8
    sta ptr1+1
    lda #$e0
    sta ptr2+1
    ldx #20
    ldy #0
:   lda (ptr1),y
    sta (ptr2),y
    iny
    bne :-
    inc ptr1+1
    inc ptr2+1
    dex
    bne :-
    rts
.else
.export _develop
; A picture from disk goes straight to the screen at $e000, which leaves
; its colours and actors under the KERNAL at $f400. Bring them to $bc00.
_develop:
    php
    sei
    lda $01
    pha
    lda #$30
    sta $01
    ldx #0
:   .repeat 3,p
    lda $f400+256*p,x
    sta $bc00+256*p,x
    .endrepeat
    inx
    bne :-
    pla
    sta $01
    plp
    rts
.endif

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
PICTURES = 8               ; first bank, see easyflash.py
_cartridge: .byte 0
.byte $43,$49,$44,$2d,$45,$46,$2d,$31
_fetch:
    ; The entire copy runs below $8000. Never execute code through the cart.
    sei
    clc
    adc #PICTURES-1
    sta $de00
    lda $01
    pha
    lda #$37
    sta $01
    lda #6
    sta $de02
    ldx #0
:   .repeat 20,p
    lda $8000+256*p,x
    sta $e000+256*p,x
    .endrepeat
    .repeat 3,p
    lda $9400+256*p,x
    sta $bc00+256*p,x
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

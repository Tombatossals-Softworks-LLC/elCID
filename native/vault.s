; The bookshelf. Every line of prose lives here, byte-pair compressed, out of
; the way of the program. build.py writes libro.inc and appends the shelf to
; the PRG. A constructor files it away before main() runs.
;
; C64: ids below SPLIT stay where they were loaded. The rest moves to
;      $c600..$dfff, partly behind the I/O chips.
; C128: the whole shelf moves to RAM 1, $8e00..$feff.
.export _unpack
.importzp ptr1, ptr2, ptr3, tmp1, tmp2, tmp3
.constructor stow

.include "libro.inc"

; The old text screen is idle memory once the VIC looks elsewhere.
; cid.c uses the rest of it.
_line = $0400
crate = $0500

.code
; void __fastcall__ unpack(unsigned id). Leaves the text in line[].
_unpack:
    sta ptr1
    stx ptr1+1
    lda #<sizes
    sta ptr2
    lda #>sizes
    sta ptr2+1
.ifdef __C128__
    lda #<ATTIC
    sta ptr3
    lda #>ATTIC
    sta ptr3+1
.else
    lda ptr1
    cmp #<SPLIT
    txa
    sbc #>SPLIT
    bcc @low
    sta ptr1+1
    lda ptr1
    sec
    sbc #<SPLIT
    sta ptr1
    lda #<(sizes+SPLIT)
    sta ptr2
    lda #>(sizes+SPLIT)
    sta ptr2+1
    lda #<ATTIC
    ldx #>ATTIC
    bne @from
@low:
    lda #<SHELF
    ldx #>SHELF
@from:
    sta ptr3
    stx ptr3+1
.endif
    ; Walk past the earlier messages. Only their lengths are stored.
    ldy #0
    ldx ptr1+1
    beq @rest
@page:
    jsr skip
    bne @page
    inc ptr2+1
    dex
    bne @page
@rest:
    cpy ptr1
    beq @found
    jsr skip
    jmp @rest
@found:
    lda (ptr2),y
    sta tmp1
    tay
    beq @end
.ifdef __C128__
    ; FETCH is in common RAM. $7f selects RAM 1 from top to bottom.
    php
    sei
    lda $02aa
    pha
    lda #ptr3
    sta $02aa
@byte:
    dey
    ldx #$7f
    jsr $02a2
    sta crate,y
    tya
    bne @byte
    pla
    sta $02aa
    plp
.else
    php
    sei
    lda $01
    pha
    lda #$30
    sta $01
:   dey
    lda (ptr3),y
    sta crate,y
    tya
    bne :-
    pla
    sta $01
    plp
.endif
@end:
    ; Y = 0: next byte. X: output. Pending second halves wait on the stack,
    ; at most DEPTH of them, counted in tmp2.
    ldx #0
    stx tmp2
    ldy #0
@next:
    cpy tmp1
    beq @stop
    lda crate,y
    iny
@expand:
    stx tmp3
    cmp #LITERALS
    bcs @pair
    tax
    lda letters,x
    ldx tmp3
    sta _line,x
    inx
    lda tmp2
    beq @next
    dec tmp2
    pla
    jmp @expand
@pair:
    sbc #LITERALS
    tax
    lda second,x
    pha
    inc tmp2
    lda first,x
    ldx tmp3
    jmp @expand
@stop:
    lda #0
    sta _line,x
    rts

skip:
    lda (ptr2),y
    clc
    adc ptr3
    sta ptr3
    bcc :+
    inc ptr3+1
:   iny
    rts

.segment "ONCE"
stow:
    php
    sei
.ifdef __C128__
    ; A page at a time from RAM 0 to RAM 1, through code in common RAM.
    ldx #mover_end-mover-1
:   lda mover,x
    sta $0200,x
    dex
    bpl :-
    lda #<SHELF
    sta ptr1
    lda #>SHELF
    sta ptr1+1
    lda #<ATTIC
    sta ptr2
    lda #>ATTIC
    sta ptr2+1
    lda #>(FILED+255)
    sta tmp1
    lda $ff00
    pha
    ldy #0
    jsr $0200
    pla
    sta $ff00
    plp
    rts
mover:
    lda #$3f
    sta $ff00
    lda (ptr1),y
    ldx #$7f
    stx $ff00
    sta (ptr2),y
    iny
    bne mover
    inc ptr1+1
    inc ptr2+1
    dec tmp1
    bne mover
    lda #$3f
    sta $ff00
    rts
mover_end:
.assert mover_end-mover<$a0, error, "Too long for the BASIC input buffer"
.else
    ; A RESTORE key press while the ROMs are out must find a vector.
    lda #<nmi
    sta $fffa
    lda #>nmi
    sta $fffb
    ; The areas may overlap and the target is higher. Last page first.
    lda $01
    pha
    lda #$30
    sta $01
    lda #<(SHELF+BELOW)
    sta ptr1
    lda #>(SHELF+BELOW+((FILED-BELOW+255)/256-1)*256)
    sta ptr1+1
    lda #<ATTIC
    sta ptr2
    lda #>(ATTIC+((FILED-BELOW+255)/256-1)*256)
    sta ptr2+1
    ldx #(FILED-BELOW+255)/256
    ldy #0
@move:
    dey
    lda (ptr1),y
    sta (ptr2),y
    tya
    bne @move
    dec ptr1+1
    dec ptr2+1
    dex
    bne @move
    pla
    sta $01
    plp
    rts
.code
nmi: rti
.endif

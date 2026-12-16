; C128 native only. The cc65 game and its heap use RAM 0.
; RAM 1 holds seven $1680-byte pictures, $1C00..$BC7F with half-page
; gaps. Leave the low system area alone and keep the KERNAL mapped.
;
; FETCH and STASH are the C128 KERNAL thunks in common RAM. See Mapping
; the Commodore 128, pp. 86-87. They restore the caller's $FF00 on each
; byte. $4E selects RAM 1 below $C000, leaving I/O, KERNAL and the NMI
; vector present. No change to common memory limits or VIC bank.

.export _cached, _retain
.importzp ptr1, ptr2

FETCH  = $02a2
FADDR  = $02aa
STASH  = $02af
SADDR  = $02b9
RAM1   = $4e
SLOTS  = 7

.bss
tags:  .res SLOTS

.data
order: .byte 0,1,2,3,4,5,6   ; most recently touched first

.rodata
pages: .byte $1c,$33,$4a,$61,$78,$8f,$a6

.code
; unsigned char __fastcall__ cached(unsigned char scene)
; A=1 on hit, A=0 on miss. On a miss, leave the entire buffer intact.
_cached:
    jsr find
    bcc miss
    jsr prepare
@page:
    ; The common-RAM routine has a mutable zero-page operand. Preserve
    ; it, and allow the normal keyboard IRQ to run between page copies.
    php
    sei
    lda FADDR
    pha
    lda #ptr2
    sta FADDR
@byte:
    ldx #RAM1
    jsr FETCH
    sta (ptr1),y
    iny
    bne @byte
    pla
    sta FADDR
    plp
    jsr advance
    bne @page
    lda #1
    rts
miss:
    lda #0
    rts

; void __fastcall__ retain(unsigned char scene)
; Commit only a successfully loaded picture. Reusing a tag updates its slot.
_retain:
    jsr find
    cmp #1
    bcc miss
    cmp #41
    bcs miss
    sta tags,y
    jsr prepare
@page:
    php
    sei
    lda SADDR
    pha
    lda #ptr2
    sta SADDR
@byte:
    lda (ptr1),y
    ldx #RAM1
    jsr STASH
    iny
    bne @byte
    pla
    sta SADDR
    plp
    jsr advance
    bne @page
    rts

; In A: ID. Out X: recency index, Y: physical slot. Carry on hit.
; The final slot doubles as the eviction candidate on a miss.
find:
    ldx #0
    cmp #1
    bcc @miss
    cmp #41
    bcs @miss
@next:
    ldy order,x
    cmp tags,y
    beq @hit
    inx
    cpx #SLOTS
    bne @next
    dex
@miss:
    clc
@hit:
    rts

prepare:
    cpx #0
    beq @first
@promote:
    lda order-1,x
    sta order,x
    dex
    bne @promote
    sty order
@first:
    ; Start halfway through the first indexed page. Then 22 complete
    ; pages give exactly $1680 bytes, finishing at $BE7F inclusive.
    lda #$80
    sta ptr1
    sta ptr2
    lda #$a7
    sta ptr1+1
    lda pages,y
    sec
    sbc #1
    sta ptr2+1
    ldy #$80
    rts
advance:
    inc ptr1+1
    inc ptr2+1
    lda ptr1+1
    cmp #$be
    rts

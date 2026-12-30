; EasyFlash reset, bank 0 ROMH. Initially only page 0..$0fff, I/O and the
; cartridge are visible. The 256-byte EasyFlash RAM survives bank changes.
.setcpu "6502"
.code
.org $e000
start:
    sei
    cld
    ldx #$ff
    txs
    lda #$37
    sta $01
    lda #$2f
    sta $00
    lda #0
    sta $d011
    sta $d020
    sta $d021
    ldx #0
:   lda launch,x
    sta $df00,x
    inx
    bne :-
    jmp $df00
irq:
    rti

launch:
    lda #4
    sta $de02
    jsr $fda3         ; IOINIT
    jsr $fd50         ; RAMTAS
    jsr $fd15         ; RESTOR
    jsr $ff5b         ; CINT, initialise the editor and keyboard
    sei
    lda #0
    sta $d011
    sta $d020
    sta $d021
    sta $fb
    sta $fd
    lda #8
    sta $fe
    lda #$37
    sta $01
    ldx #1
    lda #6
    sta $de02
bank:
    stx $de00
    lda #$80
    sta $fc
    ldy #0
page:
    lda ($fb),y
    sta ($fd),y
    iny
    bne page
    inc $fe
    lda $fe
    cmp #$d0          ; The I/O chips begin here and so does the end.
    beq done
    inc $fc
    lda $fc
    cmp #$a0
    bcc page
    inx
    bne bank
done:
    lda #4
    sta $de02
    cli
    jmp $080d
.assert *-launch<256, error, "EasyFlash boot stub too long"
.res $fffa-*, $ff
.word irq,start,irq

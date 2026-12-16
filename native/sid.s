; El Cid Campeador / Edición Leyenda
; "Las puertas de Vivar". Two plucked strings and a third voice for cues.
; cc65 fastcall, no IRQ. Call once per display frame, including at the prompt.
; ptr1 is the cc65 temporary pointer, dead across C calls.

.export _music_init, _music_mode, _music_tick, _music_fx
.importzp ptr1

SID = $d400

.bss
enabled:  .res 1
song:     .res 1
pos:      .res 1
timer:    .res 1
tuning:   .res 1
divider:  .res 1
cue:      .res 1
cpos:     .res 1
ctimer:   .res 1

.code

_music_init:
    ; A = 1 PAL, 0 NTSC. Preselect the frequency table offset.
    cmp #1
    beq :+
    lda #ntsc-pal
    bne @set
:   lda #0
@set:
    sta tuning
    ldx #24
    lda #0
:   sta SID,x
    dex
    bpl :-
    sta song
    sta divider
    ; Triangle strings. A short attack over a softer, longer drone.
    lda #$16
    sta SID+5
    lda #$28
    sta SID+6
    sta SID+12
    lda #$49
    sta SID+13
    lda #$03
    sta SID+17
    lda #0
    ; fall through to mute

_music_mode:
    ; 0 pause, 1 title, 2 road, 3 lament, 4 victory, 5 legend.
    ; Silence disk operations without restarting the tune in every room.
    cmp enabled
    beq @done
    sta enabled
    tax
    lda #0
    sta SID+24
    sta cue
    lda #$10
    sta SID+4
    sta SID+11
    sta SID+18
    cpx #0
    beq @done
    lda #13
    sta SID+24
    cpx song
    beq @done
    stx song
    lda #0
    sta pos
    lda #1
    sta timer
@done:
    rts

_music_fx:
    ; 1 quill, 2 hooves, 3 honour, 4 refusal, 5 juglar.
    ; A keystroke never cuts off a foreground cue.
    ldx enabled
    beq @done
    cmp #1
    bne :+
    ldx cue
    bne @done
:   tax
    stx cue
    lda #1
    sta ctimer
    lda #$10
    sta SID+18
    lda cstart-1,x
    sta cpos
    lda decay-1,x
    sta SID+19
    lda #$04
    sta SID+20
@done:
    rts

_music_tick:
    lda enabled
    beq @return
    ; One out of six NTSC fields is a hold. Score and cues tick at 50 Hz.
    lda tuning
    beq @pal
    inc divider
    lda divider
    cmp #6
    bne @pal
    lda #0
    sta divider
@return:
    rts
@pal:
    jsr cue_tick
    lda timer
    beq @return
    dec timer
    beq @step
    ; A complete frame of gate low before the next attack.
    lda timer
    cmp #1
    bne @return
    lda #$10
    sta SID+4
    lda pos
    and #3
    bne @return
    lda #$10
    sta SID+11
    rts

@step:
    ldx song
    lda pos
    cmp length-1,x
    bcc @play
    cpx #3
    bcs @return             ; endings play once, leaving the strings to decay
    lda #0
    sta pos
@play:
    lda tempo-1,x
    sta timer
    lda tune_lo-1,x
    sta ptr1
    lda tune_hi-1,x
    sta ptr1+1
    ldy pos
    tya
    and #3
    bne @lead
    lda (ptr1),y
    ldx #7
    jsr strike
    inc pos
    ldy pos
@lead:
    lda (ptr1),y
    inc pos
    ldx #0
    jmp strike

cue_tick:
    ldx cue
    beq @done
    dec ctimer
    beq @next
    lda ctimer
    cmp #1
    bne @done
    lda #$10
    sta SID+18
@done:
    rts
@next:
    lda cspeed-1,x
    sta ctimer
    ldy cpos
    inc cpos
    lda cues,y
    bne @play
    sta cue
    rts
@play:
    ldx #14

; A = note, X = voice register offset. A rest lets the envelope ring out.
strike:
    cmp #0
    beq @done
    clc
    adc tuning
    tay
    lda pal-2,y
    sta SID,x
    lda pal-1,y
    sta SID+1,x
    lda #$11
    cpx #14
    bne :+
    ldy cue
    lda wave-1,y
:   sta SID+4,x
@done:
    rts

.rodata
; Table index = 2 + 2*n. Round(frequency * 2^24 / clock), A4 = 440 Hz.
E2 = 2
F2 = 4
G2 = 6
A2 = 8
B2 = 10
C3 = 12
D3 = 14
E3 = 16
F3 = 18
G3 = 20
A3 = 22
B3 = 24
C4 = 26
D4 = 28
E4 = 30
F4 = 32
G4 = 34
A4 = 36
B4 = 38
C5 = 40
D5 = 42
E5 = 44
F5 = 46
G5 = 48
A5 = 50
B5 = 52
C6 = 54
D6 = 56
E6 = 58
pal:                        ; 985248 Hz
    .word 1403,1487,1669,1873,2103,2228,2500,2807
    .word 2973,3338,3746,4205,4455,5001,5613,5947
    .word 6675,7493,8410,8910,10001,11226,11894,13350
    .word 14985,16820,17820,20003,22452
ntsc:                       ; 1022727 Hz
    .word 1352,1432,1608,1804,2025,2146,2409,2704
    .word 2864,3215,3609,4051,4292,4817,5407,5729
    .word 6430,7218,8102,8584,9635,10815,11458,12861
    .word 14436,16204,17167,19270,21629

tempo:   .byte 7,10,12,6,6
tune_lo: .lobytes opening,road,lament,joy,joy
tune_hi: .hibytes opening,road,lament,joy,joy
length:  .byte road-opening,lament-road,joy-lament,coda-joy,end_score-joy

; Four groups per bar of 6/8. Each group is bass followed by three
; sixteenths on the treble course. A zero is a rest.
; Cantar I. Descending E Phrygian figure, answered above the fifth.
opening:
    .byte E3,E5, 0,D5, B3,C5,B4, 0, E3,A4, 0,G4, B3,F4, 0, 0
    .byte E3,E4, 0,F4,  0,G4,A4, 0, B2,B4, 0, 0, B3, 0,A4,B4
    .byte C3,C5, 0,E5, G3,D5, 0,C5, D3,A4, 0, 0, A3,F4,G4,A4
    .byte E3,B4, 0,G4, B2,F4, 0,E4, E3, 0, 0, 0,  0, 0,B4,D5
    .byte E3,E5, 0,D5, B3,C5,B4, 0, A2,A4, 0,B4, E3,C5, 0, 0
    .byte G2,D5, 0,G4, D3,B4, 0,D5, C3,E5, 0, 0, G3,G5,F5,E5
    .byte D3,D5, 0,A4, A3,F5, 0,E5, F2,D5,C5, 0, C3,A4, 0,G4
    .byte E3,F4, 0,E4, B2, 0, 0,B4, E3,E4, 0, 0,  0, 0, 0, 0

; Cantar II. A slower, spacious variation for the road to Valencia.
road:
    .byte E2, 0, 0,B3, B2,E4, 0, 0, E3, 0, 0,G4,  0,F4, 0, 0
    .byte E2,E4, 0, 0, B2, 0, 0, 0,  0, 0, 0, 0,  0, 0,B3,D4
    .byte C3,E4, 0, 0, G3,G4, 0, 0, D3,F4, 0,E4, A3,D4, 0, 0
    .byte E2, 0, 0,B3, B2,E4, 0, 0,  0, 0, 0, 0,  0, 0, 0, 0
    .byte A2, 0,E4,A4, E3, 0, 0, 0, A3,C5, 0, 0, E3, 0, 0,B4
    .byte G2,G4, 0, 0, D3, 0, 0,A4, G3,B4, 0, 0,  0, 0, 0, 0
    .byte F2,A4, 0,G4, C3,F4, 0, 0, F3, 0, 0,E4,  0,D4, 0, 0
    .byte E2,E4, 0, 0, B2, 0, 0, 0, E3, 0, 0, 0,  0, 0, 0, 0
    .byte C3, 0, 0,G4, G3,E5, 0, 0,  0,D5, 0,C5, G3, 0, 0, 0
    .byte D3,A4, 0, 0, A3,F4, 0, 0, D3, 0, 0, 0,  0,A4,B4,C5
    .byte A2,B4, 0,A4, E3, 0, 0,G4, F2,F4, 0, 0, C3, 0, 0, 0
    .byte E2,E4, 0, 0, B2, 0, 0, 0, E3, 0, 0, 0,  0, 0, 0, 0

; The opening call, now an octave below.
lament:
    .byte E2,E4, 0,D4,  0,C4,B3, 0, A2,A3, 0,G3, F2,F3, 0, 0
    .byte E2,E3, 0, 0,  0, 0, 0, 0,  0, 0, 0, 0,  0, 0, 0, 0

; Cantar III. The rising answer in C. The legend adds a bell peal.
joy:
    .byte C3,C4,E4,G4, C3,C5, 0, 0, G2,B4, 0,G4, D3,D5, 0, 0
    .byte A2,E5, 0,C5, E3,A4,B4,C5, F2,A4, 0, 0, C3, 0,G4,A4
    .byte G2,B4, 0,D5, D3,G5, 0,F5, G3,E5,D5, 0, G2,B4, 0, 0
    .byte C3,C5, 0, 0, G3,E5, 0, 0, C3,C5, 0, 0,  0, 0, 0, 0
coda:
    .byte F3,A4, 0,C5, C3,F5, 0,E5, G3,D5, 0,B4, D3,G4, 0, 0
    .byte A2,A4,C5,E5, E3,A5, 0,G5, F3,F5,E5, 0, C3,C5, 0, 0
    .byte G2,D5, 0,F5, D3,G5, 0,B5, G3,G5, 0,D5, G2,B4, 0, 0
    .byte C3,C5, 0, 0, G3,G5, 0, 0, C3,C6, 0, 0,  0, 0, 0, 0
end_score:

wave:    .byte $81,$11,$11,$11,$41
decay:   .byte $01,$03,$06,$16,$24
cspeed:  .byte 3,4,5,6,7
cstart:  .byte 0,hoof-cues,honour-cues,refuse-cues,canta-cues
cues:    .byte C6,0
hoof:    .byte E3,B2,0
honour:  .byte E4,B4,E5,G5,B5,E6,0
refuse:  .byte F3,E3,0
canta:   .byte E4,F4,G4,A4,B4,C5,B4,G4,A4,G4,F4,E4,0

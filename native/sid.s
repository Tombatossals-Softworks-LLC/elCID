; El Cid Campeador. Original dances and cantigas for three SID voices.
; Treble (flute or plucked gut), bass (drone and fifths), and a tabor
; that yields its channel immediately to the action. Called at the prompt.
.export _music_init, _music_mode, _music_tick, _music_fx
.importzp ptr1

SID = $d400
.bss
enabled: .res 1
song:    .res 1
pos:     .res 1
timer:   .res 1
tuning:  .res 1
divider: .res 1
cue:     .res 1
cpos:    .res 1
ctimer:  .res 1
reed:    .res 1
note:    .res 1
phase:   .res 1
hold:    .res 1
bend:    .res 1

.code
_music_init:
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
    ; Medium pulse width. The bass uses a rounder triangle.
    lda #$05
    sta SID+3
    lda #$23
    sta SID+12
    lda #$88
    sta SID+13
    lda #$03
    sta SID+17
    lda #0
_music_mode:
    cmp enabled
    beq @done
    sta enabled
    tax
    lda #0
    sta SID+24
    sta cue
    sta hold
    sta note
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
    lda timbre-1,x
    sta reed
    lda attack-1,x
    sta SID+5
    lda sustain-1,x
    sta SID+6
    lda #0
    sta pos
    lda #1
    sta timer
@done:
    rts

_music_fx:
    ldx enabled
    beq @done
    cmp #1
    bne :+
    ldx cue
    bne @done              ; Do not interrupt a flourish on each key.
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
    lda release-1,x
    sta SID+20
@done:
    rts

_music_tick:
    ; Return a 50 Hz clock to the animator, including when muted.
    lda tuning
    beq @pal
    inc divider
    lda divider
    cmp #6
    bne @pal
    lda #0
    sta divider
    rts
@pal:
    lda enabled
    beq :+
    jsr cue_tick
    jsr score
:   lda #1
    rts

score:
    lda timer
    beq @return
    dec timer
    beq @step
    lda timer
    cmp #1
    beq :+
    jmp vibrato
:
    ; One frame of gate low. A marked treble note ties into a rest.
    lda hold
    bne :+
    lda reed
    and #$fe
    sta SID+4
    lda #0
    sta note
:   lda pos
    and #3
    bne @return
    lda #$10
    sta SID+11
@return:
    rts
@step:
    ldx song
    lda pos
    cmp length-1,x
    bcc @play
    cpx #3
    bcc :+
    cpx #6
    bcc @return            ; play the three endings once
:   lda #0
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
    bne @answer
    lda (ptr1),y
    ldx #7
    jsr strike
    jsr beat
    inc pos
    ldy pos
    bne @lead
@answer:
    ; On the quieter pieces let a higher string answer the bass one
    ; subdivision later, only when no dialogue or action owns voice 3.
    cmp #2
    bne @lead
    lda cue
    bne @lead
    ldx song
    lda rhythm-1,x
    bne @lead
    cpx #3
    beq @lead
    dey
    dey
    lda (ptr1),y
    beq @restore
    clc
    adc #14                  ; octave
    pha
    lda #18
    jsr _music_fx
    pla
    sta echo
@restore:
    ldy pos
@lead:
    lda (ptr1),y
    inc pos
    pha
    and #128
    sta hold
    pla
    and #127
    ldx #0
    jmp strike

; A small, symmetric vibrato applied to the original frequency, never
; integrated into it. Carry is propagated even at a page boundary.
vibrato:
    ldx note
    beq @done
    inc phase
    lda phase
    and #7
    tay
    lda modulation,y
    sta bend
    asl
    lda #0
    sbc #0
    eor #$ff
    tay
    clc
    lda pal-2,x
    adc bend
    sta SID
    tya
    adc pal-1,x
    sta SID+1
@done:
    rts

beat:
    lda cue
    bne @done
    ldy song
    lda rhythm-1,y
    beq @done
    ; Strong, weak, silent, weak, in four groups of three.
    ldy pos
    tya
    and #12
    cmp #8
    beq @done
    and #4
    beq @down
    lda #17
    bne @drum
@down:
    lda #16
@drum:
    jmp _music_fx
@done:
    rts

cue_tick:
    ldx cue
    beq @done
    dec ctimer
    beq @next
    lda ctimer
    cmp #1
    bne @slide
    lda wave-1,x
    and #$fe
    sta SID+18
@done:
    rts
@slide:
    lda slide-1,x
    beq @done
    clc
    adc bendfx
    sta bendfx
    sta SID+15
    rts
@next:
    lda cspeed-1,x
    sta ctimer
    ldy cpos
    inc cpos
    lda cues,y
    cmp #$ff
    bne :+
    lda echo
:   cmp #0
    bne @play
    sta cue
    rts
@play:
    ldx #14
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
    cpx #14
    bne :+
    sta bendfx
    ldy cue
    lda wave-1,y
    jmp @gate
:   cpx #7
    beq @bass
    sty note
    lda #0
    sta phase
    lda reed
    jmp @gate
@bass:
    lda #$11
@gate:
    sta SID+4,x
@done:
    rts

.bss
bendfx: .res 1
echo: .res 1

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


; Vivar, Castilla, derrota, victoria, leyenda, Cardeña, frontera,
; Levante, créditos, Corpes, lid, acecho. The victory and legend share a
; refrain.
tempo:   .byte 8,10,13,7,7,15,7,9,8,14,5,7
timbre:  .byte $41,$11,$11,$41,$41,$11,$41,$11,$41,$11,$41,$11
attack:  .byte $24,$05,$48,$15,$15,$58,$14,$14,$25,$37,$04,$26
sustain: .byte $36,$28,$59,$36,$36,$89,$26,$48,$36,$69,$46,$58
rhythm:  .byte 1,0,0,1,1,0,1,1,1,0,1,1
modulation: .byte 0,12,18,12,0,244,238,244
tune_lo: .lobytes opening,road,lament,joy,joy,abbey,march,garden,juglar,forest,battle,stalk
tune_hi: .hibytes opening,road,lament,joy,joy,abbey,march,garden,juglar,forest,battle,stalk
length:  .byte road-opening,lament-road,joy-lament,coda-joy,abbey-joy
         .byte march-abbey,garden-march,juglar-garden,forest-juglar,battle-forest,stalk-battle
         .byte end_score-stalk
T = 128    ; tie to the next zero
; Four groups per bar of 6/8. Each group is bass followed by three
; sixteenths on the treble course. A zero is a rest.
; Cantar I. Descending E Phrygian figure, answered above the fifth.
opening:
    .byte E3,E5+T,0,D5, B3,C5,B4, 0, E3,A4, 0,G4, B3,F4, 0, 0
    .byte E3,E4, 0,F4,  0,G4,A4, 0, B2,B4+T,0,0, B3, 0,A4,B4
    .byte C3,C5, 0,E5, G3,D5, 0,C5, D3,A4, 0, 0, A3,F4,G4,A4
    .byte E3,B4, 0,G4, B2,F4, 0,E4, E3, 0, 0, 0,  0, 0,B4,D5
    .byte E3,E5+T,0,D5, B3,C5,B4, 0, A2,A4, 0,B4, E3,C5, 0, 0
    .byte G2,D5, 0,G4, D3,B4, 0,D5, C3,E5, 0, 0, G3,G5,F5,E5
    .byte D3,D5, 0,A4, A3,F5, 0,E5, F2,D5,C5, 0, C3,A4, 0,G4
    .byte E3,F4, 0,E4, B2, 0, 0,B4, E3,E4, 0, 0,  0, 0, 0, 0

; Cantar II. A slower, spacious variation for the road to Valencia.
road:
    .byte E2, 0, 0,B3, B2,E4, 0, 0, E3, 0, 0,G4,  0,F4, 0, 0
    .byte E2,E4+T,0,0, B2, 0, 0, 0,  0, 0, 0, 0,  0, 0,B3,D4
    .byte C3,E4+T,0,0, G3,G4, 0, 0, D3,F4, 0,E4, A3,D4, 0, 0
    .byte E2, 0, 0,B3, B2,E4, 0, 0,  0, 0, 0, 0,  0, 0, 0, 0
    .byte A2, 0,E4,A4, E3, 0, 0, 0, A3,C5, 0, 0, E3, 0, 0,B4
    .byte G2,G4, 0, 0, D3, 0, 0,A4, G3,B4, 0, 0,  0, 0, 0, 0
    .byte F2,A4, 0,G4, C3,F4, 0, 0, F3, 0, 0,E4,  0,D4, 0, 0
    .byte E2,E4+T,0,0, B2, 0, 0, 0, E3, 0, 0, 0,  0, 0, 0, 0
    .byte C3, 0, 0,G4, G3,E5, 0, 0,  0,D5, 0,C5, G3, 0, 0, 0
    .byte D3,A4, 0, 0, A3,F4, 0, 0, D3, 0, 0, 0,  0,A4,B4,C5
    .byte A2,B4, 0,A4, E3, 0, 0,G4, F2,F4, 0, 0, C3, 0, 0, 0
    .byte E2,E4+T,0,0, B2, 0, 0, 0, E3, 0, 0, 0,  0, 0, 0, 0

; The opening call, now an octave below.
lament:
    .byte E2,E4, 0,D4,  0,C4,B3, 0, A2,A3, 0,G3, F2,F3, 0, 0
    .byte E2,E3, 0, 0,  0, 0, 0, 0,  0, 0, 0, 0,  0, 0, 0, 0

; Cantar III. The rising answer in C. The legend adds a bell peal.
joy:
    .byte C3,C4,E4,G4, C3,C5+T,0,0, G2,B4, 0,G4, D3,D5, 0, 0
    .byte A2,E5, 0,C5, E3,A4,B4,C5, F2,A4, 0, 0, C3, 0,G4,A4
    .byte G2,B4, 0,D5, D3,G5, 0,F5, G3,E5,D5, 0, G2,B4, 0, 0
    .byte C3,C5+T,0,0, G3,E5, 0, 0, C3,C5+T,0,0,  0, 0, 0, 0
coda:
    .byte F3,A4, 0,C5, C3,F5, 0,E5, G3,D5, 0,B4, D3,G4, 0, 0
    .byte A2,A4,C5,E5, E3,A5, 0,G5, F3,F5,E5, 0, C3,C5+T,0,0
    .byte G2,D5, 0,F5, D3,G5, 0,B5, G3,G5, 0,D5, G2,B4, 0, 0
    .byte C3,C5+T,0,0, G3,G5, 0, 0, C3,C6, 0, 0,  0, 0, 0, 0

; San Pedro. A response around the open fifth D-A.
abbey:
    .byte D3,D4+T,0,0, A2,F4+T,0,G4, D3,A4+T,0,0, D3,0,G4,F4
    .byte C3,E4+T,0,0, G2,G4+T,0,E4, D3,D4+T,0,0, A2,0,0,0
    .byte F3,A4+T,0,C5, C3,D5+T,0,0, G2,B4+T,0,A4, D3,G4+T,0,0
    .byte A2,F4+T,0,G4, A3,E4+T,0,0, D3,D4+T,0,0, A2,0,0,0
; Alcocer. Repeated calls separated by short breaths.
march:
    .byte D3,A4,0,A4, A2,D5+T,0,C5, D3,A4,0,F4, A2,D4,0,0
    .byte G2,G4,0,A4, D3,B4,0,A4, C3,G4+T,0,F4, A2,E4,0,0
    .byte D3,F4,G4,A4, A2,D5+T,0,A4, D3,F5,0,E5, A2,D5,0,0
    .byte C3,C5,0,G4, G2,E4,F4,G4, A2,A4+T,0,0, A3,0,G4,A4
    .byte D3,D5,0,C5, A2,A4,0,F4, D3,D4,0,0, A2,F4,G4,A4
    .byte G2,B4+T,0,A4, C3,G4,0,E4, D3,D4+T,0,0, A2,0,0,0
; La acequia. Turns on E and the adjacent F.
garden:
    .byte E3,B4,C5,B4, B2,A4,0,G4, E3,F4,0,E4, B2,0,0,0
    .byte F3,F4,G4,A4, C3,C5+T,0,B4, D3,A4,0,F4, E3,E4+T,0,0
    .byte A2,E4,0,A4, E3,B4,C5,D5, A3,E5+T,0,D5, E3,C5,0,0
    .byte G2,D5,0,C5, D3,B4,A4,G4, F2,A4+T,0,0, C3,0,0,0
    .byte E3,B4,C5,B4, B2,A4,0,G4, A2,A4,0,C5, E3,E5+T,0,0
    .byte D3,D5,C5,A4, A2,G4,0,F4, E3,E4+T,0,0, B2,0,0,0
; Estampida de los tres juglares.
juglar:
    .byte G2,G4,0,B4, D3,D5+T,0,B4, G3,A4,B4,C5, D3,B4,0,0
    .byte C3,E5,0,D5, G2,C5,0,B4, D3,A4+T,0,0, A2,0,G4,A4
    .byte G2,B4,C5,D5, D3,G5+T,0,D5, C3,E5,0,C5, G2,B4,0,G4
    .byte D3,A4,0,F4, A2,A4,C5,A4, G2,G4+T,0,0, D3,0,0,0
forest:
    .byte E2,B3+T,0,0, 0,0,0,C4, E2,B3+T,0,0, B2,0,0,0
    .byte F2,A3+T,0,0, C3,0,0,G3, E2,F3+T,0,E3, 0,0,0,0
    .byte A2,C4+T,0,0, E3,E4+T,0,F4, B2,E4+T,0,0, 0,0,0,0
    .byte D3,D4+T,0,A3, F2,F3+T,0,0, E2,E3+T,0,0, 0,0,0,0
; La lid. The march of Alcocer at a gallop, now climbing instead of calling.
battle:
    .byte D3,D5,0,D5, A2,C5,D5,0, D3,F5,0,E5, A2,D5,C5,A4
    .byte C3,C5,0,C5, G2,A4,C5,0, C3,E5,0,D5, G2,C5,A4,G4
    .byte D3,A4,D5,A4, A2,F5,0,E5, G2,D5,0,B4, D3,G5,F5,D5
    .byte C3,E5,0,C5, G2,G4,C5,E5, A2,A5+T,0,0, A2,0,A4,C5
    .byte F2,F5,0,F5, C3,E5,F5,0, G2,G5,0,F5, D3,D5,B4,D5
    .byte C3,E5,G5,E5, G2,C5,0,G4, D3,D5+T,0,0, A2,0,A4,C5
; Al acecho. Three notes that never settle, for lions and lawsuits.
stalk:
    .byte E3,0,E4,F4, E3,0,E4,0, F3,0,F4,G4, E3,0,E4,0
    .byte E3,0,G4,A4, E3,0,G4,0, D3,0,F4,E4, E3,0,0,0
    .byte A2,0,C5,B4, A2,0,A4,0, F2,0,A4,G4, F2,0,F4,0
    .byte E2,0,E4,F4, B2,0,A4,G4, E2,F4,0,E4, B2,0,B3,D4
end_score:

; Voice 3. Pitch slides are signed steps in the high frequency byte.
;                         quill, hoof, honour, no, song, lift, latch, coin,
; water, bell, lion, horn, page, step, dance, drum, rim, reply, clash, fall, gallop
wave:    .byte $11,$11,$11,$11,$41,$11,$81,$11, $11,$11,$81,$41,$81,$81,$11,$11,$81,$11, $81,$81,$11
decay:   .byte $01,$02,$06,$15,$24,$03,$03,$04, $14,$09,$39,$14,$12,$05,$05,$03,$01,$04, $06,$1b,$02
release: .byte $01,$02,$07,$04,$04,$03,$02,$06, $04,$1a,$58,$06,$01,$03,$02,$01,$01,$07, $15,$0a,$01
cspeed:  .byte   3,  5,  5,  6,  7,  4,  6,  4,   4, 12,  9,  6,  4,  7,  5,  5,  3,  7,   4, 12,  5
slide:   .byte   0,255,  0,255,  0,  0,255,  0,   2,  0,255,  0,  0,255,  0,254,  0,  0,   0,254,255
cstart:  .byte 0,hoof-cues,honour-cues,refuse-cues,canta-cues,lift-cues,lock-cues,gold-cues
         .byte water-cues,bell-cues,lion-cues,horn-cues,page-cues,step-cues,dance-cues,drum-cues,rim-cues,reply-cues
         .byte clash-cues,fall-cues,gallop-cues
cues:    .byte D4,0
hoof:    .byte F3,C3,A2,D3,0
honour:  .byte E4,B4,E5,G5,B5,E6,0
refuse:  .byte F3,E3,0
canta:   .byte E4,F4,G4,A4,B4,C5,B4,G4,A4,G4,F4,E4,0
lift:    .byte A4,E5,0
lock:    .byte A3,E3,A4,0
gold:    .byte B5,E6,B5,E6,0
water:   .byte D4,G4,B4,E5,0
bell:    .byte D5,A5,D6,0
lion:    .byte G4,E4,D4,C4,A3,0
horn:    .byte D4,A4,D5,D5,0
page:    .byte E4,A4,0
step:    .byte A3,F3,0
dance:   .byte G4,B4,D5,B4,G4,0
drum:    .byte E3,0
rim:     .byte D4,0
reply:   .byte $ff,0
clash:   .byte D6,A5,E6,0
fall:    .byte E3,A2,0
gallop:  .byte D3,A2,D3,D3,A2,D3,0

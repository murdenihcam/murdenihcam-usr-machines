; Engine of SMP-CM "COPY MACHINE" v0.2: plays three copies of one UW ROM or internal
; (E12) sample window at the same time, each at its own speed (negative speeds play
; backwards), after the Max for Live device "Copy Machine".
; The wrapper defines BANK_ID (0 internal, 1 UW ROM, -1 both: SMPL 0..UW_SLOTS-1
; are UW ROM slots, the settings after them internal ones; then UW_SLOTS too).
;
; Parameters, Y:(r6+1..8), all latched at TRIG except PTCH:
;   1 PTCH  raw14 bipolar  (setting - 64) / 2 semitones: -32..+32, the original's pitch
;   2 SMPL  index          UW 0..47, then internal 0..20
;   3 MODE  index          0 DEV1, 1 DEV2, 2 HARM, 3 SUBH, 4 EXPO
;   4 RNGE  raw14          range of MODE (table PARAM)
;   5 STRT  unipolar Q23   window start as a fraction of the sample
;   6 END   unipolar Q23   window end; END before STRT plays everything backwards
;   7 LOOP  index          0 OFF (each copy plays through once), 1 FWD, 2 REV, 3 BI
;   8 RAND  raw14          chance and size of random differences between the copies
;
; Copy i speeds (the knob laws are those of the Max for Live device):
;   DEV1  1 + u * w, u random -1..1 (a new draw at every TRIG), w 0.05..1.5 over RNGE
;   DEV2  the same with w 0.2..7.8: many copies run backwards
;   HARM  M * (i + 1), M -0.01..2 over RNGE (1 at 64: the harmonic series)
;   SUBH  -1 / (|M| * (i + 1)), |M| 0.0625..0.27: a backwards subharmonic series
;   EXPO  2^(i * s / 12), 0..0.35 nepers per copy over RNGE
; In DEV1, DEV2 and EXPO copy 0 is the original; |speed| is at least 1/32 in DEV1/DEV2.
;
; RAND (p = RAND / 127): at every TRIG each of copies 1 and 2 is changed with chance p:
; its speed by up to +-6 % * p, its start and end point by up to +-20 % * p of the
; window; and with chance p one of copies 1, 2 plays backwards. Copy 0 never changes.
;
; Three copies are read at half rate (16 frames each, two copies per SAMPLE_READ,
; mixed at 22 kHz and interpolated up), the "higher fidelity" tier of SMP-CM v0.1.
;
; LOOP FWD / REV / BI: each copy runs through its window and wraps (FWD), the same
; reversed (REV), or turns round at the edges (BI). Each copy fades out over its
; last frames before the window edge it is moving towards, so loops and ends do
; not click; LOOP OFF stops a copy there, and the voice ends with the last one.
;
; The block of a TRIG plays silence (S_WARM): TRIG leaves no cycles for the copies.
;
; Y state: 9 bank 10 slot 11 active 12 native step (Q16.16) 13 lo 14 hi 15 hi-lo
;  16 copies 17 loop mode 18 random seed 19 last coarse sample 20 window reversed
;  21 tier shift 22 copies per read 23 log2 frames per copy 24 half the frames per copy
;  25 taper shift 26 RAND probability (Q23) 27 reversed copy 29 copies still playing
;  56 frames per copy 60 taper length 61 warm-up 63 sample length
; X records, 16 words per copy at X:(r6+16i): 0/1 position int/frac, 2 speed ratio
;  (Q19, signed), 3 gain at the end of the last block, 4 playing, 5 lo, 6 gain target,
;  7 hi, 8 hi-lo

P_PTCH  equ 1
P_SMPL  equ 2
P_MODE  equ 3
P_RNGE  equ 4
P_STRT  equ 5
P_END   equ 6
P_LOOP  equ 7
P_RAND  equ 8
S_BANK  equ 9
S_SLOT  equ 10
S_ACT   equ 11
S_STEP  equ 12
S_LO    equ 13
S_HI    equ 14
S_WIN   equ 15
S_N     equ 16
S_LOOP  equ 17
S_SEED  equ 18
S_HP    equ 19
S_REV   equ 20
S_SH    equ 21
S_G     equ 22
S_FSH   equ 23
S_HALF  equ 24
S_TS    equ 25
S_P     equ 26
T_REVI  equ 27
T_RAT   equ 28
S_LIVE  equ 29
T_RI    equ 30
T_RF    equ 31
T_NEG   equ 32
T_CI    equ 34
T_CN    equ 35
T_N0    equ 36
T_I     equ 37
T_RR    equ 38
T_ACC   equ 39
H_ACC   equ 40                  ; 40..55: the coarse-rate sum
S_F     equ 56
T_MODE  equ 57
T_G0    equ 58
T_ZERO  equ 59
S_TL    equ 60
S_WARM  equ 61
T_W5    equ 62
S_LEN   equ 63
NCOPY   equ 3
MIN_SPEED equ $004000          ; 1/32
K06     equ $07ae14             ; 0.06
W20     equ $19999a             ; 0.2

MIN_WIN equ 64                  ; shortest window in frames
SEED0   equ $2a5b3d
UNITY   equ $080000             ; speed 1.0 in Q19

        section COPYM
RENDER:
        movec   #>$ffffff,m6
        move    y:(r6+S_ACT),a
        tst     a
        beq     SILENCE
        move    y:(r6+S_WARM),a
        tst     a
        beq     R_RUN
        clr     a               ; the block of a TRIG only plays silence: TRIG's own
        move    a,y:(r6+S_WARM) ; work leaves no cycles for the copies
        rep     #32
        move    a,y:(r7)+
        rts
R_RUN:
        bsr     LINEAR

        ; ---- base rate R = step * 2^((PTCH - 64) / 24): int in Y+T_RI, fraction (Q23) in Y+T_RF ----
        move    y:(r6+P_PTCH),a
        move    #0,x0           ; (TB_PITCH is 0)
        bsr     KLOOK           ; Y0 = PITCH[k]
        move    y:(r6+S_STEP),x0
        mpy     x0,y0,a
        asr     #13,a,a         ; 24.24 frames per output sample
        move    y:(r6+S_SH),x0
        asl     x0,a,a          ; times the tier's position stride
        move    a1,y:(r6+T_RI)
        move    a0,b
        lsr     #1,b
        move    b1,y:(r6+T_RF)

        ; ---- clear the output and the coarse sum ----
        clr     a
        move    y:(r6+S_SH),b
        tst     b
        bne     R_CLR_COARSE
        rep     #32
        move    a,y:(r7)+       ; full rate: the output is the sum (R7 is back at the block start)
        bra     R_CLR_DONE
R_CLR_COARSE:
        lua     (r6+H_ACC),r0
        rep     #16
        move    a,y:(r0)+
R_CLR_DONE:

        ; ---- groups of copies that share one SAMPLE_READ ----
        clr     a
        move    a,y:(r6+T_CI)
R_GROUP:
        move    y:(r6+S_N),a
        move    y:(r6+T_CI),x0
        sub     x0,a
        move    y:(r6+S_G),x0
        cmp     x0,a
        tfr     x0,a    ifgt    ; copies in this group
        move    a1,y:(r6+T_CN)
        move    a1,n3
        move    y:(r6+S_FSH),x0
        asl     x0,a,a
        move    a1,y:(r6+T_N0)  ; frames to read
        move    y:(r6+T_CI),a
        asl     #4,a,a
        move    a1,n6
        move    #16,n5
        move    y:(r6+S_F),n1
        move    y:(r6+S_HALF),n2
        lua     (r6)+n6,r5      ; the first copy's record
POS_ADDR:
        move    #>$000000,r1    ; kind 4 / TEMP_Y
        dor     n3,R_POS_END
        bsr     COPYPOS
        lua     (r5)+n5,r5
        lua     (r1)+n1,r1
R_POS_END:
        move    y:(r6+T_N0),n0
        move    y:(r6+S_BANK),x0
        move    y:(r6+S_SLOT),y0
READ_SAMPLES:
        jsr     >$000000        ; kind 5 / SAMPLE_READ
        tst     a
        beq     SILENCE
        bsr     LINEAR
        move    y:(r6+T_CI),a
        asl     #4,a,a
        move    a1,n6
        move    #16,n5
        move    y:(r6+S_F),n1
        move    y:(r6+S_F),n2
        move    y:(r6+T_CN),n3
        lua     (r6)+n6,r5
PCM_ADDR:
        move    #>$000000,r1    ; kind 3 / TEMP_X
        dor     n3,R_MIX_END
        bsr     COPYMIX
        lua     (r5)+n5,r5
        lua     (r1)+n1,r1
R_MIX_END:
        move    y:(r6+T_CI),a
        move    y:(r6+S_G),x0
        add     x0,a
        move    a1,y:(r6+T_CI)
        move    y:(r6+S_N),x0
        cmp     x0,a
        blt     R_GROUP

        ; ---- coarse sum -> output ----
        move    y:(r6+S_SH),a
        tst     a
        beq     R_MIXED
        move    #>$1f,x0
        movec   x0,m2
        lua     (r6+H_ACC),r0
        move    r7,r2
        move    y:(r6+S_HP),y0
        move    #>1,x0
        cmp     x0,a
        bne     R_UP4
        move    #>$400000,x1
        move    y:(r0)+,y1
        dor     #16,R_UP2_END
        mpy     y0,x1,a
        mac     y1,x1,a y1,y0
        move    a,y:(r2)+
        move    y0,y:(r2)+
        move    y:(r0)+,y1
R_UP2_END:
        bra     R_UP_DONE
R_UP4:
        dor     #8,R_UP4_END
        move    y:(r0)+,y1
        move    y1,a
        sub     y0,a
        asr     #2,a,a
        move    a1,x0
        move    y0,b
        add     x0,b
        add     x0,b    b,y:(r2)+
        add     x0,b    b,y:(r2)+
        move    b,y:(r2)+
        move    y1,y:(r2)+
        move    y1,y0
R_UP4_END:
R_UP_DONE:
        move    y0,y:(r6+S_HP)
        move    #>$ffffff,x0
        movec   x0,m2
R_MIXED:
        move    y:(r6+S_LIVE),a
        tst     a
        bne     R_RET
        clr     a
        move    a,y:(r6+S_ACT)  ; every copy has played to the end of the window
R_RET:
        rts

; One copy's block: its positions (F of them, from R1 on in the temporary Y), the
; new position with the loop wrap, and the gain target. In: R5 = its record, R1,
; N2 = F / 2.
COPYPOS:
        move    x:(r5+2),y0     ; speed ratio
        move    y:(r6+T_RI),x1
        move    y:(r6+T_RF),x0
        mpy     x1,y0,a
        asl     #4,a,a
        mpy     x0,y0,b
        asr     #19,b,b
        add     b,a             ; A = the step between this tier's positions, 24.24, signed
        move    a1,x1
        move    a0,x0
        asl     a
        move    a1,y1
        move    a0,y0           ; twice the step: A and B take turns
        move    x:(r5),a
        move    x:(r5+1),a0
        tfr     a,b
        add     x,b
        move    r1,r0
        dor     n2,CP_LOOP_END
        add     y,a     a,y:(r0)+       ; store a position, then advance
        add     y,b     b,y:(r0)+
CP_LOOP_END:
        move    a1,x:(r5)       ; the position after the block
        move    a0,x:(r5+1)
        ; ---- D = distance to the window edge the copy moves towards ----
        move    x1,b
        tst     b
        blt     CP_REV
        move    #0,y1
        move    x:(r5+7),b
        sub     a,b
        tfr     b,a
        bra     CP_D
CP_REV:
        move    #>1,y1
        move    x:(r5+5),b
        sub     b,a
CP_D:
        tst     a
        bgt     CP_POS
        ; ---- past the edge: wrap round (FWD, REV), turn round (BI) or end the copy ----
        move    y:(r6+S_LOOP),b
        tst     b
        beq     CP_ONCE
        move    #>3,x0
        cmp     x0,b
        beq     CP_BI
        move    x:(r5+8),x1
        add     x1,a            ; D + window: back within (0, window] ...
        tst     a
        bgt     CP_WRAPPED
        move    x1,a            ; ... else far outside: restart at the far end
CP_WRAPPED:
        move    y1,b
        tst     b
        bne     CP_WREV
        move    x:(r5+7),b
        sub     a,b
        bra     CP_WSTORE
CP_WREV:
        move    x:(r5+5),b
        add     a,b
CP_WSTORE:
        move    b1,x:(r5)
        move    b0,x:(r5+1)
        move    #0,y0
        bra     CP_G
CP_BI:                          ; mirror the overshoot at the edge and reverse the speed
        move    x:(r5+8),x1
        tfr     a,b
        add     x1,b
        tst     b
        bge     CP_BI_OK
        clr     a               ; more than a window outside: turn at the edge
CP_BI_OK:
        move    y1,b
        tst     b
        bne     CP_BREV
        move    x:(r5+7),b
        add     a,b             ; HI + D
        bra     CP_BSTORE
CP_BREV:
        move    x:(r5+5),b
        sub     a,b             ; LO - D
CP_BSTORE:
        move    b1,x:(r5)
        move    b0,x:(r5+1)
        move    x:(r5+2),b
        neg     b
        move    b1,x:(r5+2)
        move    #0,y0
        bra     CP_G
CP_ONCE:
        move    x:(r5+4),b
        tst     b
        beq     CP_ENDED
        clr     b
        move    b,x:(r5+4)
        move    y:(r6+S_LIVE),b
        sub     #1,b
        move    b1,y:(r6+S_LIVE)
CP_ENDED:
        move    #0,y0
        bra     CP_G
CP_POS:
        move    y:(r6+S_TL),x0
        cmp     x0,a
        bge     CP_FULL         ; farther than the taper length: full level
        move    y:(r6+S_TS),x0
        asl     x0,a,b          ; D / taper length
        move    b,y0
        bra     CP_G
CP_FULL:
        move    #>$7fffff,y0
CP_G:
        move    y:(r6+T_G0),x1
        mpy     x1,y0,a
        move    a1,x:(r5+6)     ; gain target at the end of the block
        rts

; One copy's mix: its F samples (from R1 in the temporary X) times a gain ramp,
; added to the sum (the output at full rate, else the coarse sum). In: R5, R1, N2 = F.
COPYMIX:
        move    x:(r5+3),b      ; gain at the start
        move    x:(r5+6),a      ; ... and at the end
        move    a1,x:(r5+3)
        sub     b,a
        move    y:(r6+S_FSH),x0
        asr     x0,a,a
        move    a1,x1           ; step per sample
        move    n2,r0
        lua     (r0)-,n0        ; F-1 passes + tail: no read past TEMP_X (MDS 1.1)
        move    r1,r0
        move    y:(r6+S_SH),a
        tst     a
        bne     CM_COARSE
        move    #>$1f,x0
        movec   x0,m2
        movec   x0,m4
        move    r7,r2
        move    r7,r4
        move    x:(r0)+,x0
        move    y:(r4)+,a
        move    b,y1
        add     x1,b
        dor     n0,CM_END
        mac     x0,y1,a x:(r0)+,x0      b,y1
        add     x1,b    a,y:(r2)+
        move    y:(r4)+,a
CM_END:
        mac     x0,y1,a
        move    a,y:(r2)+
        move    #>$ffffff,x0
        movec   x0,m2
        movec   x0,m4
        rts
CM_COARSE:
        lua     (r6+H_ACC),r2
        lua     (r6+H_ACC),r4
        move    x:(r0)+,x0
        move    y:(r4)+,a
        move    b,y1
        add     x1,b
        dor     n0,CM_END2
        mac     x0,y1,a x:(r0)+,x0      b,y1
        add     x1,b    a,y:(r2)+
        move    y:(r4)+,a
CM_END2:
        mac     x0,y1,a
        move    a,y:(r2)+
        rts

SILENCE:
        clr     a
        move    a,y:(r6+S_ACT)
        rep     #32
        move    a,y:(r7)+       ; every path writes the whole output block
        rts

; R4 = the tables and linear addressing on R0..R5 (the services leave R4 and the M
; registers undefined). Uses X1.
LINEAR:
TABLE_BASE:
        move    #>TABLES,r4
        move    #>$ffffff,x1
        movec   x1,m0
        movec   x1,m1
        movec   x1,m2
        movec   x1,m3
        movec   x1,m4
        movec   x1,m5
        rts

; Y0 = the table entry at offset X0 + a setting: KLOOK takes a raw14 setting in A,
; LOOK a setting or index in A1. R4 = tables. Uses A, R0, N4.
KLOOK:
        asr     #7,a,a
LOOK:
        add     x0,a
        move    a1,n4
        lua     (r4)+n4,r0
        movem   p:(r0),y0
        rts

; ---- cold code: runs once per trigger, after the hot code (instruction cache) ----
INIT:
        movec   #>$ffffff,m6
        clr     a
        move    a,y:(r6+S_ACT)
        move    r1,a            ; a different random sequence on every track
        move    #>SEED0,x0
        add     x0,a
        move    a1,y:(r6+S_SEED)
        rts

TRIG:
        movec   #>$ffffff,m6
        move    y:(r6+P_SMPL),a
        if      BANK_ID<0
        move    #>UW_SLOTS,x0   ; one SMPL list: UW ROM slots, then internal ones
        move    #>1,b
        cmp     x0,a
        blt     TRIG_BANK
        sub     x0,a
        clr     b
        else
        move    #>BANK_ID,b     ; one bank only
        endif
TRIG_BANK:
        move    a1,y:(r6+S_SLOT)
        move    b1,y:(r6+S_BANK)
        move    a1,y0
        move    b1,x0
TRIG_INFO:
        jsr     >$000000        ; kind 5 / SAMPLE_INFO: A1 length, B1 Q16.16 step
        tst     a
        beq     TRIG_EMPTY
        tst     b
        beq     TRIG_EMPTY
        move    b1,y:(r6+S_STEP)
        move    a1,y:(r6+S_LEN)
        move    a1,x0           ; length
        move    y:(r6+P_STRT),y0
        bsr     FRAME_AT
        move    b1,y:(r6+S_LO)  ; start frame
        move    y:(r6+P_END),y0
        bsr     FRAME_AT
        move    b1,y:(r6+S_HI)  ; end frame
        move    y:(r6+S_LO),y1
        clr     a               ; forwards ...
        cmp     y1,b
        bge     TRIG_DIR
        move    b1,y:(r6+S_LO)  ; ... unless END is before STRT: the window is
        move    y1,y:(r6+S_HI)  ; END..STRT, played from its top down
        move    #>1,a
TRIG_DIR:
        move    a1,y:(r6+S_REV)
        move    y:(r6+S_HI),b
        move    y:(r6+S_LO),x0
        sub     x0,b
        move    b1,y:(r6+S_WIN)
        move    #>MIN_WIN,x0
        cmp     x0,b
        blt     TRIG_EMPTY      ; STRT and END too close together
        bsr     LINEAR
        ; ---- taper length 2^(23 - S_TS) frames from the window ----
        move    y:(r6+S_WIN),a
        move    #>19,b
        move    #>18,x1
        move    #>128,x0
        cmp     x0,a
        tfr     x1,b    ifge
        move    #>17,x1
        move    #>256,x0
        cmp     x0,a
        tfr     x1,b    ifge
        move    #>16,x1
        move    #>512,x0
        cmp     x0,a
        tfr     x1,b    ifge
        move    #>15,x1
        move    #>1024,x0
        cmp     x0,a
        tfr     x1,b    ifge
        move    b1,y:(r6+S_TS)
        move    b1,x0
        move    #>23,a
        sub     x0,a
        move    a1,x0
        move    #>1,a
        asl     x0,a,a
        move    a1,y:(r6+S_TL)  ; taper length in frames
        ; ---- three copies and their tier ----
        move    #>NCOPY,a
        move    a1,y:(r6+S_N)
        move    a1,y:(r6+S_LIVE)
        move    #>TB_TIER,x0
        bsr     LOOK            ; Y0 = tier shift
        move    y0,a
        move    a1,y:(r6+S_SH)
        move    a1,x0
        move    #>1,a
        asl     x0,a,a
        move    a1,y:(r6+S_G)   ; copies per SAMPLE_READ
        move    #>5,a
        move    y:(r6+S_SH),x0
        sub     x0,a
        move    a1,y:(r6+S_FSH)
        move    a1,x0
        move    #>1,a
        asl     x0,a,a
        move    a1,y:(r6+S_F)   ; frames per copy
        asr     a
        move    a1,y:(r6+S_HALF)
        move    y:(r6+S_N),a
        move    #>TB_NORM,x0
        bsr     LOOK
        move    y0,y:(r6+T_G0)  ; each copy's level
        ; ---- LOOP (0..3) and the speed sign every copy gets ----
        move    y:(r6+P_LOOP),a ; OPT2: quarters of the knob: OFF FWD REV BI
        asr     #5,a,a
        move    a1,a
        move    a1,y:(r6+S_LOOP)
        move    y:(r6+S_REV),b
        move    #>2,x0
        cmp     x0,a
        bne     TRIG_NN
        move    #>1,x0
        eor     x0,b            ; LOOP REV reverses the copies
TRIG_NN:
        move    b1,y:(r6+T_NEG)
        ; ---- RAND: p = setting / 127 as Q23, window / 5 ----
        move    y:(r6+P_RAND),a
        asr     #7,a,a
        move    #>127,x0
        cmp     x0,a
        tfr     x0,a    ifgt
        move    a1,x0
        move    #>66051,y0      ; 2^23 / 127
        mpy     x0,y0,a
        move    a0,b
        lsr     #1,b
        move    b1,y:(r6+S_P)
        move    y:(r6+S_WIN),x0
        move    #>W20,y0
        mpy     x0,y0,a
        move    a1,y:(r6+T_W5)
        ; with chance p, copy 1 or 2 plays backwards (9: none)
        bsr     RAND
        abs     a
        move    y:(r6+S_P),x0
        clr     b
        cmp     x0,a
        bge     TRIG_RV0
        move    #>1,b
TRIG_RV0:
        move    b1,y:(r6+T_REVI)
        bsr     RAND
        and     #>1,a
        move    a1,x0
        move    y:(r6+T_REVI),b
        move    #>9,a
        tst     b
        beq     TRIG_RV1
        move    x0,a
        add     #1,a
TRIG_RV1:
        move    a1,y:(r6+T_REVI)
        ; ---- the range of the mode ----
        move    y:(r6+P_MODE),a ; OPT2: fifths of the knob: floor(5 v / 128)
        move    a1,x0
        asl     #2,a,a
        add     x0,a
        asr     #7,a,a
        move    a1,a
        move    a1,y:(r6+T_MODE)
        asl     #7,a,a
        move    y:(r6+P_RNGE),b
        asr     #7,b,b
        add     b,a
        move    #>TB_PARAM,x0
        bsr     LOOK
        move    y0,y:(r6+T_RR)
        clr     b
        move    b1,y:(r6+T_ACC) ; running value of HARM, SUBH, EXPO
        move    y:(r6+T_MODE),a
        move    #>2,x0
        cmp     x0,a
        blt     TRIG_ONEOK
        move    #>3,x0
        cmp     x0,a
        bgt     TRIG_ONEOK
        move    #>1,b           ; HARM, SUBH: copy 0 is computed too
TRIG_ONEOK:
        move    b1,y:(r6+T_ZERO)
        ; ---- each copy: speed, window, start position, state ----
        clr     a
        move    a,y:(r6+T_I)
        move    r6,r5
        move    #16,n5
TRIG_COPY:
        move    y:(r6+T_I),a
        tst     a
        bne     TRIG_MR
        move    y:(r6+T_ZERO),a ; copy 0 is the original unless HARM / SUBH
        tst     a
        beq     TRIG_ONE
TRIG_MR:
        bsr     MODE_RATIO
        bra     TRIG_HAVE
TRIG_ONE:
        move    #>UNITY,a
TRIG_HAVE:
        move    a1,y:(r6+T_RAT)
        move    y:(r6+S_LO),b
        move    b1,x:(r5+5)
        move    y:(r6+S_HI),b
        move    b1,x:(r5+7)
        move    y:(r6+T_I),a
        tst     a
        beq     TRIG_NOJIT
        bsr     JITTER          ; copies 1 and 2 only
TRIG_NOJIT:
        move    y:(r6+T_RAT),a
        move    y:(r6+T_NEG),b
        tst     b
        beq     TRIG_N1
        neg     a
TRIG_N1:
        move    y:(r6+T_I),b
        move    y:(r6+T_REVI),x0
        cmp     x0,b
        bne     TRIG_N2
        neg     a
TRIG_N2:
        move    a1,x:(r5+2)
        tst     a
        blt     TRIG_STARTR
        move    x:(r5+5),b
        bra     TRIG_START
TRIG_STARTR:
        move    x:(r5+7),b
        sub     #1,b
TRIG_START:
        move    b1,x:(r5)
        clr     b
        move    b,x:(r5+1)
        move    b,x:(r5+6)
        move    x:(r5+7),b
        move    x:(r5+5),x0
        sub     x0,b
        move    b1,x:(r5+8)
        move    #>1,b
        move    b1,x:(r5+4)
        move    y:(r6+T_G0),b
        move    b1,x:(r5+3)
        lua     (r5)+n5,r5
        move    y:(r6+T_I),a
        add     #1,a
        move    a1,y:(r6+T_I)
        move    y:(r6+S_N),x0
        cmp     x0,a
        blt     TRIG_COPY
        clr     a
        move    a,y:(r6+S_HP)
        move    #>1,a
        move    a1,y:(r6+S_ACT)
        move    a1,y:(r6+S_WARM)
        rts
TRIG_EMPTY:
        clr     a
        move    a,y:(r6+S_ACT)
        rts

; RAND's chance p for copy T_I: a different speed (+-6 % * p), start and end point
; (+-20 % of the window * p). Uses the record at R5 and Y T_RAT.
JITTER:
        bsr     RAND
        abs     a
        move    y:(r6+S_P),x0
        cmp     x0,a
        bge     JIT_RET         ; |u| >= p: this copy stays as it is
        bsr     RAND            ; speed * (1 + u * p * 0.06)
        move    a1,x1
        move    y:(r6+S_P),y0
        mpy     x1,y0,a
        move    a1,x1
        move    #>K06,y0
        mpy     x1,y0,a
        move    a1,x1
        move    y:(r6+T_RAT),y0
        mpy     x1,y0,a
        move    a1,x0
        move    y:(r6+T_RAT),a
        add     x0,a
        move    a1,y:(r6+T_RAT)
        bsr     RAND            ; start: lo + u * p * window / 5, not below 0
        move    a1,x1
        move    y:(r6+S_P),y0
        mpy     x1,y0,a
        move    a1,x1
        move    y:(r6+T_W5),y0
        mpy     x1,y0,a
        move    a1,x0
        move    y:(r6+S_LO),a
        add     x0,a
        clr     b
        cmp     b,a
        tfr     b,a     iflt
        move    a1,x:(r5+5)
        bsr     RAND            ; end: hi + u * p * window / 5, not past the sample
        move    a1,x1
        move    y:(r6+S_P),y0
        mpy     x1,y0,a
        move    a1,x1
        move    y:(r6+T_W5),y0
        mpy     x1,y0,a
        move    a1,x0
        move    y:(r6+S_HI),a
        add     x0,a
        move    y:(r6+S_LEN),x0
        cmp     x0,a
        tfr     x0,a    ifgt
        move    a1,x:(r5+7)
        move    x:(r5+7),a      ; at least MIN_WIN apart, else the original window
        move    x:(r5+5),x0
        sub     x0,a
        move    #>MIN_WIN,x0
        cmp     x0,a
        bge     JIT_RET
        move    y:(r6+S_LO),a
        move    a1,x:(r5+5)
        move    y:(r6+S_HI),a
        move    a1,x:(r5+7)
JIT_RET:
        rts

; A1 = the speed ratio (Q19) of copy T_I for the mode, the range T_RR and the
; running value T_ACC.
MODE_RATIO:
        move    y:(r6+T_MODE),a
        move    #>2,x0
        cmp     x0,a
        blt     MR_DEV
        beq     MR_HARM
        move    #>3,x0
        cmp     x0,a
        beq     MR_SUBH
        ; EXPO: pitch i * s
        move    y:(r6+T_RR),x0
        move    y:(r6+T_ACC),a
        add     x0,a
        move    a1,y:(r6+T_ACC)
        bra     EXP2
MR_DEV:                         ; DEV1, DEV2: 1 + u * w, u random -1..1
        bsr     RAND
        move    a1,x1
        move    y:(r6+T_RR),y0
        mpy     x1,y0,a         ; u * w / 8 as Q23
        asr     a
        move    #>UNITY,x0
        add     x0,a            ; Q19
        tfr     a,b
        abs     b
        move    #>MIN_SPEED,x0
        cmp     x0,b
        bge     MR_RET          ; never slower than 1/32 either way
        tst     a
        blt     MR_NEGMIN
        move    x0,a
        rts
MR_NEGMIN:
        clr     a
        sub     x0,a
MR_RET:
        rts
MR_HARM:                        ; M * (i + 1)
        move    y:(r6+T_RR),a   ; M / 8
        asr     a
        move    a1,x0           ; M, Q19
        move    y:(r6+T_ACC),a
        add     x0,a
        move    #>$7fffff,x0
        cmp     x0,a
        tfr     x0,a    ifgt
        move    a1,y:(r6+T_ACC)
        rts
MR_SUBH:                        ; -1 / (|M| * (i + 1))
        move    y:(r6+T_RR),a   ; |M| / 8
        asr     a
        move    a1,x0
        move    y:(r6+T_ACC),a
        add     x0,a
        move    #>$7fffff,x0
        cmp     x0,a
        tfr     x0,a    ifgt
        move    a1,y:(r6+T_ACC)
        move    #>$008001,x0    ; at most speed 16
        cmp     x0,a
        tfr     x0,a    iflt
        move    a1,x0
        move    #>$008000,a
        bsr     DIVQ            ; Y0 = 2^15 * 2^23 / den = 1 / (|M| * (i + 1)) in Q19
        move    y0,a
        neg     a
        rts

; A1 = 2^(A1 / 256 / 12) as Q19, A1 in 1/256 semitones, by linear interpolation
; between the semitones of table EXP2. Uses B, R0, N4, X0, X1, Y0, Y1.
EXP2:
        move    #>-18432,x0     ; EXP2_LO * 256
        cmp     x0,a
        tfr     x0,a    iflt
        move    #>12287,x0      ; 48 * 256 - 1
        cmp     x0,a
        tfr     x0,a    ifgt
        tfr     a,b
        and     #>$ff,a
        lsl     #15,a
        move    a1,y0           ; the fraction of a semitone, Q23
        asr     #8,b,b          ; whole semitones
        move    #>72,x0
        add     x0,b
        move    #>TB_EXP2,x0
        add     x0,b
        move    b1,n4
        lua     (r4)+n4,r0
        movem   p:(r0)+,x0
        movem   p:(r0),x1
        move    x1,b
        sub     x0,b
        move    b1,y1
        mpy     y0,y1,b
        add     x0,b
        move    b1,a
        rts

; A1 = next random value (signed Q23) from the seed in Y:
; seed * $19660D + $6EF35F mod 2^24.
RAND:
        move    y:(r6+S_SEED),x1
        move    #>$19660d,y0
        mpy     x1,y0,a
        move    #>$6ef35f,y1
        asr     a
        move    a0,a
        add     y1,a
        move    a1,y:(r6+S_SEED)
        move    a1,a            ; A as the 24-bit value (the sum may have carried into A2)
        rts

; Y0 = A1 / X0 as a Q23 fraction, for 0 <= A1 < X0.
DIVQ:
        add     #0,a            ; clears C (CCR writes are forbidden in MDS 1.1)
        rep     #24
        div     x0,a
        move    a0,y0
        rts

; B1 = floor(length X0 * fraction Y0), or the whole length at setting 127. Keeps X0.
FRAME_AT:
        mpy     x0,y0,b
        move    b1,b
        move    #>$7f0000,y1
        move    y0,a
        cmp     y1,a
        tfr     x0,b    ifge
        rts

        include 'tables.inc'
        endsec

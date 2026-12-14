; ram_input.inc (OPT prototype, 2026-12-12): the INPT source of the RAM machines.
; The machine defines P_INPT (INPT, index 0..127) and S_IP (a state word: the
; input ring position, 0..255; in Y, or in X when the machine defines IP_IN_X),
; and includes this file once. It calls:
;   IN_INIT   in INIT: keeps the input ring's position
;   IN_TICK   first thing in every RENDER: the position moves on 64 words
;   CAPTURE   with R1 = the ring address to write: 32 mono frames of the source
; INPT, 9 equal zones of the knob (zone = floor(9 v / 128)):
;   0 ALL  main output + inputs A and B: (L + R + A + B) / 2
;   1 MAIN main output (L + R) / 2 (as RAM-R records it)
;   2 INAB inputs (A + B) / 2     3 IN-A input A     4 IN-B input B
;   5 NFX1 the track before (T-1)   6 NFX2 T-1 + T-2
;   7 NFX3 T-1 + T-2 + T-3          8 NFX4 T-1 + ... + T-4
; Sums are full scale each, clipped when written (as the main mix would be).
; The machine needs NEIGHBOUR set and imports MAIN_POS (kind 1, symbol 5),
; MAIN_RING (kind 1, symbol 4), IN_RING and IN_RING0 (kind 1, symbol 2) and
; IN_POS (kind 1, symbol 3). CAPTURE uses every register but R1, R6, R7 and
; leaves M4 = $FF (the machine resets it, e.g. with its table base routine).

IN_INIT:
IN_POS:
        move    x:>$000000,a    ; kind 1, symbol 3: where the input ring is now
IN_RING0:
        move    #>$000000,x0    ; kind 1, symbol 2: the ring's first word
        sub     x0,a
        and     #>$ff,a
        if      @DEF(IP_IN_X)
        move    a1,x:(r6+S_IP)
        else
        move    a1,y:(r6+S_IP)
        endif
        rts

IN_TICK:
        if      @DEF(IP_IN_X)
        move    x:(r6+S_IP),a
        else
        move    y:(r6+S_IP),a
        endif
        move    #>64,x0
        add     x0,a
        and     #>$ff,a
        if      @DEF(IP_IN_X)
        move    a1,x:(r6+S_IP)
        else
        move    a1,y:(r6+S_IP)
        endif
        rts

; R5 = this block's 32 main-output pairs. Uses A, X0.
CP_MAINPTR:
MAIN_POS:
        move    x:>$000000,a    ; kind 1 / main-output position: this block's 32 pairs
MAIN_RING:
        move    #>$000000,x0    ; kind 1 / the 256-word main-output ring
        sub     x0,a            ; the block's offset in the ring (as MAIN REC)
        and     #>$ff,a
        add     x0,a
        move    a1,r5
        rts

; A1 = the INPT zone, floor(9 v / 128), A0 = 0. Uses X0.
IN_ZONE:
        move    y:(r6+P_INPT),a
        move    a1,x0
        asl     #3,a,a
        add     x0,a
        asr     #7,a,a
        move    a1,a
        rts

CAPTURE:
        bsr     IN_ZONE
        cmp     #1,a
        beq     CP_MAIN
        cmp     #4,a
        bgt     CP_NFX
        ; ---- the inputs: 32 A,B pairs from 96 words before the position the
        ; block started with (IN_TICK has moved it on 64 already) ----
        if      @DEF(IP_IN_X)
        move    x:(r6+S_IP),b
        else
        move    y:(r6+S_IP),b
        endif
        move    #>160,x0
        sub     x0,b
        and     #>$ff,b
IN_RING:
        move    #>$000000,x0    ; kind 1, symbol 2
        add     x0,b
        move    b1,r4
        movec   #>$ff,m4
        tst     a
        bne     CP_IN
        bsr     CP_MAINPTR      ; ALL
        dor     #32,CP_ALL_END
        move    x:(r5)+,a
        move    x:(r5)+,x0
        add     x0,a    x:(r4)+,x1
        add     x1,a    x:(r4)+,x0
        add     x0,a
        asr     a
        move    a,y:(r1)+
CP_ALL_END:
        rts
CP_IN:
        cmp     #3,a
        beq     CP_INA
        bgt     CP_INB
        dor     #32,CP_INAB_END ; INAB
        move    x:(r4)+,a
        move    x:(r4)+,x0
        add     x0,a
        asr     a
        move    a,y:(r1)+
CP_INAB_END:
        rts
CP_INB:
        move    (r4)+           ; B: the second word of each pair
CP_INA:
        move    #2,n4
        dor     #32,CP_INA_END
        move    x:(r4)+n4,x0
        move    x0,y:(r1)+
CP_INA_END:
        rts
CP_MAIN:
        bsr     CP_MAINPTR
        dor     #16,CP_MAIN_END ; two frames an iteration
        move    x:(r5)+,a       ; (left + right) / 2
        move    x:(r5)+,x0
        add     x0,a    x:(r5)+,b
        move    x:(r5)+,x0
        asr     a
        add     x0,b
        asr     b       a,y:(r1)+
        move    b,y:(r1)+
CP_MAIN_END:
        rts
CP_NFX:
        move    y:$7f0,r5       ; this track's neighbour descriptor
        nop
        nop
        move    y:(r5+1),r0     ; T-1
        move    y:(r5+2),r2     ; T-2
        move    y:(r5+3),r3     ; T-3
        move    y:(r5),r5       ; T-4: still in this track's output buffer
        cmp     #6,a
        blt     CP_NFX1
        beq     CP_NFX2
        cmp     #8,a
        blt     CP_NFX3
        dor     #32,CP_NFX4_END
        move    y:(r0)+,a
        move    y:(r2)+,x0
        add     x0,a    y:(r3)+,x1
        add     x1,a    y:(r5)+,x0
        add     x0,a
        move    a,y:(r1)+
CP_NFX4_END:
        rts
CP_NFX3:
        dor     #32,CP_NFX3_END
        move    y:(r0)+,a
        move    y:(r2)+,x0
        add     x0,a    y:(r3)+,x1
        add     x1,a
        move    a,y:(r1)+
CP_NFX3_END:
        rts
CP_NFX2:
        dor     #32,CP_NFX2_END
        move    y:(r0)+,a
        move    y:(r2)+,x0
        add     x0,a
        move    a,y:(r1)+
CP_NFX2_END:
        rts
CP_NFX1:
        dor     #32,CP_NFX1_END
        move    y:(r0)+,x0
        move    x0,y:(r1)+
CP_NFX1_END:
        rts

; Y, roots and D may already be on the screen. The tail is only
; borrowed if no line written by a preceding card reaches this area.
riDefinite = 88
riInside = 90
riVia = lcd+410
riBackup = lcd+412
; The 204-byte transfer is split between unused DAG scratch and the
; last 108 output bytes. This leaves room for a previous long derivative.
riTransfer = endout-108
#ifdef RI_ENABLED
riTail = rrWork+880
#else
riTail = sFence-204
#endif
riPoly = riTail
riLength = riPoly+64
riRemainders = riLength+1
riQuartic = riTail+203
riQuadCount = riTail+202
riRational = 84
riBuildBank = 83
riClassic = 85
riRestore:
    ld a,(riVia)
    cp riInside
    jr nz,riOrdinary
    ld a,(pMark)
    ld (tCount),a
    ld a,22
    jr riNext
riOrdinary:
    cp riDefinite
    jp z,dfUncertain
    cp riRational
    ld a,26
    jr nz,riNext
    ld hl,riBackup
    ld de,lcd+300
    ld bc,36
    ldir
    ld a,riClassic
riNext:
    ld (nextBank),a
    jp doneEngine

#include "definite.inc"

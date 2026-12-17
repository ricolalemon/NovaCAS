#include "shared.inc"
.org mathSlot
    jp qMain
    jp q4Factor
qMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(special)
    cp 85
    jr nz,qNormal
    ld a,9
    ld (special),a
    ld hl,qOld
    call card
    jp doneEngine
qNormal:
    cp 65
    jr nz,qSelect
    xor a
    ld (special),a
    jp detailsStart
qSelect:
    cp 12
    jp nc,q4Run
    cp 6
    jr nz,qNotSqrt
    ld ix,poly
    call degree
    cp 1
    jp nz,qConstant
    jp functionCards
qNotSqrt:
    cp 9
    jp nz,functionCards
    jp qRun
#include "qfunc.inc"
#include "rational.inc"
#include "primitive.inc"
#include "exact.inc"
#include "details.inc"

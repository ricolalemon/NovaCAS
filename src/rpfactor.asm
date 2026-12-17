; Rational partial fractions. Remove one *entire* pole at a time.
; If D=(X-u)^m E, the top residue is c=N(u)/E(u). Subtract cE
; from N, divide the difference exactly by X-u, and continue at
; order m-1. Thus repeated factors do not require a matrix inverse.
#include "shared.inc"
#include "opstate.inc"
#include "rpstate.inc"
#include "rfstate.inc"
.org fullSlot
    jp rfMain
rfMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,endout
    ld (outptr),hl
    xor a
    ld (rfCount),a
    ld (rfIncomplete),a
    ld (rfZero),a
    ld (rfQuadratics),a
    ld hl,rfCompute
    call protect
    jp nc,doneEngine
    push hl
    call clearRows
    pop hl
    call puts
    call newline
    jp doneEngine
#include "rfcore.inc"
#include "rpbase.inc"
#include "rpops.inc"
#include "fractions.inc"

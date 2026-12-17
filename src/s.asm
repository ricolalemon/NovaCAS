#include "shared.inc"
.org mathSlot
    jp sMain
    jp sFunction
    jp sDivide
sMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(special)
    cp 11
    jp z,sRun
    call vSimplify
#include "multi.inc"
#include "series.inc"
#include "simplify.inc"

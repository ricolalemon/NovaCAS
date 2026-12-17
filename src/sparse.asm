; Exact sparse polynomial arithmetic. Input and guard DAGs stay on
; the LCD, the work vectors occupy scratch after this executable
; overlay. The saved program image restores that region on return.
#include "shared.inc"
#include "spstate.inc"
#include "opstate.inc"
spWork = qFence-1008
spCeil = qFence
.org mathSlot
    jp spMain
spMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,endout
    ld (outptr),hl
    ld hl,0
    ld (spRest),hl
    ld (spGuards),hl
    ld (attempt),hl
    ld (firsterr),hl
    ld a,(varFlags)
    ld (spFlags),a
    ld a,(tRoot)
    ld (spSource),a
    ld hl,spEvaluate
    call protect
    ld a,(special)
    jr c,spRejected
    cp sqSparseBank
    jr nz,spRegular
    ld hl,(spRest)
    ld a,(spGuards)
    or h
    or l
    jr nz,spRetry
    ld a,sqPolyBank
    jr spShow
spRejected:
    cp sqSparseBank
    jp nz,parseError
spRetry:
    ld a,sqOtherBank
    jr spShow
spRegular:
    ld a,(point)
    ld (spMode),a
    cp 4
    jr nz,spPage
    ld hl,(spRest)
    ld a,h
    or l
    jr nz,spPage
    ld a,spFactorBank
    jr spShow
spPage:
    ld a,spViewBank
spShow:
    ld (nextBank),a
    jp doneEngine
spEvaluate:
    ld ix,spWork
    ld hl,spCeil-spStep
    ld (spStop),hl
    ld a,(spSource)
    call spNode
    push ix
    pop hl
    ld de,spWork
    or a
    sbc hl,de
    ld (spSize),hl
    ld de,(spRest)
    add hl,de
    ld de,601
    or a
    sbc hl,de
    jp nc,spSpace
    ld hl,(spRest)
    ld de,result
    add hl,de
    ex de,hl
    ld hl,spWork
    ld bc,(spSize)
    jp spCopy
#include "spnode.inc"
; Nonconstant denominators are always retained as domain guards.
spOver:
    ld a,d
    ld (spSn),a
    ld hl,(spR)
    ld de,(spE)
    or a
    sbc hl,de
    jp z,badDiv
    ld hl,(spR)
    ld a,(hl)
    inc hl
    or (hl)
    inc hl
    or (hl)
    jr z,spDivStart
    ld a,(spGuards)
    cp 16
    jp nc,spSpace
    ld e,a
    inc a
    ld (spGuards),a
    ld hl,spList
    ld d,0
    add hl,de
    ld (hl),c
spDivStart:
    ld a,c
    ld (spH),a
    ; The current root is the only operation allowed to leave
    ; a nonzero remainder in the display area.
    call spDivide
    ld hl,(spRest)
    ld a,h
    or l
    ret z
    ld a,(spSn)
    ld hl,spSource
    cp (hl)
    jp nz,syntaxError
    ld a,(spH)
    ld (spDivisor),a
    ret
#include "spops.inc"
#include "fractions.inc"

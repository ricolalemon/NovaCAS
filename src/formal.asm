; Truncated rational jets in Q[T]/T^(n+1). All operands, including
; intermediate quotients, keep independent reduced denominators. When
; the point or a coefficient leaves this field/size, restart from the
; unmodified syntax DAG using the symbolic derivative overlay.
#include "shared.inc"
#include "hdstate.inc"
#define INVERTER 1
wRhs = base+44
hfTop = base+28
hfSpan = base+30
hfA = base+32
hfB = base+34
hfC = base+36
hfD = base+38
hfTerm = lcd+316
hfDepth = lcd+317
hfLift = lcd+318
hfK = base+47
hfOp = base+52
hfN = base+53
hfJ = base+54
hfPoint = lcd+288
hfAcc = lcd+292
hfRatio = lcd+296
hfE = lcd+300
hfPowerN = lcd+304
hfBoth = lcd+306
hfWork = lcd+308
hfSource = lcd+310
hfStep = lcd+312
hfPhase = lcd+313
hfOdd = lcd+314
hfFound = lcd+315
hfTopLimit = sFence
.org fullSlot
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,endout
    ld (outptr),hl
    ld hl,hfRun
    call protect
    jr nc,hfSuccess
    ld de,errRange
    or a
    sbc hl,de
    jr nz,hfFallback
    ld a,(hfLift)
    or a
    jr z,hfFallback
    ld hl,(hfA)
    ld de,lcd
    ld bc,(hfSpan)
    ldir
    ld hl,(hfB)
    ld de,lcd+132
    ld bc,(hfSpan)
    ldir
    ld a,(hdOrder)
    ld (base+28),a
    ld a,(hdMode)
    ld (base+29),a
    ld a,97
    jr hfNext
hfFallback:
    ld a,hdCalcBank
    jr hfNext
hfSuccess:
    ld a,(hdMode)
    cp 1
    jr z,hfSample
    ld a,4
    ld (hdMode),a
    ld hl,hfFloor
    ld de,hdTerms
    ld bc,(hfSpan)
    ldir
    ld a,hdViewBank
hfNext:
    ld (nextBank),a
    jp doneEngine
hfSample:
    ld a,(hdOrder)
    ld (base+32),a
    ld hl,hfFloor
    call hfGet
    ld (base+28),hl
    ld (base+30),de
    ld a,hdLongBank
    jr hfNext
hfRun:
    xor a
    ld (hfDepth),a
    ld (hfLift),a
    ld a,4
    ld (wRhs),a
    ld a,(kAt)
    call wEval
    jp c,tNo
    ld (hfPoint),hl
    ld (hfPoint+2),de
    ld a,(hdOrder)
    inc a
    add a,a
    add a,a
    ld (hfSpan),a
    xor a
    ld (hfSpan+1),a
    ld hl,hfFloor
    ld (hfTop),hl
    ld a,(tRoot)
hfNode:
    call tSafe
    call tGet
    jr nz,hfNonliteral
    push bc
    call hfFresh
    ld (hfA),hl
    pop bc
    ld h,b
    ld l,c
    ld de,1
    xor a
    jp hfPutA
hfNonliteral:
    cp 'X'
    jr nz,hfSubtree
    call hfFresh
    ld (hfA),hl
    ld hl,(hfPoint)
    ld de,(hfPoint+2)
    xor a
    call hfPutA
    ld hl,1
    ld de,1
    ld a,1
    jp hfPutA
hfSubtree:
    ld hl,hfDepth
    inc (hl)
    ld hl,(hfTop)
    push hl
    push af
    push bc
    ld a,b
    call hfNode
    pop bc
    pop af
    push af
    cp '^'
    jr z,hfExponent
    cp '+'
    jr z,hfSecond
    cp '-'
    jr z,hfSecond
    cp '*'
    jr z,hfSecond
    cp '/'
    jr z,hfSecond
    jr hfReserve
hfExponent:
    ld a,c
    call wEval
    jp c,tNo
    ld (hfE),hl
    ld (hfE+2),de
hfReserve:
    call hfFresh
    jr hfReady
hfSecond:
    ld a,c
    call hfNode
hfReady:
    call hfFresh
    ld (hfC),hl
    call hfFresh
    ld (hfD),hl
    pop af
    pop hl
    ld (hfOp),a
    ld (hfA),hl
    ld de,(hfSpan)
    add hl,de
    ld (hfB),hl
    push hl
    or a
    sbc hl,de
    push hl
    ld hl,hfDepth
    dec (hl)
    call hfApply
    pop de
    ld bc,(hfSpan)
    ldir
    pop hl
    ld (hfTop),hl
    ret
hfApply:
    cp '+'
    jp z,hfAddSub
    cp '-'
    jp z,hfAddSub
    cp '*'
    jp z,hfConvolve
    cp '/'
    jp z,hfDivide
    cp 7
    jp z,hfInvert
    cp '^'
    jp z,hfPower
    jp hfAnalytic
; Reserve an operand only if its complete range fits. A zero has the
; canonical pair 0/1 even before a coefficient is explicitly assigned.
hfFresh:
    ld hl,(hfTop)
    ld de,(hfSpan)
    add hl,de
    ld de,hfTopLimit
    or a
    sbc hl,de
    jp nc,tNo
    add hl,de
    ld de,(hfTop)
    ld (hfTop),hl
    ex de,hl
hfBlank:
    push hl
    ld a,(hdOrder)
    inc a
    ld b,a
hfZero:
    ld (hl),0
    inc hl
    ld (hl),0
    inc hl
    ld (hl),1
    inc hl
    ld (hl),0
    inc hl
    djnz hfZero
    pop hl
    ret
hfGetA:
    ld hl,(hfA)
    jr hfGet
hfGetB:
    ld hl,(hfB)
    jr hfGet
hfGetC:
    ld hl,(hfC)
hfGet:
    add a,a
    add a,a
    ld e,a
    ld d,0
    add hl,de
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld h,b
    ld l,c
    ld a,h
    or l
    ret
hfPutA:
    ld bc,(hfA)
    jr hfPut
hfPutB:
    ld bc,(hfB)
    jr hfPut
hfPutC:
    ld bc,(hfC)
hfPut:
    push hl
    push de
    add a,a
    add a,a
    ld l,a
    ld h,0
    add hl,bc
    pop de
    pop bc
    ld (hl),c
    inc hl
    ld (hl),b
    inc hl
    ld (hl),e
    inc hl
    ld (hl),d
    ret
hfNextN:
    ld hl,hfN
    ld a,(hdOrder)
    cp (hl)
    ret z
    inc (hl)
    ld a,(hl)
    or a
    ret
hfAddSub:
    xor a
hfPlus:
    ld (hfN),a
    call hfGetA
    call fKeep
    ld a,(hfN)
    call hfGetB
    ld a,(hfOp)
    cp '-'
    call z,negative
    call fPlus
    ld a,(hfN)
    call hfPutC
    call hfNextN
    jr nz,hfPlus
    ld hl,(hfC)
    ret
hfConvolve:
    xor a
    ld (hfBoth),a
    jr hfSum
hfInvert:
    call hfSwitch
    ld hl,(hfA)
    ld (hl),1
hfDivide:
    ld a,(hfDepth)
    or a
    jr nz,hfNotRoot
    ld a,1
    ld (hfLift),a
hfNotRoot:
    ld a,1
    ld (hfBoth),a
    xor a
    call hfGetB
    jp z,badDiv
hfSum:
    ld a,(hfBoth)
    ld (hfStep),a
    xor a
    ld (hfN),a
hfOuter:
    ld a,(hfBoth)
    or a
    ld hl,0
    ld de,1
    jr z,hfZeroAcc
    ld a,(hfN)
    call hfGetA
hfZeroAcc:
    call hfStoreSum
    ld a,(hfStep)
    ld (hfJ),a
hfInner:
    ld a,(hfN)
    ld hl,hfJ
    sub (hl)
    jr c,hfEndSum
    ld b,a
    ld a,(hfBoth)
    or a
    ld a,b
    jr nz,hfQuotient
    call hfGetA
    jr hfHere
hfQuotient:
    call hfGetC
hfHere:
    jr z,hfSkip
    call fKeep
    ld a,(hfJ)
    call hfGetB
    jr z,hfSkip
    call fTimes
    ld a,(hfBoth)
    or a
    call nz,negative
    call fKeep
    call hfRecallSum
    call fPlus
    call hfStoreSum
hfSkip:
    ld hl,hfJ
    inc (hl)
    jr hfInner
hfEndSum:
    call hfRecallSum
    ld a,(hfBoth)
    or a
    jr z,hfCommit
    call fKeep
    xor a
    call hfGetB
    call hfRecip
    call fTimes
hfCommit:
    ld a,(hfN)
    call hfPutC
    call hfNextN
    jr nz,hfOuter
    ld hl,(hfC)
    ret
hfStoreSum:
    ld (hfAcc),hl
    ld (hfAcc+2),de
    ret
hfRecallSum:
    ld hl,(hfAcc)
    ld de,(hfAcc+2)
    ret
hfRecip:
    ld a,h
    or l
    jp z,badDiv
    bit 7,h
    jr z,hfSwapND
    call negative
    ex de,hl
    call negative
    ex de,hl
hfSwapND:
    ex de,hl
    ret
hfSwitch:
    ld hl,(hfA)
    ld de,(hfB)
    ld (hfA),de
    ld (hfB),hl
    ret
#include "hfseries.inc"
#include "eval.inc"
hfFloor:

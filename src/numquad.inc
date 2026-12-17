; Finite real quadrature with nested 7- and 15-point estimates.
; On each half, parameterize distance from the near endpoint by
; t^2. The factor t removes integrable inverse square-root spikes.
; A dyadic cursor stores the subdivision tree without recursion.
iqCursor = base+55
iqHalf = base+57
iqAddr = base+59
iqPairs = base+61
iqPanels = base+62
iqMain:
    ld hl,nrX
    ld de,nrL
    call fpCopy
    ld hl,nrR
    call fpLoad
    ld hl,nrL
    call fpLoadB
    call fpSub
    ld de,nrLast
    call fpStore
    call fpHalf
    ld de,nrAux
    call fpStore
    call fpClear
    ld de,nrArea
    call fpStore
    ld de,nrScale
    call fpStore
    xor a
    ld (iqPanels),a
    ld (nrSide),a
    ld a,(nrLast+6)
    or a
    jp z,iqFinish
iqSideStart:
    ld hl,0
    ld (iqCursor),hl
    ld hl,8192
    ld (iqHalf),hl
iqPanel:
    ld hl,nrSteps
    inc (hl)
    ld a,(hl)
    cp 49
    jp nc,iqUncertain
    ld hl,(iqHalf)
    call fpInt
    ld de,-14
    call fmScale
    ld de,nrFR
    call fpStore
    ld hl,(iqHalf)
    ld de,(iqCursor)
    add hl,de
    call fpInt
    ld de,-14
    call fmScale
    ld de,nrFL
    call fpStore
    call fpClear
    ld de,nrT
    call fpStore
    ld de,nrP
    call fpStore
    ld hl,iqCoeffs
    ld (iqAddr),hl
    ld a,8
    ld (iqPairs),a
iqPair:
    ld hl,(iqAddr)
    call fpLoad
    ld (iqAddr),hl
    ld hl,nrFR
    call fpLoadB
    call fpMul
    ld de,nrS
    call fpStore
    ld hl,nrFL
    call fpLoadB
    call fpAdd
    call iqEvaluate
    ld a,(iqPairs)
    dec a
    jr z,iqCenter
    ld de,nrV
    call fpStore
    ld hl,nrFL
    call fpLoad
    ld hl,nrS
    call fpLoadB
    call fpSub
    call iqEvaluate
    ld hl,nrV
    call fpLoadB
    call fpAdd
iqCenter:
    ld de,nrD
    call fpStore
    ld hl,nrP
    call iqAccumulate
    ld hl,nrD
    call fpLoad
    ld hl,nrT
    call iqAccumulate
    ld hl,iqPairs
    dec (hl)
    jr nz,iqPair
    ld hl,nrP
    call fpLoad
    ld hl,nrT
    call fpLoadB
    call fpSub
    ld hl,nrFR
    call fpLoadB
    call fpMul
    call fpAbs
    ld de,nrV
    call fpStore
    ld hl,nrP
    call fpLoad
    ld hl,nrFR
    call fpLoadB
    call fpMul
    ld a,(fpAE)
    cp 124
    jr nc,iqRelative
    ld a,124
iqRelative:
    sub 33
    ld hl,nrV+6
    cp (hl)
    jr nc,iqAccept
    ld hl,(iqHalf)
    srl h
    rr l
    ld (iqHalf),hl
    jp nc,iqPanel
iqUncertain:
    ld a,nrUncertain
    ld (nrStatus),a
    ret
iqAccept:
    ld hl,iqPanels
    inc (hl)
    ld hl,nrArea
    call fpLoadB
    call fpAdd
    ld de,nrArea
    call fpStore
    ld hl,nrScale
    call fpLoad
    ld hl,nrV
    call fpLoadB
    call fpAdd
    ld de,nrScale
    call fpStore
    ld hl,(iqHalf)
    add hl,hl
    ld de,(iqCursor)
    add hl,de
    ld (iqCursor),hl
    bit 6,h
    jr nz,iqHalfDone
    ; The lowest set bit of the cursor is the largest aligned span.
    ld d,h
    ld e,l
    call negative
    ld a,h
    and d
    ld h,a
    ld a,l
    and e
    ld l,a
    srl h
    rr l
    ld (iqHalf),hl
    jp iqPanel
iqHalfDone:
    ld hl,nrSide
    inc (hl)
    ld a,(hl)
    cp 2
    jr z,iqFinish
    ld hl,nrAux+7
    ld a,(hl)
    xor 128
    ld (hl),a
    jp iqSideStart
iqFinish:
    ld hl,nrArea
    call fpLoad
    ld hl,nrLast
    call fpLoadB
    call fpMul
    ld de,nrY
    call fpStore
    ld hl,nrScale
    call fpLoad
    ld hl,nrLast
    call fpLoadB
    call fpMul
    call fpAbs
    ld de,nrD
    jp fpStore
iqAccumulate:
    push hl
    ld hl,(iqAddr)
    call fpLoadB
    ld (iqAddr),hl
    call fpMul
    pop hl
    push hl
    call fpLoadB
    call fpAdd
    pop de
    jp fpStore
iqEvaluate:
    call fpPush
    call fpSquare
    ld hl,nrAux
    call fpLoadB
    call fpMul
    ld a,(nrSide)
    or a
    ld hl,nrL
    jr z,iqAdd
    ld hl,nrR
iqAdd:
    call fpLoadB
    call fpAdd
    ld de,nrX
    call fpStore
    call nrFunction
    call fpPop
    jp fpMul
#include "kronrod.inc"

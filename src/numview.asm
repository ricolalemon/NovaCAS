; Copy numerical results out of the renderer's text buffer.
#include "shared.inc"
#include "realstate.inc"
#include "numstate.inc"
.org mathSlot
    jp nvMain
#include "fp.inc"
#include "fpprint.inc"
nvMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,result
    ld de,lcd
    ld bc,136
    ldir
    call clearRows
    ld hl,nvPrint
    call protect
    jp nc,doneEngine
    call clearRows
    ld hl,nvRange
    jp nvSingle
nvPrint:
    ld a,(nrTask)
    cp 255
    jp z,nvBad
    cp 1
    jp z,nvRoot
    cp 2
    jp z,nvIntegral
    ld a,'X'
    call tag
    ld a,(nrHaveX)
    or a
    jr nz,nvHave
    ld a,'?'
    call put
    jr nvNext
nvHave:
    ld hl,lcd
    call fyLoad
nvNext:
    call newline
    ld a,'Y'
    call tag
    ld a,(nrStatus)
    or a
    jp nz,nvError
    ld hl,lcd+8
    call nvApprox
    ld a,'D'
    call tag
    ld a,(nrSlope)
    or a
    jr nz,nvSlope
    ld hl,nvMissing
    jp nvSingle
nvSlope:
    ld hl,lcd+16
    call nvApprox
    ld a,(nrLine)
    or a
    ret z
    ld a,'T'
    call tag
    ld a,'%'
    call put
    ld a,(lcd+22)
    or a
    jr z,nvIntercept
    ld hl,lcd+16
    call fyLoad
    ld a,'*'
    call put
    call symbolX
    ld a,(lcd+30)
    or a
    jp z,newline
    ld a,(lcd+31)
    or a
    call z,plusSign
nvIntercept:
    ld hl,lcd+24
    call fyLoad
    jp newline
nvBad:
    ld hl,nvBadText
    jp nvSingle
nvRoot:
    ld hl,nvRootTag
    call puts
    ld a,(nrStatus)
    or a
    jr nz,nvError
    ld hl,lcd
    call nvApprox
    ld hl,nvResidual
    call puts
    ld hl,lcd+8
    call nvApprox
    ld hl,nvIter
    call puts
    ld a,(nrSteps)
    ld l,a
    ld h,0
    call number
    jp newline
nvApprox:
    ld a,'%'
    call put
    call fyLoad
    jp newline
nvError:
    dec a
    add a,a
    ld e,a
    ld d,0
    ld hl,nvMessages
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
nvSingle:
    call puts
    jp newline
nvMessages: .dw errDiv,nvRange,unknown,nvBracket,nvNoRoot,nvBadText
nvRange: .db "NUMERIC RANGE",0
nvBracket: .db "NO SIGN CHANGE",0
nvNoRoot: .db "UNCONFIRMED",0
nvMissing: .db "NO SLOPE",0
nvRootTag: .db "ROOT=",0
nvIter: .db "STEPS=",0
nvResidual: .db "RESID=",0
nvBadText: .db "USE F OR F:X OR F:L:H",0

nvIntegral:
    ld hl,nvIntTag
    call puts
    ld a,(nrStatus)
    or a
    jp nz,nvError
    ld hl,lcd+8
    call nvApprox
    ld hl,nvEstimate
    call puts
    ld hl,lcd+16
    call nvApprox
    ld hl,nvCalls
    call puts
    ld a,(nrSteps)
    ld l,a
    ld h,0
    ld de,15
    call mul16
    call number
    jp newline
nvIntTag: .db "INT=",0
nvEstimate: .db "EST=",0
nvCalls: .db "SAMPLES=",0

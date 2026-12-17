; Isolate one exponential, power or logarithm. Everything else must
; be certified rational affine. Do not infer the slope by sampling.
#include "shared.inc"
#define NEW_INTEGRAL 1
.org mathSlot
    jp lwMain
    jp tNo
    jp tNo
#include "recipes.inc"
#include "polyvec.inc"
#include "lambert.inc"
lwMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(tMark)
    ld (tCount),a
    ld hl,lwStart
    call protect
    jr nc,lwSend
    ld hl,unknown
    call puts
    jp lwResume
lwSend:
    ld a,38
    ld (nextBank),a
    jp doneEngine
lwStart:
    ld a,4
    ld (wRhs),a
    xor a
    ld (lwFactor),a
    ld (lwTarget),a
    ld (lwSelf),a
    ld (lwBase),a
    ld (lwNegative),a
    inc a
    ld (lwT),a
    ld (lwR),a
    ld a,(tRoot)
lwIsolate:
    call tSafe
    call tGet
    cp 5
    jp z,lwExp
    cp 4
    jp z,lwLog
    cp '^'
    jp z,lwPow
    cp '+'
    jr z,lwWhich
    cp '-'
    jr z,lwWhich
    cp '*'
    jr z,lwWhich
    cp '/'
    jp nz,tNo
lwWhich:
    push af
    push bc
    ld a,b
    call lwHas
    pop bc
    or a
    jr nz,lwLeft
    ld a,b
    ld b,c
    ld c,a
    xor a
lwLeft:
    ld (lwPath),a
    ld a,b
    ld (lwSpecial),a
    pop af
    cp '*'
    jr z,lwTimes
    cp '/'
    jr z,lwDivide
    cp '+'
    ld a,(lwTarget)
    ld b,a
    ld a,'-'
    jr z,lwAdjust
    ld a,(lwPath)
    or a
    ld a,'+'
    jr nz,lwAdjust
    ld a,c
    ld c,b
    ld b,a
    ld a,'-'
lwAdjust:
    call tMake
    ld (lwTarget),a
lwNext:
    ld a,(lwSpecial)
    jr lwIsolate
lwTimes:
    push bc
    ld a,c
    call pvParse
    call pvDegree
    pop bc
    or a
    jr z,lwDivideBy
    cp 1
    jp nz,tNo
    ld a,(lwFactor)
    or a
    jp nz,tNo
    ld a,c
    ld (lwFactor),a
    ; No distribution across a sum: the remaining node must be atomic.
    ld a,b
    call tGet
    cp 5
    jp z,lwExp
    cp 4
    jp z,lwLog
    cp '^'
    jp z,lwPow
    jp tNo
lwDivideBy:
    ld a,(pvA)
    ld c,a
    ld a,(lwTarget)
    ld b,a
    ld a,'/'
    jr lwAdjust
lwDivide:
    ld a,(lwPath)
    or a
    jr z,lwInvert
    ld a,c
    call pNumber
    or a
    jp z,tNo
    ld c,a
    ld a,(lwTarget)
    ld b,a
    ld a,'*'
    jr lwAdjust
lwInvert:
    push bc
    ld a,b
    call tGet
    pop bc
    cp 5
    jp nz,tNo
    ld a,(lwTarget)
    push bc
    call pNumber
    pop bc
    or a
    jp z,tNo
    ld b,c
    ld c,a
    ld a,'/'
    jr lwAdjust

; Carry no assumptions across visits: pvParse subsequently proves
; that the side moved to the target is affine or an exact constant.
lwHas:
    call tSafe
    call tGet
    ret z
    cp 'X'
    jr z,lwAbsent
    cp '^'
    jr z,lwPresent
    cp 9
    jr c,lwPresent
    push bc
    ld a,b
    call lwHas
    pop bc
    or a
    ret nz
    ld a,c
    jr lwHas
lwPresent:
    xor a
    inc a
    ret
lwAbsent:
    xor a
    ret
lwAffine:
    call pvParse
    call pvDegree
    cp 1
    jp nz,tNo
    ret
lwReadU:
    ld (lwU),a
    call lwAffine
    ld a,(pvA)
    ld (pD),a
    ld a,(pvA+1)
    ld (lwC),a
    ret
lwReadV:
    ld (lwV),a
    call lwAffine
    ld a,(pvA)
    ld (pB),a
    ld a,(pvA+1)
    ld (pA),a
    ret
lwLog:
    ld a,b
    call lwReadU
    ld a,(lwFactor)
    or a
    jr nz,lwUlog
    ld a,(lwTarget)
    call lwReadV
    jp lwPlain
lwUlog:
    call lwReadV
    call lwProportion
    ld a,(lwTarget)
    call pNumber
    ld (lwR),a
    jp lwTree
lwPow:
    push bc
    ld a,b
    call pvParse
    call pvDegree
    pop bc
    or a
    jr z,lwBaseCase
    cp 1
    jp nz,tNo
    ld a,(lwFactor)
    or a
    jp nz,tNo
    push bc
    ld a,b
    call lwReadU
    pop bc
    ld a,c
    call lwReadV
    call lwProportion
    ld a,(lwTarget)
    call lwLogBase
    jp lwTree
lwBaseCase:
    push bc
    ld a,(pvA)
    call lwLogBase
    pop bc
    ld b,c
lwExp:
    ld a,b
    call lwReadV
    ld a,(lwFactor)
    or a
    jr z,lwSimple
    call lwReadU
    ld a,(lwTarget)
    call pNumber
    ld (lwR),a
    ld hl,lwPos
    call pRun
    ld (lwLambda),a
    ld hl,lwPosS
    jr lwOffset
lwSimple:
    ld a,(lwTarget)
    call lwReadU
lwPlain:
    ld hl,lwNeg
    call pRun
    ld (lwLambda),a
    ld hl,lwNegS
lwOffset:
    call pRun
    ld (lwS),a
    jr lwTree
lwPos: .db "AC/~",0
lwPosS: .db "ED*B-~",0
lwNeg: .db "0A-C/~",0
lwNegS: .db "BED*+~",0

; For U^(kU) = r or kU ln(U) = r the transformed unknown is ln(U).
; Require V=kU as a rational polynomial identity, not just equal slopes.
lwProportion:
    ld hl,lwIdent
    call pRun
    or a
    jp nz,tNo
    ld hl,lwInverse
    call pRun
    ld (lwLambda),a
    xor a
    ld (lwS),a
    inc a
    ld (lwSelf),a
    ret
lwIdent: .db "AD*BC*-~",0
lwInverse: .db "CA/~",0
lwLogBase:
    call pNumber
    or a
    jp z,tNo
    cp 1
    jp z,tNo
    ld (lwBase),a
    call wEval
    bit 7,h
    jp nz,tNo
    or a
    sbc hl,de
    jr nc,lwMakeLn
    ld a,$80
    ld (lwNegative),a
lwMakeLn:
    ld a,(lwBase)
    ld b,a
    ld c,0
    ld a,4
    call tMake
    ld (lwT),a
    ret
lwTree:
    ld hl,lwCoeff
    call pRun
    ld (lwQ),a
    ld hl,lwMultiplier
    call pRun
    ld (lwMult),a
    ld hl,lwArgument
    call pRun
    ld (lwArg),a
    ret
lwCoeff: .db "ER*~",0
lwMultiplier: .db "ET*",0
lwArgument: .db "QT*ST*",5,"*",0

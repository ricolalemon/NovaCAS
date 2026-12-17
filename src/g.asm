; Recursive symbolic integration. All recipes build ordinary DAG
; expressions. Each rule verifies its shape and slope before use.
#include "shared.inc"
.org mathSlot
    jp gMain
    jp tInt
    jp gExtra
#include "change.inc"
#include "retry.inc"
#include "dfrequest.inc"
#include "int.inc"
#include "parts.inc"
#include "simplify.inc"

; Accept only certified nonzero numeric slopes. A signed literal or
; a quotient of such literals is as safe as a positive integer.
gSlope:
    push bc
    ld a,b
    call tDiff
    or a
    jp z,tNo
    push af
    call tGet
    jr z,gSlopeOK
    cp '/'
    jr nz,gMaybeNeg
    push bc
    ld a,b
    call gSigned
    pop bc
    ld a,c
    call gSigned
    jr gSlopeOK
gMaybeNeg:
    call gNegative
gSlopeOK:
    pop af
    pop bc
    ret
gSigned:
    or a
    jp z,tNo
    call tGet
    ret z
gNegative:
    cp '-'
    jp nz,tNo
    inc b
    dec b
    jp nz,tNo
    ld a,c
    call tGet
    jp nz,tNo
    ret
gDivide:
    push hl
    call gSlope
    pop hl
    push af
    call tRun
    pop bc
    ld c,b
    ld b,a
    ld a,'/'
    jp tMake

; Handle powers and nested elementary functions.
gUnary:
    push af
    ld a,b
    push bc
    call tGet
    cp '^'
    jr z,gNestedPow
    cp 5
    jr z,gExp
    cp '/'
    jp z,gOfRatio
    pop bc
    pop af
    ld hl,gLinearTable
    ld d,a
gMatch:
    ld a,(hl)
    inc hl
    or a
    jp z,tNo
    cp d
    jp z,gDivide
gSkip:
    ld a,(hl)
    inc hl
    or a
    jr nz,gSkip
    jr gMatch
gLinearTable:
    .db 1,"ku",2,"-",0,2,"u",1,0,3,"ku",2,8,"-",0
    .db 4,"uu",4,"l-*",0,5,"u",5,0,6,"mu*u",6,"*n/",0,7,"u",8,0,0
gExp:
    pop de
    pop af
    ld hl,gRootExp
    cp 6
    jp z,gDivide
    cp 7
    jp nz,tNo
    ld hl,gInvExp
    jp gDivide
gRootExp: .db "mu",5,6,"*",0
gInvExp: .db "ku",5,7,"-",0
gNestedPow:
    pop de
    pop af
    cp 4
    jr z,gLogPower
    cp 7
    jr z,gInvPower
    cp 6
    jp nz,tNo
    ld hl,gRootPow
    push bc
    push hl
    ld a,c
    call tGet
    pop hl
    jr z,gRootP
    call gNegative
    ld a,b
    or a
    jr nz,gRootP
    ld a,c
    cp 2
    jr nz,gRootP
    ld hl,gRootMinus2
gRootP:
    pop bc
    jp gDivide
gLogPower:
    ld a,b
    cp 4
    jr nz,gLogNormal
    ld a,c
    cp 4
    ld hl,gXX
    jp z,tRun
gLogNormal:
    push bc
    ld a,c
    call gSigned
    pop bc
    ld hl,gLogP
    jp gDivide
gLogP: .db "uuv^",4,"v-*",0
gXX: .db "om^o",4,"m/lmm*/-*",0
gRootPow: .db "mu*uv^",6,"*vm+/",0
gRootMinus2: .db "uuv^",6,"*u",8,"*",0
gInvPower:
    ld a,c
    push bc
    call tGet
    pop bc
    jr z,gInverse
    push bc
    ld a,c
    call tGet
    call gNegative
    ld a,0
    call tConst
    pop bc
    ld c,a
    ld hl,gPositive
    jp gDivide
gInverse:
    ld a,c
    cp 1
    ld hl,gMinusOne
    jp z,gDivide
    ld hl,gInvP
    jp gDivide
gMinusOne: .db "u",8,0
gInvP: .db "kluh^h*/-",0
gPositive: .db "up^p/",0
gPower:
    ld a,c
    push bc
    call tGet
    jr z,gPlus
    call gNegative
    call tConst
    pop bc
    ld c,a
    jr gInverse
gPlus:
    pop bc
    ld a,c
    cp 2
    jr nz,gPowerGeneral
    push bc
    ld a,b
    call tGet
    cp 1
    ld hl,gSin2
    jr z,gDouble
    cp 2
    ld hl,gCos2
    jr z,gDouble
    pop bc
gPowerGeneral:
    ld hl,gPositive
    jp gDivide
gDouble:
    pop de
    jp gDivide
gSin2: .db "uu",1,"u",2,"*-m/",0
gCos2: .db "uu",1,"u",2,"*+m/",0
; u=X, v=X+k. Preserve the input domain throughout.
gOfRatio:
    pop de
    pop af
    push af
    call gXRatio
    pop af
    ld hl,gLnRatio
    cp 4
    jp z,tRun
    cp 7
    jp nz,tNo
    ld hl,gInvRatio
    jp tRun
gXRatio:
    ld a,b
    cp 4
    jp nz,tNo
    push bc
    ld a,c
    call tGet
    cp '+'
    jp nz,tNo
    ld a,b
    cp 4
    jp nz,tNo
    ld a,c
    call gSigned
    pop bc
    ret
gLnRatio: .db "uu",8,"*vv",8,"*-",0
gInvRatio: .db "uvu-u",8,"*+",0
gRatio:
    push bc
    ld a,b
    call tGet
    jr nz,gOriginalRatio
    pop bc
    push bc
    ld a,c
    call tGet
    cp '^'
    jr nz,gOriginalRatio
    call gInvPower
    pop bc
    ld c,a
    ld a,'*'
    call tMake
    scf
    ret
gOriginalRatio:
    pop bc
    ld a,b
    cp 1
    jp z,gArc
    cp 4
    jr nz,gTryLn
    push bc
    ld a,c
    call tGet
    pop bc
    cp '+'
    jr nz,gMiss
    call gXRatio
    ld hl,gPlainRatio
    jr gHit
gTryLn:
    push bc
    ld a,c
    call tGet
    cp 5
    jr nz,gJustLn
    ld c,b
    ld b,0
    ld a,'-'
    call tMake
    ld b,a
    ld c,0
    ld a,5
    call tMake
    pop bc
    ld c,a
    jp gMixed
gJustLn:
    pop bc
    ld a,b
    push bc
    call tGet
    pop de
    cp 4
    jr nz,gMiss
    ld a,b
    cp e
    jr nz,gMiss
    ld hl,gLnOver
    call gDivide
    scf
    ret
gHit:
    call tRun
    scf
    ret
gMiss:
    or a
    ret
gPlainRatio: .db "uvu-v",8,"*-",0
gLnOver: .db "u",4,"m^m/",0
gMix:
    push bc
    call gMixed
    pop bc
    ret c
    jp gLogProduct

; exp(u) times sin(v) or cos(v) for constant nonzero slopes. The
; quotient form is handled by negating the exponent before entry.
gMixed:
    push bc
    ld a,b
    call tGet
    cp 5
    jr nz,gOtherSide
    ld a,b
    pop bc
    ld b,a
    jr gCheckWave
gOtherSide:
    pop bc
    ld a,b
    ld b,c
    ld c,a
    push bc
    ld a,b
    call tGet
    cp 5
    jr nz,gNoWave
    ld a,b
    pop bc
    ld b,a
gCheckWave:
    push bc
    ld a,c
    call tGet
    cp 5
    jp z,gBothExp
    cp 1
    jr z,gWave
    cp 2
    jr nz,gNoWave
gWave:
    ld hl,gWaveS
    cp 1
    jr z,gWaveOK
    ld hl,gWaveC
gWaveOK:
    pop de
    ld c,b
    ld b,d
    push hl
    call gSlope
    ld a,b
    ld b,c
    ld c,a
    call gSlope
    ld a,b
    ld b,c
    ld c,a
    pop hl
    jp gHit
gNoWave:
    pop bc
    or a
    ret
gWaveS: .db "u",5,"dv",1,"*ev",2,"*-*dm^em^+/",0
gWaveC: .db "u",5,"dv",2,"*ev",1,"*+*dm^em^+/",0

; X^n ln(X) via integration by parts, or u' ln(u), u' sqrt(u).
gLogProduct:
    push bc
    ld a,c
    call tGet
    cp 4
    jr z,gLogFactor
    pop bc
    ld a,b
    ld b,c
    ld c,a
    push bc
    ld a,c
    call tGet
    cp 4
    jr nz,gNoWave
gLogFactor:
    pop de
    push de
    push bc
    ld a,b
    call tDiff
    pop bc
    pop de
    cp d
    ld hl,gLogSub
    jp z,gHit
    ld a,b
    cp 4
    jp nz,gMiss
    ld a,d
    call tGet
    cp '^'
    jp nz,gMiss
    ld a,b
    cp 4
    jp nz,gMiss
    ld hl,gXPLog
    jp gHit
gLogSub: .db "uu",4,"l-*",0
gXPLog: .db "up^p/u",4,"lp/-*",0

; Hermite reduction of P(X) * exp(Q(X)), degree(P)<=7 and Q' = A X+B.
; Starting at the top coefficient, solve R' + Q'R = P - K exactly.
; The residual K is zero for linear Q. For a quadratic only one
; Gaussian integral remains, including the offset from completing a square.
#include "shared.inc"
#include "change.inc"
#define NEW_INTEGRAL 1
.org mathSlot
    jp mmMain
    jp tNo
    jp tNo
#include "recipes.inc"
#define FORMAL_MOMENT 1
#include "polyvec.inc"
#include "late.inc"
#include "definite.inc"
mmC = pSlots+2
mmI = pSlots+8
mmK = pSlots+9
mmPi = pSlots+10
mmPos = pSlots+11
mmScale = pSlots+12
mmShift = pSlots+13
mmZ = pSlots+14
mmResult = pSlots+15
mmGrowth = pSlots+16
mmN = pSlots+17
mmQ = pSlots+18
mmP = pSlots+19
mmSign = pSlots+20
mmInf = pSlots+21
mmMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(special)
    cp 36
    jr z,mmFirst
    cp 35
    jr z,mmImproper
    call lateEnter
    ld hl,mmGo
    call protect
    jp nc,lateSuccess
    ld a,82
    jp lateNext
mmFirst:
    ld a,4
    ld (wRhs),a
    ld hl,mmGo
    call protect
    jp nc,lateSuccess
    ld a,(pMark)
    ld (tCount),a
    ld a,24
    jp lateNext
mmImproper:
    ld a,(tMark)
    ld (tCount),a
    ld a,4
    ld (wRhs),a
    ld a,(dfRaw)
    ld (uExpr),a
    ld hl,mmGo
    call protect
    ld b,a
    ld a,88
    jp c,dfNext
    ld a,b
    ld (uSum),a
    ld a,dfEndpointBank
    jp dfNext

mmGo:
    xor a
    ld (mmQ),a
    ld (mmSign),a
    ld (mmGrowth),a
    ld (mmScale),a
    ld (mmInf),a
    inc a
    ld (mmP),a
    ld a,(uExpr)
    call mmRead
    ld a,(mmQ)
    or a
    jp z,tNo
    ld b,a
    ld c,0
    ld a,5
    call tMake
    ld (pD),a
    ld a,(mmQ)
    call pvParse
    call pvDegree
    cp 3
    jp nc,tNo
    or a
    jp z,tNo
    ld a,(pvA)
    ld (mmC),a
    ld a,(pvA+1)
    ld (pB),a
    ld a,(pvA+2)
    ld b,a
    ld c,2
    ld a,'*'
    call pvBinary
    ld (pA),a
    ld a,(mmP)
    call pvParse
    call pvDegree
    ld (mmN),a
    xor a
    ld (pE),a
    ld (pF),a
    ld (pG),a
    ld (mmK),a
    ld a,(special)
    cp 35
    call z,mmTestInf
    ld a,(mmN)
    cp 255
    jr nz,mmStep
    xor a
    ret
mmStep:
    ld a,(mmN)
    ld hl,pvA
    call pvIndex
    ld a,(hl)
    ld (mmI),a
    ld a,(mmN)
    inc a
    ld c,a
    ld b,0
    call tConst
    ld (pH),a
    ld a,(pA)
    or a
    ld hl,mmLinear
    jr z,mmCoef
    ld a,(mmN)
    or a
    jr z,mmLast
    ld hl,mmQuadratic
mmCoef:
    call pRun
    ld b,a
    ld a,(pF)
    ld (pG),a
    ld a,b
    ld (pF),a
    ld hl,mmHorner
    call pRun
    ld (pE),a
    ld hl,mmN
    dec (hl)
    jp p,mmStep
    jr mmCompose
mmLast:
    ld hl,mmRemainder
    call pRun
    ld (mmK),a
mmCompose:
    ld hl,mmProduct
    call pRun
    ld (mmResult),a
    ld hl,mmK
    ld a,(hl)
    or a
    call nz,mmGaussian
    ld a,(mmInf)
    or a
    call nz,mmEndpoints
    ld a,(mmResult)
    ret
mmLinear: .db "IHF*-~B/~",0
mmQuadratic: .db "IBF*-HG*-~A/~",0
mmRemainder: .db "IBF*-G-~",0
mmHorner: .db "E4*F+",0
mmProduct: .db "ED*",0

mmGaussian:
    ld a,'n'
    ld bc,0
    call tIntern
    ld (mmPi),a
    ld hl,mmCenter
    call pRun
    ld (mmShift),a
    ld a,(pA)
    call wEval
    bit 7,h
    ld hl,mmReal
    ld a,'l'
    jr nz,mmGaussSign
    ld hl,mmImag
    ld a,'m'
mmGaussSign:
    push af
    call pRun
    ld (mmPos),a
    ld hl,mmGaussFactor
    call pRun
    ld (mmScale),a
    ld hl,mmGaussArg
    call pRun
    ld b,a
    ld c,0
    pop af
    call tIntern
    ld (mmZ),a
    ld hl,mmFinish
    call pRun
    ld (mmResult),a
    ret
mmCenter: .db "BA/~",0
mmReal: .db "0A-2/~",6,0
mmImag: .db "A2/~",6,0
mmGaussFactor: .db "JCBN*2/-~",5,"*K",6,"*2L*/",0
mmGaussArg: .db "L4N+*",0
mmFinish: .db "PMO*+",0

; Do not assign a finite value by cancellation between divergent tails.
mmTestInf:
    ld a,(dfLoTag)
    cp 2
    ld a,0
    jr nz,mmHigh
    inc a
mmHigh:
    ld b,a
    ld a,(dfHiTag)
    cp 2
    jr nz,mmMask
    set 1,b
mmMask:
    ld a,b
    or a
    jp z,tNo
    ld (mmInf),a
    ld (dfPolicy),a
    ld a,(mmN)
    cp 255
    ret z
    ld a,(pA)
    or a
    jr z,mmExponential
    call wEval
    bit 7,h
    ret nz
    jp dfDiverges
mmExponential:
    ld a,(pB)
    call wEval
    ld a,h
    ld (mmGrowth),a
    ld a,(mmInf)
    bit 0,a
    ld hl,(dfLoN)
    call nz,mmDecay
    ld a,(mmInf)
    bit 1,a
    ld hl,(dfHiN)
    ret z
mmDecay:
    ld a,(mmGrowth)
    xor h
    ret m
    jp dfDiverges
mmEndpoints:
    bit 0,a
    jr z,mmEndHi
    ld hl,(dfLoN)
    call mmLimit
    ld (dfAtLo),a
mmEndHi:
    ld a,(mmInf)
    bit 1,a
    ret z
    ld hl,(dfHiN)
    call mmLimit
    ld (dfAtHi),a
    ret
mmLimit:
    bit 7,h
    ld a,(mmScale)
    ret z
    ld c,a
    ld b,0
    ld a,'-'
    jp tMake

; Flatten products and quotients. Only actual exponential factors
; enter Q. A variable denominator left in P is rejected by pvParse.
mmRead:
    call tSafe
    push af
    call tGet
    cp 5
    jr z,mmEx
    cp '*'
    jr z,mmPair
    cp '/'
    jr z,mmDivide
    cp 7
    jr z,mmRecip
    pop bc
    ld c,b
    ld a,(mmP)
    ld b,a
    ld a,(mmSign)
    or a
    ld a,'*'
    jr z,mmAppend
    ld a,'/'
mmAppend:
    call tMake
    ld (mmP),a
    ret
mmEx:
    pop af
    ld c,b
    ld a,(mmQ)
    ld b,a
    ld a,(mmSign)
    or a
    ld a,'+'
    jr z,mmAdd
    ld a,'-'
mmAdd:
    call tMake
    ld (mmQ),a
    ret
mmPair:
    pop af
    push bc
    ld a,b
    call mmRead
    pop bc
    ld a,c
    jp mmRead
mmDivide:
    push bc
    ld a,b
    call mmRead
    pop bc
    ld b,c
mmRecip:
    pop af
    call mmFlip
    ld a,b
    call mmRead
mmFlip:
    ld a,(mmSign)
    xor 1
    ld (mmSign),a
    ret

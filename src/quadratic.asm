; Structural substitution for the inverse chain. A successful trial
; proves P(U)=target over exact rationals. Every other occurrence of X
; must lie inside the same U. A sign and the discriminant condition are
; handed back to w.asm, which may continue through more inverse layers.
#include "shared.inc"
#include "inverse.inc"
#define NEW_INTEGRAL 1
#define PV_VARIABLE 1
.org mathSlot
    jp qaMain
    jp tNo
    jp tNo
qaExpr = lcd+312
qaCore = lcd+313
qaTop = lcd+314
qaTarget = lcd+315
qaCenter = lcd+316
qaWidth = lcd+317
qaA = lcd+318
qaB = lcd+319
qaM = lcd+320
qaH = lcd+321
qaK = lcd+322
qaTag = lcd+323
qaInner = lcd+324
qaRational = lcd+325
qaRadius = lcd+326
qaBinding = lcd+327
qaMultiple = lcd+328
qaVector = lcd+376
qaMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,qaGet
    call protect
    jp c,qaFail
    ld a,4
qaNext:
    ld (qaCore),a
    ld hl,qaExpr
    cp (hl)
    jr z,qaAdvance
    ld a,(qaTop)
    ld (tCount),a
    ld hl,qaTrial
    call protect
    jr nc,qaDone
qaAdvance:
    ld a,(qaCore)
    inc a
    ld hl,tMark
    cp (hl)
    jr c,qaNext
qaFail:
    ld a,37
    jr qaSend
qaDone:
    ld (wRhs),a
    ld a,(qaCore)
    ld (wNode),a
    ld a,(qaWidth)
    ld (wA),a
    ld a,51
qaSend:
    ld (nextBank),a
    jp doneEngine
qaGet:
    ld a,(wRhs)
    ld (qaTarget),a
    ld a,4
    ld (wRhs),a
    ld a,(wNode)
    ld b,a
    ld a,(wOther)
    ld c,a
    ld a,(wSide)
    cp '^'
    jp z,tNo
    call tIntern
    ld (qaExpr),a
    ld a,(tCount)
    ld (qaTop),a
    ret
qaTrial:
    ld a,255
    ld (wTwin),a
    xor a
    ld (qaRational),a
    ld (wVerified),a
    ld a,(qaCore)
    ld (qaBinding),a
    call tGet
    jp z,tNo
    ld (qaTag),a
    ld a,b
    ld (qaInner),a
    ld a,(qaExpr)
    call pvParse
    call pvDegree
    or a
    jp z,tNo
    jp m,tNo
    ld (qaH),a
    cp 3
    jr c,qaSimple
    ; Only exponents 0, m and 2m may occur after the substitution.
    ld b,a
    srl a
    jr nc,qaSetM
    ld a,b
qaSetM:
    ld (qaM),a
    ld c,a
    ld hl,pvA+1
    ld a,1
qaCheck:
    cp b
    jr z,qaPattern
    cp c
    jr z,qaSkip
    ld d,(hl)
    inc d
    dec d
    jp nz,tNo
qaSkip:
    inc hl
    inc a
    jr qaCheck
qaPattern:
    ld a,(qaCore)
    ld b,a
    push bc
    ld b,0
    call tConst
    pop bc
    ld c,a
    ld a,'^'
    call tMake
    ld hl,qaExpr
    cp (hl)
    jp z,tNo
    ld (qaK),a
    ld a,(qaM)
    ld hl,pvA
    call pvIndex
    ld a,(hl)
    ld (qaB),a
    ld a,(qaM)
    ld hl,qaH
    cp (hl)
    ld a,0
    jr z,qaReady
    ld a,(qaH)
    ld hl,pvA
    call pvIndex
    ld a,(hl)
    jr qaReady
qaSimple:
    ld a,(qaCore)
    ld (qaK),a
    ld a,(pvA+1)
    ld (qaB),a
    ld a,(pvA+2)
qaReady:
    ld (qaA),a
    xor a
    ld (qaWidth),a
    ld a,(qaTarget)
    ld b,a
    ld a,(pvA)
    ld c,a
    ld a,'-'
    call qaFold
    ld b,a
    ld a,(qaA)
    or a
    jr nz,qaQuadratic
    ld a,(qaB)
    ld c,a
    ld a,'/'
    call qaFold
    jp qaSuccess
qaQuadratic:
    ; Solve by completing the square: center=-b/(2a),
    ; width^2=center^2 + (target-c)/a.
    ld c,a
    ld a,'/'
    call qaFold
    push af
    ld a,(qaA)
    ld c,a
    ld b,2
    ld a,'*'
    call pvBinary
    push af
    ld a,(qaB)
    call mkNegate
    pop bc
    ld c,b
    ld b,a
    ld a,'/'
    call pvBinary
    ld (qaCenter),a
    ld b,a
    ld c,a
    ld a,'*'
    call pvBinary
    pop bc
    ld c,a
    ld a,'+'
    call qaFold
    ld (qaWidth),a
    or a
    jr z,qaDouble
    call qaRoot
    ld (qaRadius),a
    ld a,(qaRational)
    cp 2
    jp z,qaIrrational
    or a
    jr z,qaSigned
    ld a,(qaK)
    call qaOneChain
    jr nz,qaSigned
    call qaPair
    jr qaSuccess
qaSigned:
    ld a,(qaRadius)
    push af
    ld a,(wSign)
    cp 'W'
    jp nc,tNo
    ld bc,0
    call tIntern
    ld b,a
    pop de
    ld c,d
    ld a,'*'
    call tMake
    ld c,a
    ld a,(qaCenter)
    ld b,a
    ld a,'+'
    call tMake
    ld hl,wSign
    inc (hl)
    jr qaSuccess
qaDouble:
    ld a,(qaCenter)
qaSuccess:
    ld hl,qaK
    ld b,(hl)
    ld hl,qaCore
    ld (hl),b
    ret
qaFold:
    call tMake
    jp wFold

qaRoot:
    push af
    call wEval
    jr c,qaSymbolic
    bit 7,h
    jr nz,qaSymbolic
    ld a,2
    ld (qaRational),a
    push de
    call qaSquare
    pop de
    jr nz,qaSymbolic
    push hl
    ex de,hl
    call qaSquare
    ex de,hl
    pop hl
    jr nz,qaSymbolic
    pop bc
    ld a,1
    ld (qaRational),a
    jp mkRational
qaSymbolic:
    pop af
    jp mkRoot
qaSquare:
    ; splitSquare uses wCount, wDepth, wSide and wOther as scratch.
    ld de,(rad)
    push de
    ld de,(outside)
    push de
    call splitSquare
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    ld hl,(outside)
    pop de
    ld (outside),de
    pop de
    ld (rad),de
    ret

; exp(k*u) is the kth power of exp(u) for integer k. Only match a
; literal coefficient and a shared argument; never compare samples.
qaExpPower:
    ld a,(qaTag)
    cp 5
    jp nz,tNo
    ld a,(qaBinding)
    cp 4
    jp z,tNo
    ld a,b
    push af
    call tGet
    cp '*'
    jp nz,qaProportion
    ld a,(qaInner)
    cp c
    jr z,qaCoeff
    cp b
    jp nz,qaProportion
    ld b,c
qaCoeff:
    ld a,b
    call tGet
    jp nz,qaProportion
    pop de
qaBounded:
    ld a,b
    or a
    jp nz,tNo
    ld a,c
    cp 8
    jp nc,tNo
    push af
    call pvEmpty
    pop af
    ld hl,pvA
    call pvIndex
    ld (hl),1
    ret
pNumber:
    push af
    call wEval
    jp c,tNo
    pop af
    jp wFold
#include "eval.inc"
#include "polyvec.inc"
#include "construct.inc"

; Use two concrete right-hand sides when the radical is rational and
; inversion cannot branch into another simultaneous substitution.
qaPair:
    ld a,'+'
    call qaCombine
    ld (wTwin),a
    ld a,'-'
qaCombine:
    ld hl,qaCenter
    ld b,(hl)
    ld hl,qaRadius
    ld c,(hl)
    jp qaFold
qaOneChain:
    call tSafe
    cp 4
    ret z
    call tGet
    cp 8
    jr nc,qaMaybeLinear
    or a
    jr z,qaNotChain
    ld a,b
    jr qaOneChain
qaMaybeLinear:
    cp '+'
    jr z,qaScalar
    cp '-'
    jr z,qaScalar
    cp '*'
    jr z,qaScalar
    cp '/'
    jr nz,qaNotChain
qaScalar:
    push bc
    ld a,b
    call qaLiteral
    pop bc
    ld a,c
    jr z,qaOneChain
    push bc
    ld a,c
    call qaLiteral
    pop bc
    ld a,b
    jr z,qaOneChain
qaNotChain:
    or 1
    ret

; Also recognize exp(P)=exp(Q)^k by proving P=kQ coefficient by
; coefficient, including the intercept. No endpoint fitting.
qaProportion:
    ld a,4
    ld (qaBinding),a
    ld a,(qaInner)
    call pvParse
    call pvDegree
    or a
    jp z,tNo
    jp m,tNo
    ld hl,pvA
    ld de,qaVector
    call pvCopy
    pop af
    call pvParse
    xor a
    ld (qaMultiple),a
    ld ix,pvA
    ld a,8
qaRatio:
    push af
    ld b,(ix)
    ld c,(ix+38)
    ld a,b
    or c
    jr z,qaNextRatio
    inc b
    dec b
    jp z,tNo
    inc c
    dec c
    jp z,tNo
    ld a,'/'
    call pvBinary
    ld hl,qaMultiple
    ld b,(hl)
    inc b
    dec b
    jr z,qaFirstRatio
    cp b
    jp nz,tNo
qaFirstRatio:
    ld (hl),a
qaNextRatio:
    inc ix
    pop af
    dec a
    jr nz,qaRatio
    ld a,(qaCore)
    ld (qaBinding),a
    ld a,(qaMultiple)
    call tGet
    jp nz,tNo
    jp qaBounded

; For rational center and irrational radius, compare the two roots
; to real range boundaries without ever approximating a square root.
qaIrrational:
    ld a,(qaK)
    call tGet
    cp 1
    jr z,qaTrig
    cp 2
    jr z,qaTrig
    cp 5
    jr z,qaPositive
    cp 6
    jp nz,qaSigned
qaPositive:
    ld hl,0
    call qaLess
    ld b,a
    ld a,2
    jr qaRange
qaTrig:
    ld hl,-1
    call qaLess
    push af
    ld hl,1
    call qaLess
    pop bc
qaRange:
    sub b
    jr z,qaEmpty
    ld hl,wVerified
    ld (hl),1
    dec a
    jp nz,qaSigned
    inc b
    dec b
    ld a,'-'
    jr z,qaOne
    ld a,'+'
qaOne:
    call qaCombine
    jp qaSuccess
qaEmpty:
    ld a,1
    call mkNegate
    ld (qaWidth),a
    xor a
    jp qaSuccess
; Number of roots strictly below HL. Equality cannot occur because
; qaRoot has already excluded a rational radius.
qaLess:
    push hl
    ld a,(qaCenter)
    call wEval
    jp c,tNo
    call fKeep
    pop hl
    ld de,1
    call fMinus
    ld a,h
    push af
    call fKeep
    call fTimes
    push hl
    push de
    ld a,(qaWidth)
    call wEval
    jp c,tNo
    call fKeep
    pop de
    pop hl
    call fMinus
    pop bc
    bit 7,h
    ld a,1
    ret z
    xor a
    bit 7,b
    ret z
    ld a,2
    ret

qaLiteral:
    call tGet
    ret z
    cp '-'
    ret nz
    ld a,b
    or a
    ret nz
    ld a,c
    jp tGet

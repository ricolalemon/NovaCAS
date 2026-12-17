; Additional analytic rules on the same DAG. All transformations are
; conditioned on exact slopes, never numeric curve fitting.
#include "shared.inc"
#include "change.inc"
#define NEW_INTEGRAL 1
.org mathSlot
    jp fMain
    jp tNo
    jp tNo
#include "recipes.inc"
fKind = pSlots+29
fN = pSlots+13
fL = pSlots+11
fJ = pSlots+9
fW = pSlots+22
fM = pSlots+12
fMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,4
    ld (wRhs),a
    ld hl,fTry
    call protect
    jr c,fMiss
    ld (pResult),a
    ld a,5
    ld (uState),a
    ld a,23
    jr fLeave
fMiss:
    ld a,(pMark)
    ld (tCount),a
    ld a,(uVar)
    or a
    jr z,fResume
    ld a,(uExpr)
    call tGet
    cp '/'
    jr z,fRational
    cp 7
    jr z,fRational
    cp '^'
    jr nz,fResume
fRational:
    ld hl,fMayRational
    ld a,(uExpr)
    call protect
    jr c,fResume
    ld a,90
    jr fLeave
fResume:
    ld a,22
fLeave:
    ld (nextBank),a
    jp doneEngine
fTry:
    xor a
    ld (fKind),a
    ld a,(uExpr)
    call tGet
    cp '^'
    jp z,fPower
    cp '*'
    jp z,fPair
    cp '/'
    jp z,fOver
    cp 4
    jr z,fUnary
    cp 6
    jr z,fUnary
    cp 7
    jp nz,tNo
fUnary:
    ld (fKind),a
    ld a,b
    call tGet
    cp '^'
    jp z,fPower
    cp 1
    jp c,tNo
    cp 4
    jp nc,tNo
    ld (pOp),a
    ld a,b
    ld (pA),a
    call pSlope
    ld (pD),a
    ld a,(fKind)
    cp 4
    jr z,fLogTrig
    cp 6
    jr z,fRootTrig
    ld a,(pOp)
    cp 1
    ld hl,fCsc
    jp z,pRun
    cp 2
    ld hl,fSec
    jp z,pRun
    ld hl,fCot
    jp pRun
fLogTrig:
    ld a,(pOp)
    cp 1
    ld hl,fLogSin
    jp z,pRun
    cp 2
    ld hl,fLogCos
    jp z,pRun
    ld hl,fLogTan
    jp pRun
fRootTrig:
    ld a,(pOp)
    cp 1
    ld hl,fRootSin
    jp z,pRun
    cp 2
    ld hl,fRootCos
    jp z,pRun
    jp tNo
fCsc: .db "A2/",3,8,"D/",0
fSec: .db "1A",1,"+A",2,"/",8,"D/",0
fCot: .db "A",1,8,"D/",0
; d Cl2(t)/dt = -log|2 sin(t/2)|. Keep the input domain.
fLogSin: .db "02A*t2/-A2",4,"*-D/",0
fLogCos: .db "0n2A*-t2/A2",4,"*-D/",0
fLogTan: .db "02A*t0n2A*-t+-2/D/",0
fRootSin: .db "2A2/0n2/2/-vj*D/",0
fRootCos: .db "2A2/vj*D/",0

; An affine base L and exponent M = aL give an absolutely convergent
; logarithmic series on L>0. Take sqrt and inverse by changing a.
fPower:
    ld a,b
    ld (pB),a
    ld a,c
    ld (pA),a
    call tGet
    jp z,tNo
    cp '^'
    jp z,fConstPower
    cp '-'
    jr nz,fProportional
    inc b
    dec b
    jr nz,fProportional
    ld a,c
    cp 2
    jr nz,fProportional
    ld a,(fKind)
    cp 6
    jp nz,tNo
    ld a,(pB)
    call pSlope
    ld (pE),a
    ld hl,fAbsLog
    jp pRun
fAbsLog: .db "BuB",8,"*E/",0
fProportional:
    call pAffine
    ld a,(pH)
    or a
    jp nz,tNo
    ld a,(fKind)
    or a
    ld hl,fSelf
    jp z,pRun
    cp 6
    ld hl,fSelfRoot
    jp z,pRun
    cp 7
    ld hl,fSelfInv
    jp z,pRun
    ld hl,fSelfLog
    jp pRun
fSelf: .db "BBAs*E/",0
fSelfRoot: .db "BBA2/s*E/",0
fSelfInv: .db "BB0A-s*E/",0
fSelfLog: .db "BA*B",4,"12/-*2/E/",0
; Fold an integer constant tower in the exponent only when checked
; multiplication succeeds. No distribution over a variable exponent.
fConstPower:
    ld a,(fKind)
    or a
    jp nz,tNo
    push bc
    ld a,c
    call tGet
    jp nz,tNo
    ld a,b
    or a
    jp nz,tNo
    ld a,c
    or a
    jp z,tNo
    cp 16
    jp nc,tNo
    pop bc
    push af
    ld a,b
    call tGet
    jp nz,tNo
    ld hl,1
fPowStep:
    ld d,b
    ld e,c
    call mul16
    pop af
    dec a
    jr z,fPowerOK
    push af
    jr fPowStep
fPowerOK:
    inc hl
    bit 7,h
    jp nz,tNo
    ld b,h
    ld c,l
    call tConst
    ld (fW),a
    ld a,(pB)
    call pSlope
    ld (pE),a
    ld hl,fElevated
    jp pRun
fElevated: .db "BW^W/E/",0
; Pair a logarithm or square root with its multiplier, in either order.
fPair:
    push bc
    ld a,b
    call tGet
    cp 4
    jr z,fHaveFirst
    cp 6
    jr z,fHaveFirst
    pop bc
    ld a,c
    ld c,b
    push bc
    call tGet
    cp 4
    jr z,fHaveFirst
    cp 6
    jp nz,tNo
fHaveFirst:
    pop de
    ld (fKind),a
    ld a,b
    ld (pB),a
    ld a,e
    ld (fL),a
    call tGet
    cp 1
    jr z,fTrigPair
    cp 2
    jr z,fTrigPair
    cp 5
    jp z,fRootExp
    jp fAffineLog
fTrigPair:
    ld (pOp),a
    ld a,b
    ld (pA),a
    call pAffine
    ld a,(fKind)
    cp 6
    jr z,fRootWave
    ld a,(pOp)
    cp 1
    ld hl,fSinLog
    jp z,pRun
    ld hl,fCosLog
    jp pRun
fSinLog: .db "H",2,"Ge*H",1,"Gd*-A",2,"B",4,"*-D/",0
fCosLog: .db "A",1,"B",4,"*H",2,"Gd*H",1,"Ge*+-D/",0
; Integration by parts then y=sqrt(B) produces a quadratic phase.
fRootWave:
    ld a,(pF)
    call wEval
    ld a,h
    ld (fM),a
    bit 7,h
    ld hl,fScale
    jr z,fMakeScale
    ld hl,fScaleNeg
fMakeScale:
    call pRun
    ld (pG),a
    ld hl,fFS
    ld a,(fM)
    bit 7,a
    jr z,fSPositive
    ld hl,fFSNeg
fSPositive:
    call pRun
    ld (fJ),a
    ld a,(pOp)
    cp 1
    ld hl,fSinRoot
    jp z,pRun
    ld hl,fCosRoot
    jp pRun
fScale: .db "0n2/",6,"F",6,"/",0
fScaleNeg: .db "0n2/",6,"0F-~",6,"/",0
fFS: .db "B",6,"G/o",0
fFSNeg: .db "0B",6,"G/o-",0
fSinRoot: .db "GH",2,"B",6,"G/p*H",1,"J*-*B",6,"A",2,"*-D/",0
fCosRoot: .db "B",6,"A",1,"*GH",1,"B",6,"G/p*H",2,"J*+*-D/",0
fRootExp:
    ld a,b
    ld (pA),a
    ld a,(fKind)
    cp 6
    jp nz,tNo
    call fAbsBase
    call pAffine
    ld hl,fAbsExp
    jp pRun
fAbsBase:
    ld a,(pB)
    call tGet
    cp '^'
    jp nz,tNo
    ld a,b
    ld (pB),a
    ld a,c
    call tGet
    cp '-'
    jp nz,tNo
    inc b
    dec b
    jp nz,tNo
    ld a,c
    cp 2
    jp nz,tNo
    ret
fAbsExp: .db "BuH",5,"*Gc*E/",0

; Polynomial moments of log(B^n) when B is affine.
fAffineLog:
    ld a,(fKind)
    cp 4
    jp nz,tNo
    ld a,(fL)
    call tGet
    cp '^'
    jp z,fTimesLog
    call fLogBase
    ld a,(fL)
    ld (pA),a
    call pAffine
    ld hl,fLinearLog
    jp pRun
fLinearLog: .db "BHJ",4,"N-*FB*2/J",4,"N2/-*+*E/",0
fLogBase:
    ld a,(pB)
    ld (fJ),a
    call tGet
    cp '^'
    jr z,fHasPower
    ld a,1
    ld (fN),a
    ret
fHasPower:
    ld a,b
    ld (pB),a
    ld a,c
    ld (fN),a
    call tGet
    jp nz,tNo
    ret
fOver:
    ld a,b
    cp 1
    jr nz,fOverPower
    ld b,c
    ld a,7
    jp fUnary
fOverPower:
    ld a,c
    ld (fL),a
    ld a,b
    call tGet
    cp 4
    jr z,fOverLog
    cp 6
    jp nz,tNo
    ld a,b
    ld (pB),a
    call fAbsBase
    call fSamePower
    ld hl,fAbsPower
    jp pRun
fSamePower:
    ld a,(pB)
    call pSlope
    ld (pE),a
    ld a,(fL)
    call tGet
    cp '^'
    jp nz,tNo
    ld a,(pB)
    cp b
    jp nz,tNo
    ld a,c
    ld (fM),a
    call pNumber
    or a
    jp z,tNo
    ret
fAbsPower: .db "0BuBM^/M/E/-",0
#include "logmoment.inc"

; Avoid loading a polynomial quotient engine for a transcendental
; function or an exponent outside its representation.
fMayRational:
    call tSafe
    call tGet
    ret z
    cp 'X'
    ret z
    cp 7
    jr z,fOneChild
    cp '^'
    jr z,fExponent
    cp '+'
    jr z,fBothChildren
    cp '-'
    jr z,fBothChildren
    cp '*'
    jr z,fBothChildren
    cp '/'
    jp nz,tNo
fBothChildren:
    push bc
    ld a,c
    call fMayRational
    pop bc
fOneChild:
    ld a,b
    jr fMayRational
fExponent:
    push bc
    ld a,c
    call tGet
    jr z,fMagnitude
    cp '-'
    jp nz,tNo
    ld a,b
    or a
    jp nz,tNo
    ld a,c
    call tGet
    jp nz,tNo
fMagnitude:
    ld a,b
    or a
    jp nz,tNo
    ld a,c
    cp 32
    jp nc,tNo
    pop bc
    jr fOneChild

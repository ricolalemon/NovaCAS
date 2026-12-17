; Extended antiderivatives in a checked archive overlay. Inputs are
; the current integrand and optional dummy variable owned by retry.inc.
#include "shared.inc"
#include "change.inc"
#define NEW_INTEGRAL 1
.org mathSlot
    jp pMain
    jp tNo
    jp tNo
pMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,pTry
    call protect
    jr c,pFail
    ld (pResult),a
    ld a,5
    ld (uState),a
    ld (pUsed),a
    ld a,23
    jr pNextOverlay
pFail:
    ld a,(pMark)
    ld (tCount),a
    ld a,25
pNextOverlay:
    ld (nextBank),a
    jp doneEngine
; For a pair of affine arguments A and B, calculate the exact slopes
; D,E, ratio F=D/E and intercept H=A-F*B. An argument with a variable
; slope must never be approximated by a sample at the origin.
pDown = lcd+288+30
pOrig = lcd+288+31
pTry:
    xor a
    ld (pDown),a
    ld a,4
    ld (wRhs),a
    ld a,(uExpr)
    call tGet
    cp '/'
    jp z,pRatio
    cp '*'
    jp nz,pUnaryCase
    ld (pMult),bc
    ld a,b
    call tGet
    cp 5
    jr z,pUseExp
    ld bc,(pMult)
    ld a,c
    call tGet
    cp 5
    jp nz,pPowerPair
    ld a,(pMult+1)
    jr pExpFound
pUseExp:
    ld a,(pMult)
pExpFound:
    ld hl,pA
    ld (hl),b
    call tGet
    cp 4
    jr z,pPair
    cp 3
    jp nz,pPowerPair
pPair:
    ld (pOp),a
    ld a,b
    ld (pB),a
    call pAffine
    ld a,(pOp)
    cp 3
    ld hl,pExpTan
    jp z,pRun
    ld hl,pExpLog
    jp pRun
; Integral exp(A) log(B) by parts, and the real part of
; exp(A)/E * Phi(-exp(2iB),1,F/(2i)) on each pole-free interval.
pExpLog: .db "A",5,"B",4,"*H",5,"Gc*-D/",0
pExpTan: .db "A",5,"BFg*E/",0

; Find tag A in either child. Return B=argument, C=other factor.
pPick:
    push af
    push bc
    ld a,b
    call tGet
    pop de
    ld h,a
    pop af
    cp h
    ld c,e
    ret z
    push de
    push af
    ld a,e
    call tGet
    ld h,a
    pop af
    pop de
    cp h
    jp nz,tNo
    ld c,d
    ret

pRatio:
    push bc
    ld a,c
    call tGet
    pop bc
    cp '^'
    jr nz,pOver
    ld a,c
    ld (pP),a
    ld (pDown),a
    ld a,b
    call tGet
    call pKind
    jp nz,tNo
    jp pPowerCore
pOver:
    ld a,c
    ld (pB),a
    ld a,b
    cp 1
    jr z,pRecip
    call tGet
    cp 1
    jr z,pQuot
    cp 2
    jr z,pQuot
    cp 4
    jr z,pQuot
    cp 5
    jr z,pQuot
    cp 6
    jp nz,tNo
    jr pQuot
pRecip:
    ld a,c
    call tGet
    cp '*'
    jp nz,tNo
    ld a,6
    call pPick
    ld a,c
    ld (pB),a
    ld a,7
pQuot:
    ld (pOp),a
    ld a,b
    ld (pA),a
    call pAffine
    ld a,(pOp)
    cp 6
    jr nc,pRoot
    cp 5
    ld hl,pEi
    jp z,pRun
    cp 4
    jr z,pLog
    cp 1
    ld hl,pSi
    jp z,pRun
    ld hl,pCi
    jp pRun
pLog:
    ld a,(pH)
    or a
    jp nz,tNo
    ld hl,pLn
    jp pRun
; z=F*B and A=z+H. Ci(|z|) is the real branch on either side of zero.
pSi: .db "H",2,"Gd*H",1,"Ge*+E/",0
pCi: .db "H",2,"Ge*H",1,"Gd*-E/",0
pEi: .db "H",5,"Gc*E/",0
pLn: .db "A",4,"2^2/E/",0

; Rationalize with v=sqrt(A). B=(v^2-H)/F, so the only residual
; integral is dv/(v^2-H). Its real form depends on the sign of H.
pRoot:
    ld a,(pH)
    or a
    ld hl,pAtZero
    jr z,pHaveJ
    call wEval
    jp c,tNo
    bit 7,h
    ld hl,pLogJ
    jr z,pHaveJ
    ld hl,pAtanJ
pHaveJ:
    call pRun
    ld (pG),a
    ld a,(pOp)
    cp 9
    ld hl,pMobRoot
    jp z,pRun
    cp 6
    ld hl,pInverseRoot
    jp nz,pRun
    ld a,(pH)
    or a
    ld hl,pRootZero
    jp z,pRun
    call wEval
    bit 7,h
    ld hl,pRootNeg
    jp nz,pRun
    ld hl,pRootPos
    jp pRun
pAtZero: .db "01A",6,"/-",0
pLogJ: .db "A",6,"H",6,"-A",6,"H",6,"+/",8,"2/H",6,"/",0
pAtanJ: .db "A",6,"0H-~",6,"/a0H-~",6,"/",0
pRootZero: .db "2A",6,"*E/",0
pRootNeg: .db "2A",6,"0H-~",6,"A",6,"0H-~",6,"/a*-*E/",0
pRootPos: .db "2A",6,"H",6,"A",6,"H",6,"-A",6,"H",6,"+/",8,"*2/+*E/",0
pInverseRoot: .db "2G*E/",0

#include "recipes.inc"
#include "powerint.inc"

; A/B = F+H/B. Exponential and trig of a linear fractional argument
; integrate by parts to Ei or Si,Ci. The radical shares pRoot's J.
pUnaryCase:
    push af
    push bc
    ld a,b
    call tGet
    cp '/'
    jr z,pMobius
    pop bc
    pop af
    jp pSinglePower
pMobius:
    ld a,b
    ld (pA),a
    ld a,c
    ld (pB),a
    pop bc
    ld a,b
    ld (pL),a
    pop af
    ld (pOp),a
    call pAffine
    ld a,(pH)
    or a
    jp z,tNo
    ld hl,pMobArg
    call pRun
    ld (pJ),a
    ld a,(pOp)
    cp 5
    ld hl,pMobExp
    jp z,pRun
    cp 1
    ld hl,pMobSin
    jp z,pRun
    cp 2
    ld hl,pMobCos
    jp z,pRun
    cp 6
    jp nz,tNo
    ld a,(pL)
    ld (pA),a
    ld a,(pH)
    ld (pJ),a
    ld a,(pF)
    ld (pH),a
    ld a,9
    ld (pOp),a
    jp pRoot
pMobArg: .db "HB/",0
pMobRoot: .db "BA",6,"*JG*-E/",0
pMobExp: .db "BL",5,"*HF",5,"*Jc*-E/",0
pMobSin: .db "BL",1,"*HF",2,"Je*F",1,"Jd*-*-E/",0
pMobCos: .db "BL",2,"*HF",1,"Je*F",2,"Jd*+*+E/",0

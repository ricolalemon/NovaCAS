; L^m f(a L^n + b) with affine L. Factor out the same power in
; every occurrence and certify the rest as an affine expression.
; The normalized moment is r=(m+1)/n. Rational powers of a possibly
; negative L are never introduced in the resulting primitive.
pMult = pSlots+28
pJ = pSlots+9
pL = pSlots+11
pN = pSlots+13
pP = pSlots+15
pQ = pSlots+16
pR = pSlots+17
pS = pSlots+18
pV = pSlots+21
pW = pSlots+22
pPowerPair:
    ld bc,(pMult)
    ld a,c
    ld (pP),a
    ld a,b
    call tGet
    call pKind
    jr z,pPowerCore
    ld a,(pMult+1)
    ld (pP),a
    ld a,(pMult)
    call tGet
    call pKind
    jp nz,tNo
    jr pPowerCore
pKind:
    cp 1
    ret z
    cp 2
    ret z
    cp 4
    ret z
    cp 6
    ret z
    cp 7
    ret z
    cp 5
    ret
pSinglePower:
    call pKind
    jp nz,tNo
    ld hl,pP
    ld (hl),1
pPowerCore:
    ld (pOp),a
    xor a
    ld (pQ),a
    ld a,b
    ld (pOrig),a
    call pBindPower
    ld (pA),a
    ld a,(pQ)
    or a
    jp z,tNo
    ld a,4
    ld (pB),a
    call pAffine
    ld a,(pL)
    call pSlope
    ld (pV),a
    ld a,(pP)
    cp 1
    jr z,pDegree
    ld hl,pL
    cp (hl)
    ld a,1
    jr z,pSetM
    ld a,(pP)
    call tGet
    cp '^'
    jp nz,tNo
    ld a,(pL)
    cp b
    jp nz,tNo
    ld a,c
    call pInteger
pSetM:
    ld (pS),a
    ld a,(pDown)
    or a
    ld hl,pBelow
    jr nz,pMakeW
    ld hl,pAbove
pMakeW:
    call pRun
    or a
    jp z,tNo
pDegree:
    ld (pW),a
    ld hl,pN
    cp (hl)
    jp z,tNo ; the ordinary substitution is elementary
    ld hl,pMoment
    call pRun
    ld (pR),a
    ; Reject nonpositive integer r, including all poles of 1+r.
    call wEval
    jp c,tNo
    bit 7,h
    jr z,pMomentOK
    dec de
    ld a,d
    or e
    jp z,tNo
pMomentOK:
    ld hl,pArgument
    call pRun
    ld (pJ),a
    ld a,(pOp)
    cp 5
    jr z,pWaveMoment
    cp 4
    jp nc,pBinomial
pWaveMoment:
    ld a,(pW)
    dec a
    jr nz,pKernels
    ld a,(pN)
    cp 2
    jr z,pQuadratic
pKernels:
    ld a,(pOp)
    cp 5
    ld hl,pExpM
    jp z,pRun
    cp 1
    ld hl,pSinM
    jp z,pRun
    ld hl,pCosM
    jp pRun
pAbove: .db "1S+~",0
pBelow: .db "1S-~",0
pMoment: .db "WN/~",0
pArgument: .db "FQ*",0
pExpM: .db "LW^H",5,"*RJh*W/V/",0
pSinM: .db "LW^0iH*",5,"R0iJ*h*k*W/V/",0
pCosM: .db "LW^0iH*",5,"R0iJ*h*j*W/V/",0
pQuadratic:
    ld a,(pF)
    call wEval
    ld a,h
    ld (pS),a
    bit 7,h
    ld hl,pMagPlus
    jr z,pAbsCoeff
    ld hl,pMagMinus
pAbsCoeff:
    call pRun
    ld (pG),a
    ld a,(pOp)
    cp 5
    jr nz,pFresnel
    ld a,(pS)
    bit 7,a
    ld hl,pErf
    jp nz,pRun
    ld hl,pErfi
    jp pRun
pFresnel:
    ld a,(pH)
    or a
    jp nz,pKernels
    ld hl,pFrScale
    call pRun
    ld (pG),a
    ld a,(pOp)
    cp 2
    ld hl,pFrCos
    jp z,pRun
    ld a,(pS)
    bit 7,a
    ld hl,pFrSin
    jp z,pRun
    ld hl,pFrNegative
    jp pRun
pMagPlus: .db "F",6,0
pMagMinus: .db "0F-~",6,0
pErf: .db "0n",6,"H",5,"*GL*l*2/G/V/",0
pErfi: .db "0n",6,"H",5,"*GL*m*2/G/V/",0
pFrScale: .db "0n2/",6,"G/",0
pFrCos: .db "GLG/p*V/",0
pFrSin: .db "GLG/o*V/",0
pFrNegative: .db "0GLG/o*V/-",0

pBindPower:
    call tSafe
    cp 4
    jp z,tNo
    push af
    call tGet
    jr z,pKeepConst
    cp '^'
    jr z,pUsePower
    cp '+'
    jr z,pBinaryArg
    cp '-'
    jr z,pBinaryArg
    cp '*'
    jr z,pBinaryArg
    cp '/'
    jp nz,tNo
pBinaryArg:
    pop de
    push af
    push bc
    ld a,b
    call pBindPower
    pop bc
    push af
    ld a,c
    call pBindPower
    pop bc
    ld c,a
    pop af
    jp tMake
pKeepConst:
    pop af
    ret
pUsePower:
    pop af
    ld hl,pQ
    cp (hl)
    jr z,pBound
    inc (hl)
    dec (hl)
    jp nz,tNo
    ld (hl),a
    ld a,b
    ld (pL),a
    ld a,c
    ld (pN),a
    call pInteger
pBound:
    ld a,4
    ret

pInteger:
    push af
    call tGet
    jr z,pCheckN
    cp '-'
    jp nz,tNo
    inc b
    dec b
    jp nz,tNo
    ld a,c
    call tGet
    jp nz,tNo
pCheckN:
    ld a,b
    or c
    jp z,tNo
    pop af
    ret

; Integral of L^m (aL^n+b)^p by 2F1, p=1/2 or -1. The log
; follows by parts and reuse of the reciprocal moment.
pBinomial:
    ld a,(pH)
    or a
    jp z,tNo
    call wEval
    jp c,tNo
    bit 7,h
    jp nz,tNo
    ld hl,pBinArg
    call pRun
    ld (pJ),a
    ld a,(pOrig)
    ld (pA),a
    ld a,(pOp)
    cp 4
    ld hl,pBinLn
    jp z,pRun
    cp 6
    ld hl,pBinRoot
    jp z,pRun
    ld hl,pBinInv
    jp pRun
pBinArg: .db "0J-H/",0
pBinLn: .db "LW^A",4,"NW/1RJqj-*-*W/V/",0
pBinRoot: .db "LW^H",6,"*RJr*W/V/",0
pBinInv: .db "LW^RJqj*H/W/V/",0

; Multivariate mode. The intern table is reset to the initial parse
; between operations, so one large derivative cannot starve another.
mRun:
    ld a,'F'
    call tag
    ld hl,tValue
    call card
    ld a,'X'
    call tag
    ld hl,mSolve
    call card
    ld a,'X'
    call mPartial
    ld a,(varFlags)
    bit 0,a
    ld a,'Y'
    call nz,mPartial
    ld a,(varFlags)
    bit 1,a
    ld a,'A'
    call nz,mPartial
    ld a,(varFlags)
    bit 0,a
    jr z,mWithInt
    ld hl,mDyDx
    call puts
    ld hl,mImplicit
    call card
mWithInt:
    ld a,'I'
    call tag
    ld hl,mIntegral
    call card
    ; Only replace an incomplete standard scan, and leave EQ's
    ; specialised equation solver to handle its own result format.
    ld a,(input)
    cp 'E'
    jr nz,mTryFull
    ld a,(input+1)
    cp 'Q'
    jp z,doneEngine
mTryFull:
    ld hl,(outptr)
    ld de,-24
    add hl,de
    ld a,(hl)
    cp 'I'
    jp nz,doneEngine
    inc hl
    inc hl
    ld a,(hl)
    cp 'U'
    jp nz,doneEngine
    inc hl
    ld a,(hl)
    cp 'N'
    jp nz,doneEngine
    inc hl
    ld a,(hl)
    cp 'S'
    jp nz,doneEngine
    ld a,115
    ld (nextBank),a
    jp doneEngine
mDyDx: .db "DY/DX=",0
mReset:
    ld a,'X'
    ld (diffVar),a
    ld a,(tMark)
    ld (tCount),a
    ld a,(tRoot)
    ret
mImplicit:
    call mReset
    call tDiff
    call mNeg
    push af
    ld a,'Y'
    ld (diffVar),a
    ld a,(tRoot)
    call tDiff
    or a
    jp z,tNo
    pop bc
    ld c,a
    push af
    ld a,'/'
    call tMake
    call tOutput
    pop af
    jp mGuard
mPartial:
    ld (diffVar),a
    push af
    ld a,(tMark)
    ld (tCount),a
    ld a,'D'
    call put
    pop af
    call tag
    ld hl,tDerivative
    jp card

; Prove polynomial dependence on X before extracting the coefficients
; c=f(0), b=f'(0), a=f''(0)/2. The other symbols are parameters.
mDegree:
    call tSafe
    call tGet
    ret z
    cp 'X'
    jr nz,mOther
    ld a,1
    ret
mOther:
    cp '^'
    jr z,mPower
    cp 'A'
    jr nc,mConst
    push af
    push bc
    ld a,b
    call mDegree
    pop bc
    pop de
    ld b,a
    ld a,d
    cp 9
    jr nc,mBinary
    ld a,b
    or a
    ret z
    jp tNo
mBinary:
    push de
    push bc
    ld a,c
    call mDegree
    pop bc
    pop de
    ld c,a
    ld a,d
    cp '*'
    jr z,mProduct
    cp '/'
    jr z,mDenom
    ld a,c
    cp b
    ret nc
    ld a,b
    ret
mDenom:
    ld a,c
    or a
    jp nz,tNo
    ld a,b
    ret
mProduct:
    ld a,c
    add a,b
    cp 3
    ret c
    jp tNo
mPower:
    push bc
    ld a,b
    call mDegree
    pop bc
    or a
    jr nz,mPowX
    ld a,c
    call mDegree
    or a
    ret z
    jp tNo
mPowX:
    dec a
    jp nz,tNo
    ld a,c
    cp 2
    ret z
    jp tNo
mConst:
    xor a
    ret
; Rebuild under X=0 using the same safe DAG constructors.
mAtZero:
    call tSafe
    cp 4
    jr z,mConst
    push af
    call tGet
    pop de
    jr z,mKeep
    cp '^'
    jr z,mDescend
    cp 'A'
    jr nc,mKeep
mDescend:
    push af
    push bc
    ld a,b
    call mAtZero
    pop bc
    push af
    ld a,c
    call mAtZero
    pop bc
    ld c,a
    pop af
    cp '^'
    jp nz,tMake
    inc b
    dec b
    jp nz,tMake
    ld a,c
    cp 2
    jr z,mConst
    ld a,'^'
    jp tMake
mKeep:
    ld a,d
    ret
mC = lcd+310
mB = mC+1
mA = mC+2
mCoefficients:
    xor a
    ld (mA),a
    ld (mB),a
    call mReset
    call mDegree
    or a
    jr nz,mPositive
    ld a,(tRoot)
    ld (mC),a
    ret
mPositive:
    push af
    ld a,(tRoot)
    call mAtZero
    ld (mC),a
    ld a,(tRoot)
    call tDiff
    push af
    call mAtZero
    ld (mB),a
    pop bc
    pop af
    cp 2
    jp z,mQuadratic
    ret
mSolve:
    call mCoefficients
    ld a,(mA)
    or a
    jp nz,mFormulaTest
    ld a,(mB)
    or a
    jp z,tNo
    ld a,(mC)
    call mNeg
    ld b,a
    ld a,(mB)
    ld c,a
    push af
    ld a,'/'
    call tMake
    call tOutput
    pop af
mGuard:
    push af
    call tGet
    pop de
    ret z
    ld a,' '
    call put
    ld a,d
    call tOutput
    ld hl,mCondition
    jp puts
mCondition: .db "!=0",0
mNeg:
    or a
    ret z
    push af
    call tGet
    pop de
    cp '-'
    jr nz,mMinus
    ld a,b
    or a
    ld a,c
    ret z
mMinus:
    ld b,0
    ld c,d
    ld a,'-'
    jp tMake

mQuadratic:
    ld a,b
    call tDiff
    call mAtZero
    or a
    jp z,tNo
    cp 2
    jr z,mMonic
    push af
    call tGet
    pop de
    cp '*'
    jr nz,mDivide
    ld a,b
    cp 2
    ld a,c
    jr z,mStoreA
    cp 2
    ld a,b
    jr z,mStoreA
mDivide:
    ld b,d
    ld c,2
    ld a,'/'
    call tMake
    jr mStoreA
mMonic:
    ld a,1
mStoreA:
    ld (mA),a
    ret
mFormulaTest:
    ld a,(mB)
    or a
    jr nz,mFormula
    ld a,(mC)
    call mNeg
    ld b,a
    ld a,(mA)
    ld c,a
    ld a,'/'
    call tMake
    push af
    ld a,'#'
    call put
    ld hl,fSqrt
    call puts
    pop af
    call tOutput
    call endBracket
    jr mQEnd
mFormula:
    call bracket
    ld a,(mB)
    call mNeg
    call tOutput
    ld a,'#'
    call put
    ld hl,fSqrt
    call puts
    call bracket
    ld a,(mB)
    call tOutput
    call endBracket
    ld hl,mDisc
    call puts
    ld a,(mA)
    ld b,a
    ld a,(mC)
    ld c,a
    ld a,'*'
    call tMake
    call tOutput
    ld hl,mDivisor
    call puts
    ld a,(mA)
    ld c,a
    ld b,2
    ld a,'*'
    call tMake
    call tOutput
    call endBracket
mQEnd:
    ld a,(mA)
    jp mGuard
mDisc: .db "^2-4*(",0
mDivisor: .db ")))/(",0

; Integrate coefficients in X, treating A,Y as independent of X.
mIntegral:
    call mCoefficients
    ld a,(mA)
    ld c,3
    call mIntegrate
    push af
    ld a,(mB)
    ld c,2
    call mIntegrate
    pop bc
    ld c,a
    ld a,'+'
    call tMake
    push af
    ld a,(mC)
    ld c,1
    call mIntegrate
    pop bc
    ld c,a
    ld a,'+'
    call tMake
    or a
    jr z,mCOnly
    call tOutput
    call plusSign
mCOnly:
    ld a,'C'
    jp put
mIntegrate:
    or a
    ret z
    ld b,a
    ld hl,mIRule
    jp tRun
mIRule: .db "uov^*v/",0

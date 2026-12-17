; First try the existing calculus rules. If they do not apply, the
; substitution overlay may submit another integrand in a fresh variable.
; Only fully integrated and back-substituted results reach the LCD.
gMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(special)
    cp 92
    jp z,gBeginReady
    cp 23
    jr nz,gCheckDomain
    ld a,(uState)
    cp 4
    jp nz,gResume
    jr gBegin
gCheckDomain:
    ; The fast path strips a nonvanishing exponential. Its inner
    ; expression must still be defined at a root of the other factor.
    ld a,(tRoot)
    call tGet
    cp '*'
    jr z,gLookBoth
    cp '/'
    jr nz,gBegin
    jr gLookRight
gLookBoth:
    push bc
    ld a,b
    call gRestricted
    pop bc
    jr c,gRecheck
gLookRight:
    ld a,c
    call gRestricted
    jr nc,gBegin
gRecheck:
    ld a,19
    ld (nextBank),a
    jp doneEngine
gRestricted:
    call tGet
    cp 5
    jr nz,gOrdinary
    ld a,b
    cp 4
    jr z,gOrdinary
    scf
    ret
gOrdinary:
    or a
    ret
gBegin:
    ld a,(lines)
    cp 14
    jr c,gBeginReady
    call dfRequested
    jr z,gBeginReady
    ld a,91
    ld (nextBank),a
    jp doneEngine
gBeginReady:
    ld a,'I'
    call tag
    ld a,(tMark)
    ld (tCount),a
    ld (uMark),a
    ld (uOrigMark),a
    ld a,(tRoot)
    ld (uOriginal),a
    ld (uTerm),a
    ld (uExpr),a
    xor a
    ld (pUsed),a
    ld (uLate),a
    ld (uSum),a
    ld (uStack),a
    ld (uMinus),a
    ld (uVar),a
    ld (uState),a
    inc a
    ld (uCopies),a
    ld a,9
    ld (uCalls),a
    ld a,24
    ld (uAttempts),a
gResume:
    ld a,8
    ld (special),a
    ld a,(tCount)
    ld (pMark),a
    ld hl,gCompute
    call protect
    jr nc,gFinish
    ; A result that cannot be substituted back must not be retried
    ; with the very same extended rule. Resume the finite search.
    ld a,(uState)
    cp 5
    jr nz,gFirstMiss
    xor a
    ld (uState),a
    ld a,(uVar)
    or a
    jr nz,gSeek
    ld a,1
    ld (uState),a
    jr gSeek
gFirstMiss:
    ld a,(uVar)
    or a
    jr nz,gExtend
    ; A failed sum is split by linearity before trying substitutions.
    ld a,1
    ld (uState),a
gExtend:
    ld a,(pMark)
    ld (tCount),a
    ; A sum goes to the linearity stack directly. Only eligible
    ; heads can enter the extended overlay.
    ld a,(uExpr)
    call tGet
    cp '/'
    jr z,gCanExtend
    cp '*'
    jr nz,gCheckPower
    ; Keep the shorter direct substitution when the multiplier is X.
    ld a,b
    cp 4
    jr z,gCanExtend
    ld a,c
    cp 4
    jr z,gCanExtend
    ; Prefer a polynomial times exp and at most one error function
    ; over a higher special function, even inside a substitution.
    push bc
    ld a,b
    call tGet
    pop bc
    cp 5
    jr z,gMoments
    ld a,c
    call tGet
    cp 5
    jr nz,gCanExtend
gMoments:
    ld a,36
    jr gNextBank
gCheckPower:
    cp '^'
    jr z,gCanExtend
    cp 8
    jr nc,gSeek
gCanExtend:
    ld a,24
    jr gNextBank
gSeek:
    ld a,22
gNextBank:
    ld (nextBank),a
    jp doneEngine
gFinish:
    ld hl,uStack
    ld a,(hl)
    or a
    jr z,gAnswer
    ld a,(tCount)
    ld (uMark),a
    ld a,2
    ld (uState),a
    jr gSeek
gAnswer:
    call dfRequested
    jr nz,gIndefinite
    ld a,29
    jr gNextBank
gIndefinite:
    ld a,(pUsed)
    or a
    jr z,gNormal
    ld a,6
    ld (uState),a
    ld a,26
    jr gNextBank
gNormal:
    ld hl,gShow
    call card
    jp doneEngine
gShow:
    ld a,(uSum)
    or a
    jr z,gConstOnly
    call tOutput
    call plusSign
gConstOnly:
    ld a,'C'
    jp put
gCompute:
    ld a,(uState)
    cp 5
    jr nz,gRegular
    ld a,(pResult)
    jr gRescale
gRegular:
    ld a,(uExpr)
    call tInt
gRescale:
    ld b,a
    ld a,(uVar)
    or a
    ld a,b
    jr z,gAcc
    call gRestore
    ; Cross-cancel exact factors introduced by the Jacobian.
    ld hl,uState
    ld b,a
    ld a,(hl)
    cp 5
    jr nz,gNormalScale
    ld a,b
    push af
    call tGet
    cp '*'
    jr nz,gKeepScale
    ld a,(uScaleD)
    cp b
    jr nz,gKeepScale
    pop af
    ld b,c
    ld a,1
    ld (uScaleD),a
    jr gNormalScale
gKeepScale:
    pop bc
gNormalScale:
    ld a,(uScaleN)
    ld c,b
    ld b,a
    ld a,'*'
    call vMake
    ld b,a
    ld a,(uScaleD)
    ld c,a
    ld a,'/'
    call tMake
    ld b,a
    ld a,(uSign)
    or a
    ld a,b
    jr z,gAcc
    ld c,a
    ld b,0
    ld a,'-'
    call tMake
gAcc:
    ld c,a
    ld a,(uCopies)
    ld b,a
    ld a,'*'
    call tMake
    ld c,a
    ld a,(uSum)
    ld b,a
    ld a,(uMinus)
    or a
    ld a,'+'
    jr z,gAddTerm
    ld a,'-'
gAddTerm:
    call tMake
    ld (pUsed),a
    ld (uLate),a
    ld (uSum),a
    ret

; Rebuild rather than mutating shared subtrees. A reference to X now
; means the bound integration variable. Never recurse into its replacement.
gRestore:
    call tSafe
    cp 4
    jr nz,gNotX
    ld a,(uVar)
    ret
gNotX:
    ld (uIndex),a
    call tGet
    jr nz,gRestBranch
    ld a,(uIndex)
    ret
gRestBranch:
    push af
    push bc
    ld a,b
    call gRestore
    pop bc
    push af
    ld a,c
    call gRestore
    pop bc
    ld c,a
    pop af
    cp 5
    jr nz,gNotLog
    push bc
    ld a,b
    call tGet
    cp 4
    ld a,b
    pop bc
    ret z
    ld a,5
gNotLog:
    cp '^'
    jr nz,gFoldRest
    dec b
    jr nz,gRestorePow
    ld a,1
    ret
gRestorePow:
    inc b
    ld a,c
    cp 2
    jr nz,gOldPower
    push bc
    ld a,b
    call tGet
    pop bc
    jr nz,gOldPower
    ld c,b
    ld a,'*'
    jp vMake
gOldPower:
    ld a,'^'
gFoldRest:
    cp 8
    jp z,tMake
    cp 4
    jp c,tMake
    jp vMake
gExtra:
    cp 'b'
    ld hl,gAtan
    jr nz,gExtraOut
    ld hl,gAsin
gExtraOut:
    push bc
    call puts
    pop af
    call tOutput
    jp endBracket
gAsin: .db "ASIN(",0
gAtan: .db "ATAN(",0

; A dummy-variable reciprocal can come from any candidate. Recognise
; the two real inverse-trig primitives by the shape of the denominator.
gArc:
    ld a,c
    call tGet
    cp 6
    jr z,gArcSin
    cp '+'
    jp nz,gMiss
    ld a,b
    dec a
    jr z,gIsAtan
    ld a,c
    dec a
    jp nz,gMiss
    ld c,b
gIsAtan:
    ld a,'a'
    jr gSquare
gArcSin:
    ld a,b
    call tGet
    cp '-'
    jp nz,gMiss
    dec b
    jp nz,gMiss
    ld a,'b'
gSquare:
    push af
    ld a,c
    call tGet
    cp '^'
    jr nz,gRejectArc
    ld a,c
    cp 2
    jr nz,gRejectArc
    ld a,b
    cp 4
    jr nz,gRejectArc
    pop af
    ld c,0
    call tIntern
    scf
    ret
gRejectArc:
    pop af
    jp gMiss

; Integral of exp(U) exp(V) when U' and V' are signed integers.
; This includes a Jacobian exp(t) multiplied by exp(a*t+b).
gBothExp:
    pop de
    ld c,b
    ld b,d
    push bc
    ld a,b
    call gFixed
    pop bc
    push bc
    push hl
    ld a,c
    call gFixed
    pop de
    call add16
    ld a,h
    or l
    jr z,gConstantExp
    push hl
    call absolute
    ld b,h
    ld c,l
    call tConst
    pop de
    bit 7,d
    jr z,gBothDiv
    ld c,a
    ld b,0
    ld a,'-'
    call tMake
gBothDiv:
    pop bc
    push af
    ld hl,gBothNumer
    call tRun
    pop de
    ld b,a
    ld c,d
    ld a,'/'
    call tMake
    scf
    ret
gConstantExp:
    pop bc
    ld hl,gConstNumer
    jp gHit
gFixed:
    call tDiff
    call tGet
    jr z,gLiteral
    call gNegative
    ld h,b
    ld l,c
    jp negative
gLiteral:
    ld h,b
    ld l,c
    ret
gBothNumer: .db "u",5,"v",5,"*",0
gConstNumer: .db "u",5,"v",5,"*o*",0

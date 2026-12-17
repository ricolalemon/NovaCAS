; A and B are affine, A=F*B+H. Integrate A^(W-1) ln(B^N)
; with respect to A by parts. A quotient negates the input exponent.
; A varying exponent B in ln(B^B) gives two adjacent log moments.
fK = pSlots+10
fT = pSlots+19
fY = pSlots+24
fZ = pSlots+25
fOverLog:
    ld a,b
    ld (pB),a
    ld hl,fNext
    jr fLogMoment
fTimesLog:
    ld hl,fMomentPlus
fLogMoment:
    push hl
    xor a
    ld (fY),a
    ld a,(pB)
    call tGet
    cp '^'
    jr nz,fNormalLog
    ld a,b
    cp c
    jr nz,fNormalLog
    ld (pB),a
    ld (fY),a
fNormalLog:
    call fLogBase
    ld a,(fN)
    or a
    jp z,tNo
    ld a,(fL)
    push af
    call tGet
    cp '^'
    jr z,fHaveM
    pop af
    ld c,1
    jr fMReady
fHaveM:
    pop de
    ld a,b
fMReady:
    ld (pA),a
    ld a,c
    ld (fM),a
    pop hl
    call pRun
    ld (fW),a
    call pAffine
    call fLogOne
    ld (fT),a
    ld a,(fY)
    or a
    jr z,fFinishLog
    ld hl,fIncrease
    call pRun
    ld (fW),a
    call fLogOne
    ld (fZ),a
    ld hl,fBothMoments
    jp pRun
fFinishLog:
    ld hl,fSingleMoment
    jp pRun

fLogOne:
    ld a,(fW)
    or a
    jr nz,fNotPole
    ld a,(pH)
    or a
    ld hl,fLnSquare
    jp z,pRun
    ld hl,fDilog
    jp pRun
fNotPole:
    call wEval
    jp c,tNo
    dec de
    ld a,d
    or e
    jp nz,tNo
    push hl
    call absolute
    ld a,h
    or a
    jp nz,tNo
    ld a,l
    cp 16
    jp nc,tNo
    ld a,(pH)
    or a
    jr nz,fRecur
    pop hl
    ld hl,fSameLog
    jp pRun
; I_k = integral A^k/(A-H) dA. Starting at 0 or -1 avoids
; division by zero. Recur in the direction of the desired exponent.
fRecur:
    pop hl
    bit 7,h
    jr nz,fBackward
    xor a
    ld (fK),a
    ld hl,fI0
    call pRun
fUp:
    ld (pG),a
    ld hl,fKNext
    call pRun
    ld (fK),a
    ld hl,fRise
    call pRun
    ld (pG),a
    ld hl,fK
    ld a,(fW)
    cp (hl)
    ld a,(pG)
    jr nz,fUp
    jr fCompleteLog
fBackward:
    ld hl,fMinusOne
    call pRun
    ld (fK),a
    ld hl,fIminus
    call pRun
fDown:
    ld (pG),a
    ld hl,fK
    ld a,(fW)
    cp (hl)
    jr z,fCompleteLog
    ld hl,fFall
    call pRun
    ld (pG),a
    ld hl,fKPrev
    call pRun
    ld (fK),a
    ld a,(pG)
    jr fDown
fCompleteLog:
    ld hl,fPartsLog
    jp pRun
fMomentPlus: .db "1M+~",0
fNext: .db "1M-~",0
fIncrease: .db "W1+~",0
fSingleMoment: .db "TD/",0
fBothMoments: .db "ZHT*-F/D/",0
fLnSquare: .db "J",4,"2^2/N/",0
fDilog: .db "J",4,"AH/",8,"*N1AH/-wj*+",0
fSameLog: .db "AW^J",4,"NW/-*W/",0
fI0: .db "AH-",8,0
fIminus: .db "AH-A/",8,"H/",0
fKNext: .db "K1+~",0
fKPrev: .db "K1-~",0
fMinusOne: .db "01-~",0
fRise: .db "AK^K/HG*+",0
fFall: .db "GAK^K/-H/",0
fPartsLog: .db "AW^J",4,"*NG*-W/",0

; Truncated exact power series in T=X-point. On overflow recompute
; from the original text with a lower order. A common factor T removes
; one known coefficient from all active series (conservative precision).
sR = lcd+300
sProd = sR+18
sTmp = sProd+18
sD = sTmp+18
sStart = sD+18
sIndex = sStart+1
sAddr = sIndex+1
sLimit = sAddr+2
#ifndef LAURENT
sRun:
    ld a,(length)
    or a
    jr z,sOrdinary
    ld c,a
    ld b,0
    ld hl,input
    ld a,':'
    cpir
    jr nz,sOrdinary
    ld a,52
    ld (nextBank),a
    jp doneEngine
sOrdinary:
    call clearRows
    ld hl,0
    ld (attempt),hl
    ld (firsterr),hl
    ld a,7
sRetry:
    ld (sStart),a
    ld (precision),a
    ld hl,sCompute
    call protect
    jr nc,sShow
    ld de,errRange
    or a
    sbc hl,de
    add hl,de
    jr nz,sReport
    ld a,(sStart)
    dec a
    jr nz,sRetry
sReport:
    push hl
    call sPoint
    pop hl
    call puts
    call newline
    jp doneEngine
sPoint:
    ld hl,sAt
    call puts
    ld hl,(point)
    call signedNum
    jp newline
sShow:
    call sPoint
    ld hl,sLim
    call puts
    ld hl,(sLimit)
    ld a,h
    or l
    jr z,sFinite
    call puts
    call newline
    jp doneEngine
sFinite:
    ld hl,(poly)
    ld de,(poly+16)
    call frac
    call newline
    ld hl,sLocal
    call puts
    ld hl,(point)
    ld a,h
    or l
    jr z,sAtZero
    call negative
    bit 7,h
    call z,plusSign
    call signedNum
sAtZero:
    call newline
    ld hl,sF
    call puts
    call original
    ld hl,sBigO
    call puts
    ld a,(precision)
    add a,'1'
    call put
    call endBracket
    call newline
    jp doneEngine
sAt: .db "AT=",0
sLim: .db "LIM=",0
sLocal: .db "T=X",0
sF: .db "F=",0
sBigO: .db "+O(T^",0
sCompute:
    xor a
    ld (level),a
    ld hl,0
    ld (sLimit),hl
    ld ix,poly
    ld hl,input
    ld (readptr),hl
    call sumExpr
    call peek
    or a
    jp nz,syntaxError
    ; Remove any coefficients beyond the final precision.
    ld a,(precision)
    inc a
    add a,a
    ld c,a
    ld b,0
    ld hl,poly
    add hl,bc
    ld a,16
    sub c
    ret z
    ld b,a
    xor a
sTrim:
    ld (hl),a
    inc hl
    djnz sTrim
    jp normalize
#endif
sCopy:
    ld bc,18
    ldir
    ret
; In-place low-order division. At each step subtract the new constant
; times D, shift R right by one power, and append that term to Q.
sDivide:
    ld (sAddr),ix
    push ix
    pop hl
    ld de,sD
    call sCopy
    call popPoly
    push ix
    pop hl
    ld de,sR
    call sCopy
    call initPoly
#ifndef LAURENT
sShiftNext:
    ld hl,(sD)
    ld a,h
    or l
    jr nz,sStartQ
    ld hl,precision
    ld a,(hl)
    or a
    jp z,sUnknown
    dec (hl)
    ld hl,(sR)
    ld a,h
    or l
    jp nz,sPole
    ld ix,sR
    call sShift
    ld ix,sD
    call sShift
    jr sShiftNext
#endif
sStartQ:
    xor a
sMoreQ:
    ld (sIndex),a
    ld hl,(sR)
    ld a,h
    or l
    jr z,sSkip
    ld de,(sD+16)
    call mul16
    push hl
    ld hl,(sD)
    ld de,(sR+16)
    call mul16
    ex de,hl
    pop hl
    bit 7,d
    jr z,sPositive
    call negative
    ex de,hl
    call negative
    ex de,hl
sPositive:
    call reduce
    push hl
    push de
    ld ix,(sAddr)
    call initPoly
    pop de
    ld (ix+16),e
    ld (ix+17),d
    pop hl
    push hl
    push de
    ld a,(sIndex)
    add a,a
    ld e,a
    ld d,0
    add ix,de
    ld (ix+0),l
    ld (ix+1),h
    ld ix,(sAddr)
    call addPoly
    ld ix,sTmp
    call initPoly
    pop hl
    ld (sTmp+16),hl
    pop hl
    ld (sTmp),hl
    ld hl,sD
    ld de,sProd
    call sCopy
    call multiply
    call negPoly
    call addPoly
sSkip:
    ld ix,sR
    call sShift
    ld hl,sIndex
    ld a,(precision)
    cp (hl)
    jr z,sDivideDone
    ld a,(hl)
    inc a
    jp sMoreQ
sDivideDone:
    ld ix,(sAddr)
    jp popPoly
sShift:
    push ix
    pop de
    ld h,d
    ld l,e
    inc hl
    inc hl
    ld bc,14
    ldir
    xor a
    ld (de),a
    inc de
    ld (de),a
    jp normalize

#ifndef LAURENT
sPole:
    ; Only classify a pole for an entire top-level quotient. A pole
    ; inside an unevaluated sum or nested function might still cancel.
    call peek
    or a
    jr nz,sUnknown
    ld hl,(sAddr)
    ld de,poly+18
    sbc hl,de
    jr nz,sUnknown
    ld b,1
    ld hl,sD+2
    ld a,(precision)
    ld c,a
sPoleOrder:
    ld a,(hl)
    inc hl
    or (hl)
    jr nz,sPoleFound
    inc hl
    inc b
    dec c
    jp p,sPoleOrder
    jr sUnknown
sPoleFound:
    ld a,(sR+1)
    xor (hl)
    ld hl,sEvenPlus
    jp p,sPolePos
    ld hl,sEvenMinus
sPolePos:
    bit 0,b
    jr z,sPoleWrite
    ld hl,sOdd
sPoleWrite:
    ld (sLimit),hl
    ld ix,poly
    ret
sUnknown:
    ld hl,sNotKnown
    jp problem
sEvenPlus: .db "+INF",0
sEvenMinus: .db "-INF",0
sOdd: .db "DNE (+/-INF)",0
sNotKnown: .db "NEED HIGHER ORDER",0

; Horner composition from the exact expansions of the elementary
; functions at 0 (ln, sqrt at 1). Each row has an integer scale.
sFunction:
    call matchFunction
    jp nc,syntaxError
    ld (readptr),hl
    push bc
    call atom
    pop bc
#endif
sExpand:
    ld a,b
    cp 7
    jp z,sInverse
    push bc
    cp 4
    jr z,sOne
    cp 6
    jr z,sOne
    ld a,(ix+0)
    or (ix+1)
    jp nz,sOff
    jr sCentered
sOne:
    ld l,(ix+0)
    ld h,(ix+1)
    ld e,(ix+16)
    ld d,(ix+17)
    or a
    sbc hl,de
    jr nz,sOff
    ld (ix+0),l
    ld (ix+1),h
    call normalize
sCentered:
    push ix
    pop hl
    ld de,sD
    call sCopy
    call initPoly
    pop bc
    ld a,b
    dec a
    add a,a
    ld l,a
    ld h,0
    ld de,sTables
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld (sAddr),de
    ld a,(precision)
    inc a
    ld b,a
    add a,a
    ld l,a
    ld h,0
    add hl,de
sCompose:
    push bc
    push hl
    call pushPoly
    push ix
    pop de
    ld hl,sD
    call sCopy
    call multiply
    call pushPoly
    call initPoly
    pop hl
    ld a,(hl)
    ld (ix+0),a
    inc hl
    ld a,(hl)
    ld (ix+1),a
    dec hl
    dec hl
    dec hl
    push hl
    ; Reduce every Taylor coefficient before Horner multiplication.
    ; Otherwise even a first-order sin(7X) would form 5040*7.
    ld hl,(sAddr)
    ld a,(hl)
    ld (ix+16),a
    inc hl
    ld a,(hl)
    ld (ix+17),a
    call normalize
    call addPoly
    pop hl
    pop bc
    djnz sCompose
    ret
sOff:
    ld hl,sCenterError
    jp problem
sCenterError: .db "CENTER NOT SUPPORTED",0
sInverse:
    push ix
    pop hl
    push hl
    call pushPoly
    pop hl
    push ix
    pop de
    call sCopy
    call popPoly
    call initPoly
    ld (ix+0),1
    call pushPoly
    jp sDivide
sTables: .dw sSin,sCos,sTan,sLn,sExp,sSqrt
#ifdef LAURENT
    .dw 0,sAtan
sAtan: .dw 105,0,105,0,-35,0,21,0,-15
#endif
sSin: .dw 5040,0,5040,0,-840,0,42,0,-1
sCos: .dw 720,720,0,-360,0,30,0,-1,0
sTan: .dw 315,0,315,0,105,0,42,0,17
sLn: .dw 420,0,420,-210,140,-105,84,-70,60
sExp: .dw 5040,5040,5040,2520,840,210,42,7,1
sSqrt: .dw 2048,2048,1024,-256,128,-80,56,-42,33

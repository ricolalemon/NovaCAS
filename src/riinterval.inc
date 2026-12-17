; Compare two rational or infinite bounds to *every* original pole
; using the exact sign of U and U^2+d. No midpoint sampling, no
; principal values. Removable holes remain a request to check.
riPoint = rrWork+776
riRad2 = riPoint+4
riLin = riPoint+8
riHole = riPoint+9
riCheckInterval:
    ld hl,rpD
    call rpDegree
    or a
    jp nz,syntaxError
    ld a,(dfLoTag)
    dec a
    jp z,syntaxError
    ld a,(dfHiTag)
    dec a
    jp z,syntaxError
    ld b,0
    ld a,(dfLoTag)
    cp 2
    jr nz,riUpper
    inc b
riUpper:
    ld a,(dfHiTag)
    cp 2
    jr nz,riFlags
    set 1,b
riFlags:
    ld a,b
    ld (dfPolicy),a
    or a
    jr z,riPoles
    ; A rational tail is integrable iff deg(D)-deg(N) >= 2,
    ; with the identically zero function considered separately.
    ld a,(rfNumDegree)
    cp 255
    jr z,riPoles
    inc a
    ld hl,rfDenDegree
    cp (hl)
    jp nc,dfDiverges
riPoles:
    xor a
    ld (riHole),a
    inc a
    ld (riLin),a
    ld ix,rfList
    ld a,(rfCount)
    or a
    jr z,riQPoles
riLTest:
    push af
    push ix
    pop hl
    call rpPair
    call negative
    ld bc,riPoint
    call rpPut
    call riCross
    jr nz,riLSafe
    ld a,(ix+5)
    or (ix+6)
    jp nz,dfDiverges
    ld a,1
    ld (riHole),a
riLSafe:
    ld de,9
    add ix,de
    pop af
    dec a
    jr nz,riLTest
riQPoles:
    xor a
    ld (riLin),a
    ld a,(riNumQuad)
    or a
    jr z,riAfter
riQTest:
    push af
    ld l,(ix+4)
    ld h,(ix+5)
    ld e,(ix+6)
    ld d,(ix+7)
    call fKeep
    ld hl,1
    ld de,2
    call fTimes
    ld bc,riPoint
    call rpPut
    ld hl,riPoint
    ld de,riPoint
    call riMul
    call negative
    call fKeep
    push ix
    pop hl
    call rpPair
    call fPlus
    ld a,h
    or l
    jp z,syntaxError
    bit 7,h
    jr z,riQSafe
    ld bc,riRad2
    call rpPut
    call riCross
    jr nz,riQSafe
    ; A nonzero numerator norm certifies poles at both roots.
    call riNumeratorNorm
    ld a,h
    or l
    jp nz,dfDiverges
    ld a,1
    ld (riHole),a
riQSafe:
    ld de,17
    add ix,de
    pop af
    dec a
    jr nz,riQTest
riAfter:
    ld a,(riHole)
    or a
    ret z
    jp syntaxError
riCross:
    ld a,(dfLoTag)
    ld hl,dfLoN
    call riRegion
    or a
    ret z
    push af
    ld a,(dfHiTag)
    ld hl,dfHiN
    call riRegion
    pop bc
    or a
    ret z
    cp b
    jr z,riSameRegion
    xor a
    ret
riSameRegion:
    ld a,1
    or a
    ret
riRegion:
    or a
    jr z,riFinite
    inc hl
    ld a,(hl)
    jr riOuter
riFinite:
    call rpPair
    call fKeep
    ld hl,riPoint
    call rpPair
    call fPlus
    ld a,(riLin)
    or a
    jr z,riUseSquare
    ld a,h
    or l
    ret z
    ld a,h
    jr riOuter
riUseSquare:
    ld a,h
    push af
    call fKeep
    call fTimes
    call fKeep
    ld hl,riRad2
    call rpPair
    call fPlus
    pop bc
    ld a,h
    or l
    ret z
    bit 7,h
    ld a,2
    ret nz
    ld a,b
riOuter:
    bit 7,a
    ld a,1
    ret nz
    ld a,3
    ret
riNumeratorNorm:
    ld l,(ix+13)
    ld h,(ix+14)
    ld e,(ix+15)
    ld d,(ix+16)
    call fKeep
    call fTimes
    call fKeep
    ld hl,riRad2
    call rpPair
    call fTimes
    call riHold
    ld hl,riPoint
    call rpPair
    call fKeep
    ld l,(ix+13)
    ld h,(ix+14)
    ld e,(ix+15)
    ld d,(ix+16)
    call fTimes
    call negative
    call fKeep
    ld l,(ix+9)
    ld h,(ix+10)
    ld e,(ix+11)
    ld d,(ix+12)
    call fPlus
    call fKeep
    call fTimes
    jp riAddHeld

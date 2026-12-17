owCopy:
    ld bc,owWidth
    ldir
    ret
owClear:
    push hl
    ld b,owWidth
    xor a
owClearNext:
    ld (hl),a
    inc hl
    djnz owClearNext
    pop hl
    ret
owZero:
    push hl
    ld b,owWidth
    xor a
owTestNext:
    or (hl)
    inc hl
    djnz owTestNext
    pop hl
    ret
owNegative:
    push hl
    ld b,owWidth
    or a
owNegNext:
    ld a,0
    sbc a,(hl)
    ld (hl),a
    inc hl
    djnz owNegNext
    pop hl
    jp pe,tooBig
    ret
owSum:
    ; HL += DE. Exact aliasing is used to double a big number.
    push hl
    ld b,owWidth
    or a
owSumNext:
    ld a,(de)
    adc a,(hl)
    ld (hl),a
    inc hl
    inc de
    djnz owSumNext
    pop hl
    jp pe,tooBig
    ret
owMultiply:
    ; Signed 16-bit multiplier in DE. The source cannot be owSource.
    ld a,d
    or a
    jr nz,owGeneral
    ld a,e
    or a
    jr z,owClear
    dec a
    ret z
owGeneral:
    bit 7,d
    jr z,owPositive
    call owNegative
    ex de,hl
    call negative
    ex de,hl
owPositive:
    push de
    push hl
    ld de,owSource
    call owCopy
    pop hl
    call owClear
    pop de
owTimes:
    srl d
    rr e
    jr nc,owTimesNext
    push de
    ld de,owSource
    call owSum
    pop de
owTimesNext:
    ld a,d
    or e
    ret z
    push de
    push hl
    ld hl,owSource
    ld de,owSource
    call owSum
    pop hl
    pop de
    jr owTimes
owExact:
    call owDivide
    ld a,d
    or e
    jp nz,tooBig
    ret
owDivide:
    call checkStop
    ; Truncate toward zero. Positive modulus of the magnitude in DE.
    ld a,d
    or e
    jp z,badDiv
    ld (owDivBy),de
    push hl
    ld de,owWidth-1
    add hl,de
    ld a,(hl)
    pop hl
    push af
    or a
    call m,owNegative
    ld de,owWidth-1
    add hl,de
    ld de,0
    ld b,owWidth
owQuotByte:
    ld c,8
owQuotBit:
    sla (hl)
    ex de,hl
    adc hl,hl
    push bc
    ld bc,(owDivBy)
    ; 0 <= twice the partial remainder plus this bit < 65536.
    sbc hl,bc
    jr c,owSmall
    ex de,hl
    set 0,(hl)
    jr owQuotNext
owSmall:
    add hl,bc
    ex de,hl
owQuotNext:
    pop bc
    dec c
    jr nz,owQuotBit
    dec hl
    djnz owQuotByte
    inc hl
    pop af
    or a
    ret p
    jp owNegative
owNumber:
    ; Print a nonnegative value, leaving the original intact.
    ld de,owTmp
    call owCopy
    ld hl,owTmp
    ld c,0
owDigit:
    push bc
    ld de,10
    call owDivide
    pop bc
    push de
    inc c
    call owZero
    jr nz,owDigit
    ld b,c
owEmit:
    pop de
    ld a,e
    add a,'0'
    call put
    djnz owEmit
    ret
; For V=P^(r), multiply the recurrence by T=delta*D^(n+1).
; Here r is the multiplicity of the shifted zero, delta clears the
; forcing coefficients and D clears 1/Lr, -L(r+1)/Lr, -L(r+2)/Lr.
; Thus every downward step divides only by a proven small exact divisor.
owGroup:
    ld hl,odBlank
    ld de,osT
    call odEight
    ld hl,odBlank
    ld de,osNow
    call odEight
    ld a,(osRes)
    cp 2
    jr z,owRatios
    or a
    jr nz,owSimple
    ld hl,osL2
    call owRatio
    ld de,osNow
    call odSave
    ld hl,osL1
    jr owFirst
owSimple:
    ld hl,osL2
owFirst:
    call owRatio
    ld de,osT
    call odSave
owRatios:
    ld hl,osInv
    ld b,6
    call owLcm
    ld (owFactor),hl
    ld hl,osInv
    ld b,6
owInteger:
    push bc
    push hl
    call odValue
    push hl
    ld hl,(owFactor)
    call quot
    pop de
    call mul16
    pop de
    ex de,hl
    ld (hl),e
    inc hl
    ld (hl),d
    inc hl
    inc hl
    inc hl
    pop bc
    djnz owInteger
    ld a,(osMax)
    inc a
    add a,a
    ld b,a
    ld hl,osTable
    call owLcm
    ld (owDelta),hl
    ld hl,owUnit
    call owClear
    ld de,(owDelta)
    ld (hl),e
    inc hl
    ld (hl),d
    dec hl
    ld a,(osMax)
    or a
    jr z,owPowerDone
owPowerNext:
    push af
    ld de,(owFactor)
    call owMultiply
    pop af
    dec a
    jr nz,owPowerNext
owPowerDone:
    ; A resonant forcing requires r more integrations. Each divisor
    ; k+1 or (k+1)(k+2) divides (n+r)!.
    ld a,(osRes)
    or a
    jr z,owDenom
    ld de,osMax
    ex de,hl
    add a,(hl)
    ex de,hl
owFactorial:
    push af
    ld e,a
    ld d,0
    call owMultiply
    pop af
    dec a
    jr nz,owFactorial
owDenom:
    ld de,owDen
    call owCopy
    ld hl,owDen
    ld de,(owFactor)
    call owMultiply
    ld hl,owArray
    ld de,owArray+1
    ld bc,owHeads-owArray-1
    ld (hl),0
    ldir
    ld a,(osMax)
owStage:
    ld (owIndex),a
    call owAddress
    ld (owDest),hl
    ld a,(owIndex)
    call osAddress
    push hl
    ld de,owX
    call owForcing
    pop hl
    ld de,4
    add hl,de
    ld de,owY
    call owForcing
    ld hl,osInv
    call owAcc
    ld a,(owIndex)
    ld b,a
    ld a,(osMax)
    cp b
    jr z,owDown
    ld a,b
    inc a
    ld l,a
    ld h,0
    ld (owScale),hl
    call owRight
    ld hl,osT
    call owAcc
    ld a,(owIndex)
    inc a
    ld b,a
    ld a,(osMax)
    cp b
    jr z,owDown
    ld a,b
    inc a
    ld e,a
    ld d,0
    ld hl,(owScale)
    call mul16
    ld (owScale),hl
    ld a,(owIndex)
    add a,2
    call owRight
    ld hl,osNow
    call owAcc
owDown:
    ld a,(owIndex)
    sub 1
    jp nc,owStage
    jp owFinish
owRatio:
    call odLoadL
    ld hl,osInv
    call odLoadR
    call odProduct
    ld hl,odZ
    jp odNegate
owLcm:
    ld de,1
owLcmNext:
    inc hl
    inc hl
    ld c,(hl)
    inc hl
    ld a,(hl)
    inc hl
    push hl
    push bc
    ex de,hl
    ld d,a
    ld e,c
    push de
    call reduce
    pop de
    call mul16
    ex de,hl
    pop bc
    pop hl
    djnz owLcmNext
    ex de,hl
    ret
owAddress:
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,owArray
    add hl,de
    ret
owForcing:
    push de
    push hl
    ld hl,owUnit
    call owCopy
    pop hl
    call odValue
    pop bc
    push hl
    ld h,b
    ld l,c
    call owExact
    pop de
    call owMultiply
    ld a,(osDouble)
    or a
    ret z
    ld d,h
    ld e,l
    jp owSum
owRight:
    call owAddress
    ld de,owX
    ld bc,2*owWidth
    ldir
    ld hl,owX
    call owScaleRight
    ld hl,owY
owScaleRight:
    call owZero
    ret z
    ld de,(owFactor)
    call owExact
    ld de,(owScale)
    jp owMultiply
owAcc:
    ; Complex multiply-add by one Gaussian integer.
    ld de,osPart
    call odEight
    ld de,(osPart)
    ld a,d
    or e
    jr z,owImag
    xor a
    ld hl,owX
    call owAddOne
    ld de,(osPart)
    ld a,owWidth
    ld hl,owY
    call owAddOne
owImag:
    ld hl,(osPart+4)
    ld a,h
    or l
    ret z
    call negative
    ex de,hl
    xor a
    ld hl,owY
    call owAddOne
    ld de,(osPart+4)
    ld a,owWidth
    ld hl,owX
owAddOne:
    push af
    push de
    ld de,owTmp
    call owCopy
    ld hl,owTmp
    pop de
    call owMultiply
    pop af
    ld c,a
    ld b,0
    ld hl,(owDest)
    add hl,bc
    ld de,owTmp
    jp owSum

owFinish:
    xor a
    ld (owFlags),a
    ld a,(osMax)
    ld hl,osRes
    add a,(hl)
    ld (owLimit),a
    ld a,(osMax)
owFinalTerm:
    ld (owIndex),a
    call owAddress
    call owPrimitive
    call owZero
    jr z,owSkipReal
    ld a,(owFlags)
    or 1
    ld (owFlags),a
owSkipReal:
    ld de,owWidth
    add hl,de
    call owPrimitive
    call owZero
    jr z,owSkipImag
    call owNegative
    ld a,(owFlags)
    or 2
    ld (owFlags),a
owSkipImag:
    ld a,(owIndex)
    sub 1
    jr nc,owFinalTerm
    ld a,(owFlags)
    or a
    ret z
    ld hl,(owDelta)
    call owCancel
    ld hl,(owFactor)
    call owCancel
    ld a,(osRes)
    or a
    jr z,owView
    ld a,(owLimit)
owCancelFactorial:
    push af
    ld l,a
    ld h,0
    call owCancel
    pop af
    dec a
    jr nz,owCancelFactorial
    jr owView
owPrimitive:
    ld a,(osRes)
    or a
    ret z
    ld a,(owIndex)
    inc a
    ld e,a
    ld d,0
    call owExact
    ld a,(osRes)
    cp 2
    ret c
    ld a,(owIndex)
    add a,2
    ld e,a
    ld d,0
    jp owExact
owView:
    call owInitial
    ld a,(osPrinted)
    or a
    call nz,plusSign
    ld hl,(osRoot)
    ld a,h
    or l
    jr z,owParent
    ld hl,osExp
    call puts
    ld hl,osRoot
    call osArgument
    ld a,'*'
    call put
owParent:
    ld a,(owFlags)
    cp 3
    call z,bracket
    ld a,(owFlags)
    bit 0,a
    jr z,owSine
    xor a
    ld (osP),a
    call owPoly
    ld a,(owFlags)
    cp 3
    call z,plusSign
owSine:
    ld a,(owFlags)
    bit 1,a
    jr z,owClose
    ld a,1
    ld (osP),a
    call owPoly
owClose:
    ld a,(owFlags)
    cp 3
    call z,endBracket
    ld hl,owDen+1
    ld b,owWidth-1
    xor a
owCheckDen:
    or (hl)
    inc hl
    djnz owCheckDen
    jr nz,owSlash
    ld a,(owDen)
    dec a
    jr z,owDone
owSlash:
    call slash
    ld hl,owDen
    call owNumber
owDone:
    ld a,1
    ld (osPrinted),a
    jp osLineCheck
owPoly:
    call bracket
    xor a
    ld (owByte),a
    ld a,(osMax)
owPolyNext:
    ld (owIndex),a
    call owAddress
    ld a,(osP)
    or a
    jr z,owValue
    ld de,owWidth
    add hl,de
owValue:
    call owZero
    jr z,owPolyDown
    ld (owTerm),hl
    ld de,owWidth-1
    add hl,de
    bit 7,(hl)
    jr z,owPlus
    call minus
    ld hl,(owTerm)
    call owNegative
    jr owAbs
owPlus:
    ld a,(owByte)
    or a
    call nz,plusSign
owAbs:
    ld a,1
    ld (owByte),a
    ld a,(owIndex)
    ld hl,osRes
    add a,(hl)
    ld (owPower),a
    ld hl,(owTerm)
    jr z,owMagnitude
    ld a,(hl)
    dec a
    jr nz,owMagnitude
    inc hl
    ld b,owWidth-1
    xor a
owIsOne:
    or (hl)
    inc hl
    djnz owIsOne
    jr z,owSymbol
    ld hl,(owTerm)
owMagnitude:
    call owNumber
    ld a,(owPower)
    or a
    jr z,owPolyDown
    ld a,'*'
    call put
owSymbol:
    call symbolX
    ld a,(owPower)
    dec a
    jr z,owPolyDown
    ld a,'^'
    call put
    ld a,(owPower)
    ld l,a
    ld h,0
    call number
owPolyDown:
    call osLineCheck
    ld a,(owIndex)
    sub 1
    jp nc,owPolyNext
    call endBracket
    ld a,(osDouble)
    or a
    ret z
    ld a,'*'
    call put
    jp osTrigFactor

; The only possible common prime divisors occur in delta, D and the
; integration factorial. Check each prime against the whole polynomial
; before dividing a single live coefficient.
owCancel:
    ld de,2
owCandidate:
    ld a,h
    or a
    jr nz,owTrial
    ld a,l
    cp 2
    ret c
owTrial:
    push hl
    call divide
    ld a,b
    or c
    jr z,owFound
    or a
    sbc hl,de
    pop hl
    jr c,owLastPrime
    inc de
    jr owCandidate
owFound:
    pop bc
    push hl
    push de
    call owStrip
    pop de
    pop hl
    jr owCandidate
owLastPrime:
    ex de,hl
owStrip:
    ld (owInspect),de
owTryDivide:
    ld hl,owDen
    call owDivisible
    ret nz
    ld hl,owArray
    ld a,(osMax)
    inc a
    add a,a
owInspectValue:
    push af
    call owDivisible
    jr nz,owRefused
    ld de,owWidth
    add hl,de
    pop af
    dec a
    jr nz,owInspectValue
    ld hl,owDen
    ld de,(owInspect)
    call owExact
    ld hl,owArray
    ld a,(osMax)
    inc a
    add a,a
owDivideAll:
    push af
    call owZero
    jr z,owDivideNext
    ld de,(owInspect)
    call owExact
owDivideNext:
    ld de,owWidth
    add hl,de
    pop af
    dec a
    jr nz,owDivideAll
    jr owTryDivide
owRefused:
    pop af
    ret
owDivisible:
    call owZero
    ret z
    push hl
    ld de,owTmp
    call owCopy
    ld hl,owTmp
    ld de,(owInspect)
    call owDivide
    pop hl
    ld a,d
    or e
    ret

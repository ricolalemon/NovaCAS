; Conjugate pairs give 2 Re(C)*cos - 2 Im(C)*sin. Each term stays
; explicit so signs and denominators survive LCD wrapping.
osGrouping = lcd+330
osCosCount = lcd+331
osSinCount = lcd+332
osWriteGroup:
    ; Count the polynomial coefficients per real basis function.
    ; For a single term the direct form is usually easier to read.
    xor a
    ld (osGrouping),a
    ld hl,0
    ld (osCosCount),hl
    ld a,(osMax)
osSurvey:
    push af
    call osAddress
    call odValue
    ld a,h
    or l
    ld hl,osCosCount
    jr z,osSurveySin
    inc (hl)
osSurveySin:
    pop af
    push af
    call osAddress
    ld de,4
    add hl,de
    call odValue
    ld a,h
    or l
    ld hl,osSinCount
    jr z,osSurveyNext
    inc (hl)
osSurveyNext:
    pop af
    sub 1
    jr nc,osSurvey
    ld hl,(osCosCount)
    ld a,h
    add a,l
    cp 2
    jp c,osDirect
    ld hl,(osRoot)
    ld a,h
    or l
    jr nz,osFactored
    ld a,(osDouble)
    or a
    jp z,osDirect
    ld a,(osMax)
    or a
    jp z,osDirect
osFactored:
    ; A shifted group is E*(P*COS+Q*SIN). Write each exponential
    ; and trig factor once even when P and Q have many powers.
    ld a,1
    ld (osGrouping),a
    ld a,(osPrinted)
    or a
    call nz,plusSign
    ld hl,(osRoot)
    ld a,h
    or l
    jr z,osRealPart
    ld hl,osExp
    call puts
    ld hl,osRoot
    call osArgument
    ld a,'*'
    call put
    call osTwoParts
    call nz,bracket
osRealPart:
    ld a,(osCosCount)
    or a
    jr z,osImaginaryPart
    xor a
    ld (osP),a
    call osPolyPart
    call osTwoParts
    call nz,plusSign
osImaginaryPart:
    ld a,(osSinCount)
    or a
    jr z,osFactorEnd
    ld a,1
    ld (osP),a
    call osPolyPart
osFactorEnd:
    ld a,1
    ld (osPrinted),a
    ld hl,(osRoot)
    ld a,h
    or l
    ret z
    call osTwoParts
    ret z
    jp endBracket
osTwoParts:
    ld hl,(osCosCount)
    ld a,h
    or a
    ret z
    ld a,l
    or a
    ret
osPolyPart:
    call bracket
    xor a
    ld (osPrinted),a
    ld a,(osMax)
osPolyNext:
    call osLoadPower
    ld a,(osP)
    or a
    jr nz,osPolySin
    ld hl,odZ
    call odValue
    jr osPolyOne
osPolySin:
    ld hl,odZ+4
    call odValue
    call negative
osPolyOne:
    call osComponent
    ld a,(osK)
    sub 1
    jr nc,osPolyNext
    call endBracket
    ld a,(osDouble)
    or a
    ret z
    ld a,'*'
    call put
    jp osTrigFactor
osLoadPower:
    ld (osK),a
    call osAddress
    ld de,odZ
    call odEight
    jp osPair
osDirect:
    ld a,(osMax)
osDrawNext:
    call osLoadPower
    xor a
    ld (osP),a
    ld hl,odZ
    call odValue
    call osComponent
    ld a,(osDouble)
    or a
    jr z,osDrawLower
    ld a,1
    ld (osP),a
    ld hl,odZ+4
    call odValue
    call negative
    call osComponent
osDrawLower:
    ld a,(osK)
    sub 1
    jr nc,osDrawNext
    ret
osComponent:
    ld a,h
    or l
    ret z
    bit 7,h
    jr z,osPositive
    call minus
    call negative
    jr osAbs
osPositive:
    ld a,(osPrinted)
    or a
    call nz,plusSign
osAbs:
    ld a,1
    ld (osPrinted),a
    xor a
    ld (osSet),a
    push de
    ld a,(osGrouping)
    or a
    ld a,(osK)
    jr nz,osCheckConstant
    ld de,(osRoot)
    or d
    or e
    ld de,(osRoot+4)
    or d
    or e
osCheckConstant:
    or a
    jr z,osShowNum
    ld a,h
    or a
    jr nz,osShowNum
    ld a,l
    dec a
    jr z,osVariable
osShowNum:
    call number
    ld a,1
    ld (osSet),a
osVariable:
    ld a,(osK)
    or a
    jr z,osExponent
    call osGlue
    call symbolX
    ld a,(osK)
    dec a
    jr z,osExponent
    ld a,'^'
    call put
    ld a,(osK)
    ld l,a
    ld h,0
    call number
osExponent:
    ld a,(osGrouping)
    or a
    jr nz,osLast
    ld hl,(osRoot)
    ld a,h
    or l
    jr z,osPeriodic
    call osGlue
    ld hl,osExp
    call puts
    ld hl,osRoot
    call osArgument
osPeriodic:
    ld a,(osDouble)
    or a
    jr z,osLast
    call osGlue
    call osTrigFactor
    jr osLast
osTrigFactor:
    ld a,(osP)
    or a
    ld hl,osCos
    jr z,osAngle
    ld hl,osSin
osAngle:
    call puts
    ld hl,osRoot+4
    jp osArgument
osLast:
    pop de
    call denom
osLineCheck:
    ld a,(oiCaller)
    or a
    ld a,(lines)
    jr z,osCheckOde
    cp 24
    ret c
    jr osOverflow
osCheckOde:
    cp 18
    ret c
osOverflow:
    ld hl,osLong
    jp problem
osGlue:
    ld a,(osSet)
    or a
    ld a,1
    ld (osSet),a
    ret z
    ld a,'*'
    jp put
osArgument:
    call odValue
    bit 7,h
    jr z,osAnglePos
    call minus
    call negative
osAnglePos:
    call magnitude
    call symbolX
    call denom
    jp endBracket
osExp: .db "EXP(",0
osSin: .db "SIN(",0
osCos: .db "COS(",0
osLong: .db "ODE OUTPUT LIMIT",0

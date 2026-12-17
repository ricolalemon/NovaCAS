funSet: .dw funValue,funRoot,funD,funI
functionCards:
    ld hl,funSet
    jp showCards
funValue:
    ld a,(special)
    jr funNamed
funNamed:
    call tToken
    call puts
funArgument:
    call original
    jp endBracket
parens:
    call bracket
    jr funArgument
funRoot:
    ld a,(special)
    cp 4
    jr c,periodic
    cp 5
    jp z,noRoots
    cp 7
    jp z,noRoots
    ld hl,(poly)
    call negative
    ld a,(special)
    cp 4
    jr nz,rootLine
    ld de,(poly+16)
    call add16
rootLine:
    ld de,(poly+2)
    call signDen
    jp frac
periodic:
    ; sin, tan -> u=K*PI. cos -> u=(2K+1)*PI/2.
    call bracket
    ld hl,(poly+16)
    call magnitude
    ld a,(special)
    cp 2
    ld hl,kPi
    jr nz,putPi
    ld hl,oddPi
putPi:
    call puts
    ld hl,(poly)
    call negative
    ld a,h
    or l
    jr z,periodicEnd
    bit 7,h
    call z,plusSign
    call signedNum
periodicEnd:
    call endBracket
    ld de,(poly+2)
    bit 7,d
    jp z,denom
    call slash
    call bracket
    ex de,hl
    call signedNum
    jp endBracket
kPi: .db "K*PI",0
oddPi: .db "(2K+1)*PI/2",0
signDen:
    bit 7,d
    ret z
    call negative
    ex de,hl
    call negative
    ex de,hl
    ret

funD:
    ld hl,(poly+2)
    ld de,(poly+16)
    call reduce
    ld a,(special)
    cp 6
    jr nz,chainSign
    ; sqrt derivative u' / (2 sqrt u). Reduce numerator against 2 first.
    push de
    ld de,2
    call reduce
    ex (sp),hl
    call mul16
    ex de,hl
    pop hl
chainSign:
    ld a,(special)
    cp 2
    call z,negative
    ld a,(special)
    cp 7
    call z,negative
    call prefactor
    ld a,(special)
    cp 1
    jr z,chainCos
    cp 2
    jr z,chainSin
    cp 3
    jr z,chainTan
    cp 4
    jr z,chainLn
    cp 6
    jr z,chainSqrt
    cp 7
    jr z,chainInv
    call funValue
    jr chainDen
chainCos:
    ld a,2
    call funNamed
    jr chainDen
chainSin:
    ld a,1
    call funNamed
    jr chainDen
chainTan:
    ld hl,secSq
    call puts
    call funArgument
    jr chainDen
chainLn:
    ld a,7
    call funNamed
    jr chainDen
chainSqrt:
    ld hl,fInv
    call puts
    call funValue
    call endBracket
    jr chainDen
chainInv:
    call funValue
    ld hl,fSquare
    call puts
chainDen:
    ld de,(den)
    jp denom
secSq: .db "SEC^2(",0

; Reduced signed coefficient in HL/DE. Save denominator until after the term.
prefactor:
    ld (den),de
    bit 7,h
    jr z,scaleAbs
    call minus
    call negative
scaleAbs:
    jp magnitude
funI:
    ld de,(poly+2)
    ld hl,(poly+16)
    call signDen
    call reduce
    ld a,(special)
    cp 6
    jr nz,antiSign
    ; sqrt integral 2/(3*u') * u^(3/2).
    push hl
    ld hl,2
    call reduce
    ex (sp),hl
    ex de,hl
    ex (sp),hl
    call mul16
    pop de
    push de
    ld de,3
    call reduce
    ex (sp),hl
    call mul16
    ex de,hl
    pop hl
antiSign:
    ld a,(special)
    cp 1
    call z,negative
    ld a,(special)
    cp 3
    call z,negative
    call prefactor
    ld a,(special)
    cp 1
    jr z,antiSin
    cp 2
    jr z,antiCos
    cp 3
    jr z,antiTan
    cp 4
    jr z,antiLn
    cp 6
    jr z,antiSqrt
    cp 7
    jr z,antiInv
    call funValue
    jr antiEnd
antiSin:
    ld a,2
    call funNamed
    jr antiEnd
antiCos:
    ld a,1
    call funNamed
    jr antiEnd
antiLn:
    call parens
    call bracket
    call funValue
    call minus
    ld a,'1'
    call put
    call endBracket
    jr antiEnd
antiSqrt:
    call parens
    ld hl,threeHalf
    call puts
    jr antiEnd
antiTan:
    ld hl,lnAbs
    call puts
    ld a,2
    call funNamed
    jr antiClose
antiInv:
    ld hl,lnAbs
    call puts
    call original
antiClose:
    call endBracket
    call endBracket
antiEnd:
    call chainDen
    call plusSign
    ld a,'C'
    jp put
threeHalf: .db "^(3/2)",0

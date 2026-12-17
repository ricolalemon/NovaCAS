; Print ten significant digits, rounded using the next decimal digit.
; Keep E notation for tiny values and large powers of ten.
fyPower = fpScratch
fyCount = fpScratch+1
fyIndex = fpScratch+2
fyDec = fpScratch+3
fyDigits = fpScratch+4
fyTen: .db 0,0,0,0,0,160,131,0
fyLoad:
    call fpLoad
fyShow:
    ld a,(fpAE)
    or a
    jr nz,fySigned
    ld a,'0'
    jp put
fySigned:
    ld a,(fpAS)
    or a
    call nz,minus
    xor a
    ld (fpAS),a
    ld (fyPower),a
fyScaleUp:
    ld a,(fpAE)
    cp 128
    jr nc,fyScaleDown
    ld hl,fyTen
    call fpLoadB
    call fpMul
    ld hl,fyPower
    dec (hl)
    jr fyScaleUp
fyScaleDown:
    ld hl,fyTen
    call fpLoadB
    call fpAbsCmp
    jr c,fyReady
    call fpDiv
    ld hl,fyPower
    inc (hl)
    jr fyScaleDown
fyReady:
    xor a
    ld (fyCount),a
fyNext:
    ld a,(fpAE)
    cp 128
    ld hl,0
    jr c,fySave
    ld b,a
    ld a,143
    sub b
    ld b,a
    ld hl,(fpA+4)
fyTake:
    srl h
    rr l
    djnz fyTake
fySave:
    ld a,(fyCount)
    ld e,a
    ld d,0
    ld b,l
    ld hl,fyDigits
    add hl,de
    ld (hl),b
    cp 10
    jr z,fyRound
    inc a
    ld (fyCount),a
    ld a,b
    call fpSmallB
    call fpSub
    ld hl,fyTen
    call fpLoadB
    call fpMul
    jr fyNext
fyRound:
    ld a,(hl)
    cp 5
    jr c,fyStrip
    ld b,10
fyCarry:
    dec hl
    inc (hl)
    ld a,(hl)
    cp 10
    jr c,fyStrip
    ld (hl),0
    djnz fyCarry
    ld (hl),1
    ld hl,fyPower
    inc (hl)
fyStrip:
    ld b,10
    ld hl,fyDigits+9
fyTrim:
    ld a,(hl)
    or a
    jr nz,fyNonzero
    dec hl
    djnz fyTrim
    ld a,'0'
    jp put
fyNonzero:
    ld a,b
    ld (fyCount),a
    ld a,(fyPower)
    add a,4
    cp 14
    jr nc,fyScientific
    sub 4
    inc a
    jp m,fyLeading
    jr z,fyLeading
    ld (fyDec),a
    xor a
    ld (fyPower),a
    jr fyEmit
fyLeading:
    neg
    ld b,a
    ld a,'0'
    call put
    ld a,'.'
    call put
    inc b
    dec b
    jr z,fyNoLead
fyZeros:
    ld a,'0'
    call put
    djnz fyZeros
fyNoLead:
    xor a
    ld (fyDec),a
    ld (fyPower),a
    jr fyEmit
fyScientific:
    ld a,1
    ld (fyDec),a
fyEmit:
    ld hl,fyDigits
    ld a,(fyCount)
    ld c,a
    ld a,(fyDec)
    ld b,a
fyOut:
    ld a,(hl)
    add a,'0'
    call put
    inc hl
    dec c
    jr z,fyPad
    inc b
    dec b
    jr z,fyOut
    djnz fyOut
    ld a,'.'
    call put
    jr fyOut
fyPad:
    inc b
    dec b
    jr z,fyFinish
    dec b
    jr z,fyFinish
fyTrailing:
    ld a,'0'
    call put
    djnz fyTrailing
fyFinish:
    ld a,(fyPower)
    or a
    ret z
    ld a,'E'
    call put
    ld a,(fyPower)
    ld l,a
    add a,a
    sbc a,a
    ld h,a
    jp signedNum

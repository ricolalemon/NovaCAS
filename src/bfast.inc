; Large factorial. Sieve primes through n, collect the exact exponents
; sum floor(n/p^j), then group the prime factors into words <=9999.
; The product grows monotonically. No decimal conversion or rounding.
bLargeFact:
    ld hl,bTmp
    ld de,bTmp+1
    ld bc,449
    ld (hl),0
    ldir
    ld hl,1
    ld (bCount),hl                 ; pending group
bPrimeNext:
    inc hl
    ld (bArg),hl                   ; p
    ex de,hl
    ld hl,(bFactor)
    or a
    sbc hl,de
    jp c,bLastFactor
    ld hl,bTmp
    add hl,de
    ld a,(hl)
    or a
    jr z,bPrime
    ex de,hl
    jr bPrimeNext
bPrime:
    call checkStop
    ld bc,bTmp+450
bStrike:
    add hl,de
    or a
    sbc hl,bc
    jr nc,bCountPrime
    add hl,bc
    ld (hl),1
    jr bStrike
bCountPrime:
    ld hl,(bFactor)
    ld bc,0
bExponentCount:
    push bc
    call divide
    pop bc
    ld a,h
    or l
    jr z,bPrimeFound
    push hl
    add hl,bc
    ld c,l
    ld b,h
    pop hl
    jr bExponentCount
bPrimeFound:
    ld (bHigh),bc
    ld hl,9999
    call divide
    ld (bRight),hl                 ; safe threshold for multiplication by p
bPrimePower:
    ld hl,(bRight)
    ld de,(bCount)
    or a
    sbc hl,de
    jr nc,bTogether
    ex de,hl
    call bSmallProduct
    ld de,1
bTogether:
    ld hl,(bArg)
    call mul16
    ld (bCount),hl
    ld hl,(bHigh)
    dec hl
    ld (bHigh),hl
    ld a,h
    or l
    jr nz,bPrimePower
    ld hl,(bArg)
    jr bPrimeNext
bLastFactor:
    ld hl,(bCount)
; HL is in [1,9999]. For this multiplier form three pages of radix-100
; products indexed by one digit. a*b+carry < 100*b, hence carry < b.
bSmallProduct:
    call checkStop
    ld de,100
    call divide
    ld d,l
    ld e,c
    ld bc,0
    ld hl,bTable
    xor a
bBuildWide:
    ld (hl),a
    inc h
    ld (hl),c
    inc h
    ld (hl),b
    dec h
    dec h
    add a,e
    cp 100
    jr c,bWideLow
    sub 100
    inc c
bWideLow:
    push af
    ld a,c
    add a,d
    cp 100
    jr c,bWideHigh
    sub 100
    inc b
bWideHigh:
    ld c,a
    inc l
    ld a,l
    cp 100
    jr z,bDoSmall
    pop af
    jr bBuildWide
bDoSmall:
    pop af
    call bLength
    dec hl
    inc l
    ld (bLoops),hl
    push ix
    pop de
    inc de
    inc de
    inc de
    ld bc,0
bWideStep:
    ld a,(de)
    ld l,a
    ld h,bTablePage
    ld a,(hl)
    add a,c
    cp 100
    jr c,bStoreLow
    sub 100
    inc b
bStoreLow:
    ld (de),a
    inc de
    inc h
    ld a,(hl)
    add a,b
    inc h
    ld b,(hl)
    cp 100
    jr c,bStoreMid
    sub 100
    inc b
bStoreMid:
    ld c,a
    ld hl,bLoops
    dec (hl)
    jr nz,bWideStep
    inc hl
    dec (hl)
    jp p,bWideStep
    ld a,b
    or c
    ret z
    call bLength
    inc hl
    ld a,b
    or a
    jr z,bNoUpper
    inc hl
bNoUpper:
    push de
    ld de,bLimit+1
    or a
    sbc hl,de
    jp nc,bOverflow
    add hl,de
    pop de
    ld a,c
    ld (de),a
    ld a,b
    or a
    jp z,bSetLen
    inc de
    ld (de),a
    jp bSetLen

; One convolution row. c is the fixed digit, DE the destination.
; Construct the two-digit product table at run time by repeated
; addition. Small products keep the direct multiply below.
bTableRow:
    push de
    ld hl,bTable
    ld d,0
    ld b,100
    xor a
bBuildRow:
    ld (hl),a
    inc h
    ld (hl),d
    dec h
    inc l
    add a,c
    cp 100
    jr c,bBuiltDigit
    sub 100
    inc d
bBuiltDigit:
    djnz bBuildRow
    pop de
    ld hl,(bRight)
    inc hl
    ld a,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ; Process a possible partial row first, followed by 256-digit rows.
    or a
    jr nz,bRowHasTail
    dec b
bRowHasTail:
    ld c,0
    push bc
    ld b,a
bWideDigit:
    ld a,(de)
    add a,c
    push hl
    ld l,(hl)
    ld h,bTablePage+1
    ld c,(hl)
    dec h
    add a,(hl)
    jr c,bCarryTwice
    cp 100
    jr c,bCarryDone
    cp 200
    jr nc,bCarryTwice
    sub 100
    inc c
    jr bCarryDone
bCarryTwice:
    sub 200
    inc c
    inc c
bCarryDone:
    pop hl
    ld (de),a
    inc de
    inc hl
    djnz bWideDigit
    pop af                       ; A = remaining blocks
    or a
    jp z,bEndDigits
    dec a
    push af
    jr bWideDigit

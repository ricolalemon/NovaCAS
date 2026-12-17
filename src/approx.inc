; When exact rational deflation stalls, look for real roots on [-16,16].
; Sample at half-integers, then bisect sign changes to width 1/256.
; Sign decisions are exact: 13-byte two's-complement Horner at x=m/256,
; |m|<=4096, coefficients <=32767, degree<=7 -> < 101 bits including sign.
; The final decimal is within 0.009 of at least one real root. Unmatched
; roots are explicitly counted, never assumed to be missing or complex.
big    = temp+psize
aux    = big+13
sample = aux+13
indexB = sample+2
signP  = indexB+1
bound  = signP+1
lowB   = bound+2
highB  = lowB+2
signLo = highB+2
miss   = signLo+1

approximate:
    ld a,(deg)
    ld (miss),a
    ld hl,-4096
    ld (bound),hl
    call atDyadic
    ld (signP),a
    or a
    jr nz,nextSample
    ld hl,(bound)
    call emitApprox
nextSample:
    call checkStop
    ld hl,(bound)
    ld (lowB),hl
    ld de,128
    add hl,de
    ld (bound),hl
    ld (highB),hl
    ld a,(signP)
    ld (signLo),a
    call atDyadic
    ld (signP),a
    or a
    jr z,endpoint
    ld b,a
    ld a,(signLo)
    or a
    jr z,scanContinue
    cp b
    jr z,scanContinue
bisect:
    ld hl,(highB)
    ld de,(lowB)
    or a
    sbc hl,de
    ld a,l
    dec a
    jr z,lowerBound
    srl l
    add hl,de
    push hl
    call atDyadic
    pop hl
    or a
    jr z,sampleFound
    ld b,a
    ld a,(signLo)
    cp b
    jr z,liftLow
    ld (highB),hl
    jr bisect
liftLow:
    ld (lowB),hl
    jr bisect
lowerBound:
    ex de,hl
    jr sampleFound
endpoint:
    ld hl,(bound)
sampleFound:
    call emitApprox
    ld a,(miss)
    or a
    ret z
scanContinue:
    ld hl,(bound)
    ld de,4096
    or a
    sbc hl,de
    jr nz,nextSample
    call rootComma
    ld a,(miss)
    add a,'0'
    call put
    ld hl,strPending
    jp puts
emitApprox:
    ld a,(miss)
    dec a
    ld (miss),a
    call rootComma
    ld a,'%'             ; approximate glyph
    call put
    bit 7,h
    jr z,decimal
    call minus
    call negative
decimal:
    ld a,h
    push af
    ld h,0
    ld de,100
    call mul16
    ld de,128
    add hl,de
    ld c,h
    pop af
    ld l,a
    ld h,0
    ld a,c
    cp 100
    jr nz,integerPart
    inc hl
    ld c,0
integerPart:
    call number
    ld a,'.'
    call put
    ld l,c
    ld h,0
    ld de,10
    call divide
    ld a,l
    add a,'0'
    call put
    ld a,c
    add a,'0'
    jp put

; HL = signed numerator. A = 0, 1, 2 for zero, positive, negative.
atDyadic:
    ld (sample),hl
    call wipeBig
    ld a,(deg)
    ld (indexB),a
hornerBig:
    ld a,(indexB)
    ld b,a
    add a,a
    ld e,a
    ld d,0
    ld hl,poly+psize
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    ld a,(sample+1)
    bit 7,a
    jr z,bigCoeff
    bit 0,b
    call nz,negative
bigCoeff:
    ex de,hl
    ld a,(deg)
    sub b
    ld c,a
    ld b,0
    ld hl,big
    add hl,bc
    ld a,11
    sub c
    ld b,a
    ld a,d
    rla
    sbc a,a
    ld c,a              ; extension of signed coefficient
    ld a,(hl)
    add a,e
    ld (hl),a
    inc hl
    ld a,(hl)
    adc a,d
    ld (hl),a
    inc hl
signExtend:
    ld a,(hl)
    adc a,c
    ld (hl),a
    inc hl
    djnz signExtend
    ld hl,indexB
    ld a,(hl)
    or a
    jr z,signBig
    dec (hl)
    call timesSample
    jr hornerBig
signBig:
    ld hl,big+12
    ld a,2
    bit 7,(hl)
    ret nz
    ld b,13
    xor a
signBits:
    or (hl)
    dec hl
    djnz signBits
    ret z
    ld a,1
    ret
wipeBig:
    ld hl,big
    ld bc,12
    jp fillZero
timesSample:
    ld hl,big
    ld de,aux
    ld bc,13
    ldir
    call wipeBig
    ld hl,(sample)
    call absolute
    ld d,h
    ld e,l
    ; Coarse samples divisible by 256 save eight shifts.
    ld a,e
    or a
    jr nz,wideBits
    ld a,d
    or a
    ret z
    ld e,d
    ld d,0
    ld hl,aux+11
    push de
    ld de,aux+12
    ld bc,12
    lddr
    xor a
    ld (aux),a
    pop de
wideBits:
    srl d
    rr e
    jr nc,wideMore
    push de
    ld de,aux
    ld hl,big
    ld b,13
    or a
wideAdd:
    ld a,(de)
    adc a,(hl)
    ld (hl),a
    inc de
    inc hl
    djnz wideAdd
    pop de
wideMore:
    ld a,d
    or e
    ret z
    ld hl,aux
    ld b,13
wideShift:
    rl (hl)
    inc hl
    djnz wideShift
    jr wideBits

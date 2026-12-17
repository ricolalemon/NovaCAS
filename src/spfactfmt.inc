; The factors are exact, but a nonlinear residual can have further
; factorizations. Keep the residual inside the product and flag it.
svItem = lcd+394
svPrinted = lcd+396
svRow = lcd+397
svSub = lcd+398
svFact:
    ld hl,svFacLabel
    call puts
    xor a
    ld (svPrinted),a
    ld (svRow),a
    ld hl,(spSize)
    ld a,h
    or l
    jr nz,svHasTerms
    ld a,'0'
    call put
    jr svFacEnd
svHasTerms:
    ld hl,spContent
    call svUnit
    jr z,svFactors
    ld hl,spContent
    ld de,spTmp
    ld bc,7
    ldir
    xor a
    ld (svSeen),a
    inc a
    ld (svPrinted),a
    call svWrite
svFactors:
    ld hl,spFactors
svNextFactor:
    ld (svItem),hl
    ld a,(svRow)
    ld hl,spFcount
    cp (hl)
    jr z,svResidual
    ld hl,(svItem)
    ld de,4
    add hl,de
    ld a,(hl)
    or a
    call nz,svAffine
    ld hl,svRow
    inc (hl)
    ld hl,(svItem)
    ld de,spStride
    add hl,de
    jr svNextFactor
svResidual:
    ld hl,(spSize)
    ld de,7
    or a
    sbc hl,de
    jr nz,svRemains
    ld hl,(svBegin)
    call svUnit
    jr nz,svRemains
    ld a,(svPrinted)
    or a
    jr nz,svFacEnd
    ld a,'1'
    call put
svFacEnd:
    call newline
    jp svGuards
svRemains:
    ld a,(svPrinted)
    or a
    jr z,svNoBracket
    call svOpen
    call svInline
    call endBracket
    jr svNote
svNoBracket:
    call svInline
svNote:
    call newline
    ld hl,svResidualLabel
    call puts
    jr svFacEnd
svUnit:
    ld de,svOne
    ld b,7
svUnitByte:
    ld a,(de)
    cp (hl)
    ret nz
    inc de
    inc hl
    djnz svUnitByte
    ret
svOpen:
    ld a,(svPrinted)
    or a
    jr z,svOpenFirst
    ld a,'*'
    call put
svOpenFirst:
    ld a,1
    ld (svPrinted),a
    jp bracket
svAffine:
    call svOpen
    xor a
    ld (svSeen),a
svAffineTerm:
    ld (svSub),a
    ld e,a
    ld d,0
    ld hl,(svItem)
    add hl,de
    ld a,(hl)
    or a
    jr z,svAffineSkip
    ld (spNum),a
    add a,a
    sbc a,a
    ld (spNum+1),a
    ld hl,1
    ld (spDen),hl
    dec hl
    ld (spTmp),hl
    ld (spTmp+1),hl
    ld a,e
    cp 3
    jr z,svAffineOut
    ld hl,(svItem)
    ld bc,5
    add hl,bc
    add hl,de
    ld a,(hl)
    ld hl,spTmp
    add hl,de
    ld (hl),a
svAffineOut:
    call svWrite
svAffineSkip:
    ld a,(svSub)
    inc a
    cp 4
    jr c,svAffineTerm
    call endBracket
    ld hl,(svItem)
    ld de,4
    add hl,de
    ld a,(hl)
    dec a
    ret z
    inc a
    ld l,a
    ld h,0
    ld a,'^'
    call put
    jp number
svOne: .db 0,0,0,1,0,1,0
svFacLabel: .db "FAC=",0
svResidualLabel: .db "REST MAY FACTOR",0

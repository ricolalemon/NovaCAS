; Second-pass polynomial identity for additive factors in F and dU.
; Scratch lives inside the current overlay, below the resident tree
; code, separate from the factor map, integration stack and input.
uNorm = sFence-73
uShift = uNorm+1
uTail = uNorm+2
uFuel = uNorm+4
uLead = uNorm+5
uLow = uNorm+6
uContent = uNorm+7
uCoeff = sFence-64
uSumAtom:
    ld hl,uNorm
    ld a,(hl)
    cp 2
    jr z,uNormal
    ld (hl),1
    jp uAtom
uNormal:
    ld hl,-(uPending+16+56)
    add hl,sp
    jp nc,tooDeep
    pop af
    push de
    push af
    call uContains
    jr nz,uFreeSum
    pop af
    pop de
    jp uStore
uFreeSum:
    pop af
    call uPoly
    pop de
    push af
    ; P(X) = sign * content * X^low * primitive(X). Apply every
    ; factor with the original signed multiplicity, even in divisors.
    ld a,(uLead)
    bit 7,a
    jr z,uMagnitudeOnly
    ld a,d
    and 1
    ld hl,uSign
    xor (hl)
    ld (hl),a
uMagnitudeOnly:
    ld bc,(uContent)
    push de
    call tConst
    pop de
    call uStore
    ld a,(uLow)
    or a
    jr z,uDoneNorm
    ld b,a
uAddPower:
    push bc
    ld a,4
    call uStore
    pop bc
    djnz uAddPower
uDoneNorm:
    ; The primitive factor is 1 or an additive expression. Store it
    ; directly to avoid running the normalizer recursively.
    pop af
    jp uStore

uPoly:
    push af
    xor a
    ld (uShift),a
    ld (uFuel),a
    ld hl,0
    ld (uTail),hl
    ld hl,uCoeff
    ld de,uCoeff+1
    ld bc,63
    ld (hl),a
    ldir
    pop af
    ld de,1
    call uCollect
    ; Content, leading sign and lowest power in a single descending scan.
    ld hl,uCoeff+63
    ld b,32
    ld de,0
uGCDScan:
    ld a,(hl)
    dec hl
    ld c,(hl)
    dec hl
    push hl
    ld h,a
    ld l,c
    or c
    jr z,uGCDEnd
    ld a,d
    or e
    jr nz,uNotLeading
    ld a,h
    ld (uLead),a
uNotLeading:
    ld a,b
    dec a
    ld (uLow),a
    push bc
    call absolute
    call gcd
    ex de,hl
    pop bc
uGCDEnd:
    pop hl
    djnz uGCDScan
    ld a,d
    or e
    jp z,tNo
    ld (uContent),de
    ; Rebuild high degree first. Generate identical, interned handles
    ; for any two supported sums having the same coefficient vector.
    ld hl,uCoeff+63
    ld b,32
    ld c,0
uScan:
    ld d,(hl)
    dec hl
    ld e,(hl)
    dec hl
    ld a,d
    or e
    jr z,uSkip
    push hl
    push bc
    push de
    push de
    ld a,(uLow)
    ld c,a
    ld a,b
    dec a
    sub c
    ld b,0
    ld c,a
    call tConst
    ld c,a
    ld b,4
    ld a,'^'
    call tMake
    pop hl
    push af
    ld de,(uContent)
    call absolute
    call quot
    ld b,h
    ld c,l
    call tConst
    pop de
    ld b,a
    ld c,d
    ld a,'*'
    call tMake
    pop de
    ld hl,uLead
    ld c,a
    ld a,d
    xor (hl)
    ld d,a
    ld a,c
    pop bc
    push bc
    ld b,c
    ld c,a
    bit 7,d
    ld a,'+'
    jr z,uPositive
    ld a,'-'
uPositive:
    call tMake
    pop bc
    ld c,a
    pop hl
uSkip:
    djnz uScan
    ld a,c
    ret

; A indexes a node, DE is a signed, checked multiplier. Do not expand
; partial expressions or approximate missing high coefficients.
uCollect:
    call checkStop
    ld hl,-(uPending+16+32)
    add hl,sp
    jp nc,tooDeep
    ld hl,uFuel
    dec (hl)
    jp z,tNo
    push de
    call tGet
    pop de
    jr z,uInteger
    cp 'X'
    jr z,uLinear
    cp '^'
    jr z,uPowX
    cp '*'
    jr z,uScaleTerm
    cp '+'
    jr z,uSigned
    cp '-'
    jp nz,tNo
uSigned:
    push af
    push bc
    push de
    ld hl,(uTail)
    push hl
    ld a,(uShift)
    push af
    ld a,b
    call uCollect
    pop af
    ld (uShift),a
    pop hl
    ld (uTail),hl
    pop de
    pop bc
    pop af
    cp '-'
    jr nz,uRight
    ex de,hl
    call negative
    ex de,hl
uRight:
    ld a,c
    jr uCollect
uScaleTerm:
    ; Persistent list of pending factors on the private stack. A sum
    ; traverses the same tail independently for each of its branches.
    ld hl,(uTail)
    push hl
    push bc
    ld hl,0
    add hl,sp
    ld (uTail),hl
    ld a,b
    call uCollect
    pop bc
    pop bc
    ret
uInteger:
    ld h,b
    ld l,c
    call mul16
    ex de,hl
    xor a
    jr uAddTerm
uPowX:
    ld a,b
    cp 4
    jp nz,tNo
    push de
    ld a,c
    call tGet
    pop de
    jp nz,tNo
    ld a,b
    or a
    jp nz,tNo
    ld a,c
    cp 32
    jp nc,tNo
    jr uAddTerm
uLinear:
    ld a,1
uAddTerm:
    ld hl,uShift
    add a,(hl)
    cp 32
    jp nc,tNo
    ld (hl),a
    ld hl,(uTail)
    ld a,h
    or l
    jr z,uEndTerm
    ld a,(hl)
    inc hl
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    ld (uTail),bc
    jp uCollect
uEndTerm:
    ld a,(uShift)
    add a,a
    ld b,0
    ld c,a
    ld hl,uCoeff
    add hl,bc
    ld c,(hl)
    inc hl
    ld b,(hl)
    push hl
    ld h,b
    ld l,c
    call add16
    pop de
    ex de,hl
    ld (hl),d
    dec hl
    ld (hl),e
    ret

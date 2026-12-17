; Exact initial data for large particular solutions. Store a signed
; sum of fractions for each offset, without multiplying denominators
; from unrelated harmonics. The DAG backup is needed only by ordinary
; integrals, so it can hold these two short lists during an IVP.
owSaveIV:
    ld a,(odIV)
    or a
    ret z
    ld hl,odU
    ld de,osBackup
    jp odEight
owStartIV:
    ld a,(odIV)
    or a
    ret z
    ld hl,osBackup
    ld de,odU
    call odEight
    ld a,2
    ld (odIV),a
    xor a
    ld (owA),a
    ld (owA+1),a
    ld (owB),a
    ld (owB+1),a
    ret
owInitial:
    ld a,(odIV)
    or a
    ret z
    ld a,(osRes)
    cp 2
    ret z
    or a
    jr nz,owResonant
    ld hl,owArray
    ld de,owDen
    ld ix,owA
    call owPush
    ld hl,(odA)
    ld a,h
    or l
    ret z
    ; P'(0) = P1 + alpha P0 + beta Q0, with Q the real
    ; coefficient of sin(beta X), already negated by owFinish.
    ld hl,osRoot
    ld b,2
    call owLcm
    ld (owScale),hl
    ld hl,owArray+(2*owWidth)
    ld de,owX
    call owCopy
    ld hl,owX
    ld (owDest),hl
    ld de,(owScale)
    call owMultiply
    ld hl,osRoot
    call owVelocity
    ld hl,owArray
    xor a
    call owAddOne
    ld hl,osRoot+4
    call owVelocity
    ld hl,owArray+owWidth
    xor a
    call owAddOne
    ld hl,owDen
    ld de,owUnit
    call owCopy
    ld de,(owScale)
    ld hl,owUnit
    call owMultiply
    ld hl,owX
    ld de,owUnit
    jr owBTerm
owResonant:
    ld hl,(odA)
    ld a,h
    or l
    ret z
    ld hl,owArray
    ld de,owDen
owBTerm:
    ld ix,owB
    jr owPush
owVelocity:
    call odValue
    push hl
    ld hl,(owScale)
    call quot
    pop de
    call mul16
    ex de,hl
    ret
owPush:
    call owZero
    ret z
    ld (owTerm),de
    ld de,owY
    call owCopy
    ; Format at most 80 characters into the now idle coefficient
    ; table. The protected output cursor is restored before any copy.
    ld hl,(outptr)
    push hl
    ld hl,(col)
    push hl
    ld hl,lcd
    ld (outptr),hl
    ld hl,0
    ld (col),hl
    ld a,(owY+owWidth-1)
    or a
    jp p,owMinusOffset
    call plusSign
    ld hl,owY
    call owNegative
    jr owOffsetValue
owMinusOffset:
    call minus
owOffsetValue:
    ld hl,owY
    call owNumber
    ld hl,(owTerm)
    ld a,(hl)
    dec a
    jr nz,owFraction
    inc hl
    ld b,owWidth-1
    xor a
owOne:
    or (hl)
    inc hl
    djnz owOne
    jr z,owAppend
owFraction:
    call slash
    ld hl,(owTerm)
    call owNumber
owAppend:
    ld hl,(outptr)
    ld de,lcd
    or a
    sbc hl,de
    ld b,h
    ld c,l
    pop hl
    ld (col),hl
    pop hl
    ld (outptr),hl
    ld a,(ix+0)
    ld e,a
    ld d,0
    add a,c
    cp 127
    jp nc,osOverflow
    ld (ix+0),a
    push ix
    pop hl
    add hl,de
    inc hl
    ex de,hl
    ld hl,lcd
    ldir
    xor a
    ld (de),a
    ret
owIVReturn:
    call newline
    ld a,'A'
    call tag
    ld hl,odU
    ld de,owA+1
    call owIVStart
    call newline
    ld hl,(odA)
    ld a,h
    or l
    jr z,owIVCheck
    ld a,'B'
    call tag
    ld hl,odV
    ld de,owB+1
    call owIVStart
    call newline
owIVCheck:
    jp osLineCheck

; If a nonempty correction follows an initial zero, drop the leading
; "0+" or the zero before a negative correction. Keep a lone zero.
owIVStart:
    push de
    call odValue
    ld a,h
    or l
    jr nz,owShowInitial
    pop hl
    ld a,(hl)
    or a
    jr z,owOnlyZero
    cp '+'
    jp nz,puts
    inc hl
    jp puts
owOnlyZero:
    ld a,'0'
    jp put
owShowInitial:
    call frac
    pop hl
    jp puts

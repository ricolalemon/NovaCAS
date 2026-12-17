; If the full primitive is longer than all remaining rows, look for
; genuine parity across the groups. For f=f+(X)+s*f+(-X), one needs
; only an antiderivative G of the positive-real-exponent part. Every
; conjugate coefficient is matched, including its denominator.
owReflect:
    ld a,(odN)
    or a
    jp z,osOverflow
    xor a
    ld (owParity),a
    call owCheck
    jr nc,owRemove
    ld a,1
    ld (owParity),a
    call owCheck
    jp c,osOverflow
owRemove:
    ld hl,osTerms
    ld a,(odN)
    ld b,a
    ld de,odTerm
owHide:
    push hl
    inc hl
    inc hl
    bit 7,(hl)
    pop hl
    jr z,owKeep
    ld (hl),$ff
owKeep:
    add hl,de
    djnz owHide
    ld hl,owG
    call puts
    ld a,(owParity)
    or a
    ld a,'-'
    jr z,owShowS
    ld a,'+'
owShowS:
    call put
    ld hl,owGNeg
    call puts
    call newline
    ld hl,owG
    call puts
    jp equals
owG: .db "G(X)",0
owGNeg: .db "G(-X)+C",0
owCheck:
    ld hl,osTerms
    ld a,(odN)
    ld b,a
owMirrorOne:
    push bc
    push hl
    ld bc,odTerm
    ld de,owTmp
    ldir
    ld hl,(owTmp+1)
    ld a,h
    or l
    jr z,owUnpaired
    ld hl,owTmp+1
    call odOpposite
    ld hl,owTmp+13
    call odOpposite
    ld a,(owParity)
    ld hl,owTmp
    xor (hl)
    and 1
    ld hl,owTmp+9
    call nz,odNegate
    ld a,(odN)
    ld c,a
    ld hl,osTerms
owSeekPartner:
    push hl
    ld de,owTmp
    ld b,odTerm
owCheckByte:
    ld a,(de)
    cp (hl)
    jr nz,owDifferent
    inc hl
    inc de
    djnz owCheckByte
    pop hl
    pop hl
    pop bc
    ld de,odTerm
    add hl,de
    djnz owMirrorOne
    or a
    ret
owDifferent:
    pop hl
    ld de,odTerm
    add hl,de
    dec c
    jr nz,owSeekPartner
owUnpaired:
    pop hl
    pop bc
    scf
    ret

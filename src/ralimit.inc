; A proper tail with degree gap >=2 has no log divergence. All
; denominators are monic so the constant at infinity from logarithms
; vanishes as well. The surviving terms are +/- pi/2 from atan.
raInfinity = lcd+326
raCompute:
    xor a
    ld (raInfinity),a
    call raBuild
    ld a,(riQuartic)
    or a
    call nz,rbQuartic
    ld a,(riVia)
    cp riDefinite
    ret nz
    ld a,(dfPolicy)
    bit 0,a
    jr z,raUpper
    ld a,(dfLoN+1)
    call raSignedInfinity
    ld (dfAtLo),a
raUpper:
    ld a,(dfPolicy)
    bit 1,a
    ret z
    ld a,(dfHiN+1)
    call raSignedInfinity
    ld (dfAtHi),a
    ret
raSignedInfinity:
    bit 7,a
    ld a,(raInfinity)
    ret z
    jp mkNegate
raRecordLimit:
    ld a,(riVia)
    cp riDefinite
    ret nz
    ld a,(dfPolicy)
    or a
    ret z
    ld a,(raSum)
    push af
    ld a,(raInfinity)
    ld (raSum),a
    ld a,(raRad)
    ld (raDen),a
    call mkPi
    push af
    ld hl,raV
    call raLoad
    call raHalf
    pop af
    call raDivide
    ld a,(raSum)
    ld (raInfinity),a
    pop af
    ld (raSum),a
    ret

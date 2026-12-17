; Output constructors used by sums, products and finite differences.
; Pull a leading minus sign out of a product or the right summand.
seSign:
    push af
    call tGet
    cp '-'
    jr nz,sePositive
    inc b
    dec b
    jr nz,sePositive
    pop af
    ld a,c
    scf
    ret
sePositive:
    pop af
    or a
    ret
seTimes:
    or a
    ret z
    inc b
    dec b
    jr z,seZero
    push bc
    call seSign
    pop bc
    jp nc,mkTimes
    call mkTimes
    jp mkNegate
seZero:
    xor a
    ret
sePlus:
    push bc
    call seSign
    pop bc
    jr c,seSubtract
seAdd:
    ld c,a
    ld a,'+'
    jp tMake
seMinus:
    push bc
    call seSign
    pop bc
    jr c,seAdd
seSubtract:
    ld c,a
    ld a,'-'
    jp tMake
seInc:
    ld b,a
    ld a,1
    call sePlus
    jp wFold
sePower:
    or a
    jr nz,seExponent
    ld a,1
    ret
seExponent:
    ld c,a
    ld a,'^'
    jp tMake
seStart:
    ld a,'Y'
    jp tag
sePrint:
    call tOutput
    jp newline
seInf:
    ld hl,seDiverges
    call puts
    jp newline
seDiverges: .db "DIVERGES",0

; Minimal leading monomials are unique. The tail of each survivor
; is reduced by all the other generators. Emit the reduced basis
; in descending lexicographic order.
gbDisplayBasis:
    call clearRows
    xor a
    ld (gbNumber),a
    ld a,(gbCount)
    or a
    jr nz,gbSelect
    ld hl,gbEmpty
    call puts
    jp newline
gbEmpty: .db "G1=0",0
gbSelect:
    xor a
gbMinimal:
    ld (gbSkip),a
    call gbFetch
    ld (gbTerm),hl
    call gbFind
    ld a,0
    adc a,0
    ld b,a
    ld a,(gbSkip)
    call gbBit
    ld (hl),b
    inc a
    ld hl,gbCount
    cp (hl)
    jr c,gbMinimal
gbChoose:
    ld a,255
    ld (gbChoice),a
    xor a
gbCheck:
    ld (gbPosition),a
    call gbBit
    ld a,(hl)
    or a
    jr nz,gbAdvance
    ld a,(gbPosition)
    call gbFetch
    push hl
    ld a,(gbChoice)
    inc a
    jr z,gbPick
    ld de,(gbBest)
    ld b,3
gbLex:
    ld a,(de)
    cp (hl)
    jr c,gbPick
    jr nz,gbSmaller
    inc hl
    inc de
    djnz gbLex
    jp gbLarge
gbPick:
    pop hl
    ld (gbBest),hl
    ld a,(gbPosition)
    ld (gbChoice),a
    jr gbAdvance
gbSmaller:
    pop hl
gbAdvance:
    ld a,(gbPosition)
    inc a
    ld hl,gbCount
    cp (hl)
    jr c,gbCheck
    ld a,(gbChoice)
    cp 255
    jr z,gbCapacity
    ld (gbSkip),a
    ld (gbDiv),a
    call gbBit
    inc (hl)
    call gbBegin
    ld hl,0
    ld (spQuot),hl
    ld (spQuot+2),hl
    inc hl
    ld (spQuot+3),hl
    ld (spQuot+5),hl
    call gbAccumulate
    call gbReduce
    ld a,'G'
    call put
    ld hl,gbNumber
    inc (hl)
    ld l,(hl)
    ld h,0
    call number
    call equals
    call gbShow
    jp gbChoose
gbBit:
    ld l,a
    ld h,0
    ld de,gbUsed
    add hl,de
    ret
gbCapacity:
    ld a,(lines)
    cp 25
    jp nc,gbLarge
    ret
gbShow:
    xor a
    ld (svSeen),a
    ld (svCount),a
    ld hl,0
    ld (svDegree),hl
    ld hl,(spOut)
gbPrint:
    push ix
    pop de
    or a
    sbc hl,de
    jr z,gbFinish
    add hl,de
    call spLoad
    push hl
    call svWrite
    pop hl
    jr gbPrint
gbFinish:
    ld a,(svSeen)
    or a
    jp nz,newline
    ld a,'0'
    call put
    jp newline

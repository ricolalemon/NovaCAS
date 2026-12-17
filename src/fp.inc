; A and B are volatile 48-bit registers. IX points to the first
; unused slot of the expression stack. Arithmetic never uses IY.
fpLoad:
    ld de,fpA
    jr fpCopy
fpLoadB:
    ld de,fpB
    jr fpCopy
fpStore:
    ld hl,fpA
fpCopy:
    ld bc,8
    ldir
    ret
fpPush:
    push hl
    push ix
    pop hl
    ld de,endout-7
    or a
    sbc hl,de
    jp nc,tooDeep
    push ix
    pop de
    call fpStore
    push de
    pop ix
    pop hl
    ret
fpPop:
    ld de,-8
    add ix,de
    push ix
    pop hl
    jr fpLoadB
fpSave:
    ld de,fpT
    jr fpStore
fpSwap:
    call fpSave
    ld hl,fpB
    call fpLoad
    ld hl,fpT
    jr fpLoadB
fpSquare:
    ld hl,fpA
    call fpLoadB
    jp fpMul
fpRecip:
    ld hl,fpA
    call fpLoadB
    call fpOne
    jp fpDiv
fpAbs:
    xor a
    ld (fpAS),a
    ret
fpNeg:
    ld a,(fpAE)
    or a
    ret z
    ld hl,fpAS
    ld a,(hl)
    xor $80
    ld (hl),a
    ret
fpTwice:
    ld hl,fpAE
    ld a,(hl)
    or a
    ret z
    inc (hl)
    ret nz
    jp tooBig
fpHalf:
    ld hl,fpAE
    ld a,(hl)
    or a
    ret z
    dec (hl)
    ret nz
    jp tooBig
fpOne:
    ld hl,fpConst1
    jp fpLoad
fpClear:
    ld hl,fpConst0
    jp fpLoad
fpConst0: .db 0,0,0,0,0,0,0,0
fpConst1: .db 0,0,0,0,0,128,128,0
; Construct a signed integer (including the full signed 16-bit range).
fpInt:
    ld a,h
    and $80
    ld (fpAS),a
    call absolute
fpUnsigned:
    ld a,h
    or l
    jr z,fpClear
    ld a,143
fpShiftInt:
    bit 7,h
    jr nz,fpIntReady
    add hl,hl
    dec a
    jr fpShiftInt
fpIntReady:
    ld (fpA+4),hl
    ld (fpAE),a
    ld hl,0
    ld (fpA),hl
    ld (fpA+2),hl
    ret
fpUnsignedB:
    ld a,h
    or l
    jr z,fpZeroB
    ld a,143
fpShiftB:
    bit 7,h
    jr nz,fpIntB
    add hl,hl
    dec a
    jr fpShiftB
fpIntB:
    ld (fpB+4),hl
    ld (fpBE),a
    ld hl,0
    ld (fpB),hl
    ld (fpB+2),hl
    xor a
    ld (fpBS),a
    ret
fpZeroB:
    ld hl,fpConst0
    jp fpLoadB
fpSmallB:
    ld l,a
    ld h,0
    jr fpUnsignedB

; Signed comparison returns Z on equality, carry when A is less.
fpCompare:
    ld a,(fpAS)
    ld b,a
    ld a,(fpBS)
    cp b
    ret nz
    bit 7,b
    jp z,fpAbsCmp
    call fpAbsCmp
    ret z
    ccf
    ret
fpAbsCmp:
    ld hl,fpBE
    ld a,(fpAE)
    cp (hl)
    ret nz
fpCmpMant:
    ld hl,fpB+5
    ld a,(fpA+5)
    cp (hl)
    ret nz
    dec hl
    ld a,(fpA+4)
    cp (hl)
    ret nz
    dec hl
    ld a,(fpA+3)
    cp (hl)
    ret nz
    dec hl
    ld a,(fpA+2)
    cp (hl)
    ret nz
    dec hl
    ld a,(fpA+1)
    cp (hl)
    ret nz
    dec hl
    ld a,(fpA)
    cp (hl)
    ret
fpSub:
    ld a,(fpBE)
    or a
    ret z
    ld hl,fpBS
    ld a,(hl)
    xor $80
    ld (hl),a
fpAdd:
    call fpAbsCmp
    call c,fpSwap
    ld a,(fpBE)
    or a
    ret z
    ld hl,fpAE
    ld a,(hl)
    ld hl,fpBE
    sub (hl)
    cp 50
    ret nc
    ld b,a
    xor a
    ld (fpBG),a
    inc b
    dec b
    jr z,fpAligned
fpAlign:
    ld hl,fpB+5
    srl (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    ; Sticky bit keeps a subtracted tail from looking like an
    ; exact half unit at the last retained position.
    jr nc,fpAlignNext
    set 0,(hl)
fpAlignNext:
    djnz fpAlign
fpAligned:
    ld a,(fpAS)
    ld hl,fpBS
    cp (hl)
    jr nz,fpDifference
    ld hl,(fpA)
    ld de,(fpB)
    add hl,de
    ld (fpA),hl
    ld hl,(fpA+2)
    ld de,(fpB+2)
    adc hl,de
    ld (fpA+2),hl
    ld hl,(fpA+4)
    ld de,(fpB+4)
    adc hl,de
    ld (fpA+4),hl
    jr c,fpAddCarry
    ld a,(fpBG)
    jp fpRound
fpAddCarry:
    ld hl,fpAE
    inc (hl)
    jp z,tooBig
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    jp fpRoundCarry
fpDifference:
    ld hl,fpBG
    xor a
    sub (hl)
    ld (fpAG),a
    call fpSubMant
    ld a,(fpA+5)
    bit 7,a
    jr nz,fpSettled
    ld hl,fpA+4
    ld b,6
fpCancelCheck:
    or (hl)
    dec hl
    djnz fpCancelCheck
    jp z,fpClear
fpRenorm:
    ld hl,fpAE
    dec (hl)
#ifdef FP_SOLVE_TINY
    jp z,fpClear
#else
    jp z,tooBig
#endif
    ld hl,fpAG
    sla (hl)
    call fpShiftA
    bit 7,h
    jr z,fpRenorm
fpSettled:
    ld a,(fpAG)
    jp fpRound
fpSubMant:
    ld hl,(fpA)
    ld de,(fpB)
    sbc hl,de
    ld (fpA),hl
    ld hl,(fpA+2)
    ld de,(fpB+2)
    sbc hl,de
    ld (fpA+2),hl
    ld hl,(fpA+4)
    ld de,(fpB+4)
    sbc hl,de
    ld (fpA+4),hl
    ret
fpShiftA:
    ld hl,(fpA)
    adc hl,hl
    ld (fpA),hl
    ld hl,(fpA+2)
    adc hl,hl
    ld (fpA+2),hl
    ld hl,(fpA+4)
    adc hl,hl
    ld (fpA+4),hl
    ret

fpInit:
    ld hl,0
    ld (fpR),hl
    ld (fpR+2),hl
    ld (fpR+4),hl
    ld a,(fpAS)
    ld hl,fpBS
    xor (hl)
    ld (fpAS),a
    ld a,(fpAE)
    ld l,a
    ld h,0
    ld a,(fpBE)
    ld e,a
    ld d,0
    ret
; Shift-add to a 96-bit product R:B. The bit following the leading
; 48 significant bits rounds the output.
fpMul:
    ld a,(fpAE)
    or a
    ret z
    ld a,(fpBE)
    or a
    jp z,fpClear
    call fpInit
    add hl,de
    ld de,-128
    add hl,de
    ld (fpE),hl
    ld b,48
fpMulBits:
    ld a,(fpB)
    rrca
    jr nc,fpMulDown
    ld hl,(fpR)
    ld de,(fpA)
    add hl,de
    ld (fpR),hl
    ld hl,(fpR+2)
    ld de,(fpA+2)
    adc hl,de
    ld (fpR+2),hl
    ld hl,(fpR+4)
    ld de,(fpA+4)
    adc hl,de
    ld (fpR+4),hl
fpMulDown:
    ld hl,fpR+5
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    ld hl,fpB+5
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    dec hl
    rr (hl)
    djnz fpMulBits
    ld a,(fpR+5)
    bit 7,a
    jr z,fpNormalizeProduct
    ld hl,(fpE)
    inc hl
    ld (fpE),hl
    ld a,(fpB+5)
    jp fpFinish
fpNormalizeProduct:
    ld a,(fpB+5)
    add a,a
    push af
    call fpShiftR
    pop af
    jp fpFinish

; Restoring division, one leading bit followed by 47 fraction bits
; and a final half-unit test against the unrounded remainder.
fpDiv:
    ld a,(fpBE)
    or a
    jp z,badDiv
    ld a,(fpAE)
    or a
    ret z
    call fpInit
    or a
    sbc hl,de
    ld de,128
    add hl,de
    ld (fpE),hl
    call fpCmpMant
    jr nc,fpDivBit1
    ld hl,(fpE)
    dec hl
    ld (fpE),hl
    or a
    call fpShiftA
fpDivBit1:
    or a
    call fpSubMant
    ld a,1
    ld (fpR),a
    ld b,47
fpDivBits:
    or a
    call fpShiftA
    jr c,fpDivTake
    call fpCmpMant
    jr c,fpDivSkip
fpDivTake:
    or a
    call fpSubMant
    scf
    jr fpDivShift
fpDivSkip:
    or a
fpDivShift:
    call fpShiftR
    djnz fpDivBits
    or a
    call fpShiftA
    jr c,fpDivUp
    call fpCmpMant
    ld a,0
    jr c,fpFinish
fpDivUp:
    ld a,$80
    jr fpFinish
fpShiftR:
    ld hl,(fpR)
    adc hl,hl
    ld (fpR),hl
    ld hl,(fpR+2)
    adc hl,hl
    ld (fpR+2),hl
    ld hl,(fpR+4)
    adc hl,hl
    ld (fpR+4),hl
    ret
fpFinish:
    push af
    ld hl,(fpE)
    ld a,h
    or a
#ifdef FP_SOLVE_TINY
    ; Only the iterative polynomial solver permits negligible powers
    ; to underflow to zero. Other numeric commands keep strict ranges.
    jp m,fpTiny
    jp nz,tooBig
    or l
    jr nz,fpFinishValue
fpTiny:
    pop af
    jp fpClear
fpFinishValue:
#else
    jp nz,tooBig
    ld a,l
    or a
    jp z,tooBig
#endif
    ld (fpAE),a
    ld hl,fpR
    ld de,fpA
    ld bc,6
    ldir
    pop af
fpRound:
    add a,a
fpRoundCarry:
    ret nc
    ld hl,fpA
    ld b,6
fpRoundDigit:
    inc (hl)
    ret nz
    inc hl
    djnz fpRoundDigit
    ld a,128
    ld (fpA+5),a
    jp fpTwice

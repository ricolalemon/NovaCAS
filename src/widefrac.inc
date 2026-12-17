; Left and right input pairs, consecutive in the parser stack.
brLeft = base+59
brLDen = base+61
brRight = base+63
brRDen = base+65
brN = base+67
brD = base+69
brWork = result+bSize
brCommon = imageEnd-bSize
brCapture = base+57
brUnit:
    inc hl
    ld a,(hl)
    dec a
    inc hl
    or (hl)
    ret nz
    inc hl
    ld a,(hl)
    dec a
    ret
brPair:
    ld (brRight),ix
    call bPush
    ld (brRDen),ix
    call bPop
    call bPop
    ld (brLDen),ix
    call bPop
    ld (brLeft),ix
    ret
brMulPair:
    ld (bBase),ix
    ld (bRight),hl
    jp bStartMul
; Given reduced A/B and C/D, set B=b*g and D=d*g where
; gcd(b,d)=1. Only g can cancel from A*d+C*b. This also avoids
; materializing the larger, unsimplified product B*D.
brAdd:
    call brPair
    ld ix,brCommon
    call bOne
    ld ix,(brLDen)
    ld hl,(brRDen)
    ld a,1
    call brDivideGcd
    ld ix,(brLeft)
    ld hl,(brRDen)
    call brMulPair
    ld ix,(brRight)
    ld hl,(brLDen)
    call brMulPair
    ld ix,(brLeft)
    ld (bBase),ix
    ld hl,(brRight)
    ld (bRight),hl
    call brSumPair
    ld ix,(brLDen)
    ld hl,(brRDen)
    call brMulPair
    ld ix,(brLeft)
    ld hl,brCommon
    call brCancel
    ld ix,(brLDen)
    ld hl,brCommon
    call brMulPair
    ld ix,(brLeft)
    ret
brTimes:
    call brPair
    ld hl,(brRDen)
    call brCancel
    ld ix,(brRight)
    ld hl,(brLDen)
    call brCancel
    ld ix,(brLeft)
    ld hl,(brRight)
    call brMulPair
    ld ix,(brLDen)
    ld hl,(brRDen)
    call brMulPair
    ld ix,(brLeft)
    ret
brInvert:
    call bLength
    jp z,badDiv
    push ix
    pop hl
    ld de,bTmp
    call bCopy
    push ix
    call bPush
    pop de
    push ix
    pop hl
    call bCopy
    ld hl,bTmp
    call bStore
    ld a,(ix+0)
    ld (ix+0),0
    call bPop
    ld (ix+0),a
    ret

; Divide a numerator IX and denominator HL by their positive gcd.
; Workspaces for the two Euclidean operands are disjoint from bTmp.
brCancel:
    xor a
brDivideGcd:
    ld (brCapture),a
    ld (brN),ix
    ld (brD),hl
    call brUnit
    ret z
    call bLength
    jr nz,brNonZero
    ld ix,(brD)
    call bOne
    jr brEnd
brNonZero:
    push ix
    pop hl
    call brUnit
    ret z
    push ix
    pop hl
    ld de,bPow
    call bCopy
    ld hl,(brD)
    ld de,brWork
    call bCopy
    ld ix,bPow
    ld hl,brWork
brLoop:
    ld (bRight),hl
    call brUnit
    jr z,brEnd
    call bUnsignedDiv
    jr z,brExact
    ld hl,bTmp
    call bStore
    ld ix,(bRight)
    ld hl,(bBase)
    jr brLoop
brExact:
    ld a,(brCapture)
    or a
    jr z,brDivideBoth
    ld hl,(bRight)
    ld de,brCommon
    call bCopy
brDivideBoth:
    ld ix,(brN)
    call bUnsignedDiv
    jp nz,badDiv
    call bTrim
    ld ix,(brD)
    call bUnsignedDiv
    jp nz,badDiv
    call bTrim
brEnd:
    ld ix,(brN)
    ret

; Read finite decimals exactly. Pack the digits directly in pairs,
; skipping at most one decimal point. The fractional places determine
; a power-of-ten denominator that is cancelled before exponentiation.
brLiteral:
    call bZero
    call peek
    ld bc,0
brIntDigits:
    call isDigit
    jr nc,brDot
    inc b
    inc hl
    ld a,(hl)
    jr brIntDigits
brDot:
    ld a,(hl)
    cp '.'
    jr nz,brDigits
    inc hl
    ld a,(hl)
    call isDigit
    jp nc,syntaxError
brDecDigits:
    inc b
    inc c
    inc hl
    ld a,(hl)
    call isDigit
    jr c,brDecDigits
brDigits:
    ld a,b
    or a
    jp z,syntaxError
    push bc
    bit 0,b
    jr nz,brOdd
brReadPair:
    call brDigit
    ld c,a
    add a,a
    add a,a
    add a,c
    add a,a
    jr brLastDigit
brOdd:
    xor a
brLastDigit:
    ld c,a
    call brDigit
    add a,c
    push bc
    call bShiftDigit
    pop bc
    ld a,b
    or a
    jr nz,brReadPair
    pop bc
    ld a,c
    or a
    ret z
    push bc
    call bPush
    pop bc
    srl c
    jr nc,brZeros
    ld (ix+3),10
brZeros:
    ld a,c
    or a
    jr z,brReduce
    ld b,a
brTen:
    push bc
    xor a
    call bShiftDigit
    pop bc
    djnz brTen
brReduce:
    push ix
    pop hl
    call bPop
    jp brCancel
brDigit:
    call peek
    cp '.'
    call z,advance
    sub '0'
    push af
    call advance
    pop af
    dec b
    ret

#include "brshort.inc"

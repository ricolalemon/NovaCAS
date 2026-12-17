; Multiply L by a common denominator only when finding its kernel.
; The particular solution has already used the original rational L.
dSavedODE = lcd+458
dForced:
    ld hl,odA
    ld de,dSavedODE
    ld bc,21
    ldir
    ld hl,dScaled
    call protect
    jp nc,doneEngine
    ld a,(dSavedODE+20)
    dec a
    jr nz,dFailed
    ld de,errRange
    or a
    sbc hl,de
    add hl,de
    jr nz,dFailed
    ld hl,dSavedODE
    ld de,odA
    ld bc,21
    ldir
    ld hl,dLiteralIV
    call protect
    jp nc,doneEngine
dFailed:
    push hl
    call clearRows
    ; Keep diagnostics on the ODE result page, never a generic scan.
    ld a,16
    ld (special),a
    pop hl
    jp dReportError
dLiteralIV:
    ; If only the final determination of C1 and C2 overflowed,
    ; odU and odV already contain the two exact residual values.
    ld a,'A'
    call tag
    ld hl,(odU)
    ld de,(odU+2)
    call frac
    call newline
    ld hl,(odA)
    ld a,h
    or l
    jr z,dLiteral
    ld a,'B'
    call tag
    ld hl,(odV)
    ld de,(odV+2)
    call frac
    call newline
dLiteral:
    ld a,2
    ld (odIV),a
dScaled:
    ld a,(odIV)
    ld (dIV),a
    or a
    jr z,dClearScale
    ld hl,odU
    ld de,dV
    ld bc,8
    ldir
dClearScale:
    ld hl,(odA+2)
    ld de,(odB+2)
    call dCommon
    ld de,(odC+2)
    call dCommon
    ld (dLead),hl
    ld hl,odA
    call dMultiply
    ld (dA),hl
    ld hl,odB
    call dMultiply
    ld (dB),hl
    ld hl,odC
    call dMultiply
    ld (dC),hl
    ld hl,dHom
    call puts
    call dHomogeneous
    call newline
    ld a,(lines)
    cp 25
    jr c,dHaveRoom
    ld hl,dIVLimit
    jp problem
dHaveRoom:
    ld hl,dFinal
    call puts
    jp newline
dCommon:
    push de
    call reduce
    pop de
    jp mul16
dMultiply:
    push hl
    inc hl
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld hl,(dLead)
    call quot
    pop de
    ex de,hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    ld h,b
    ld l,c
    jp mul16

; Use the canonical IVP basis instead of expanding products of
; large fractions. alpha = -b/(2a), beta = sqrt(|Delta|)/|2a|.
; H=e^(alpha X)(A C(beta X)+(B-alpha A) S(beta X)/beta).
dGeneralIV:
    ld hl,(dDelta)
    ld a,h
    or l
    jr z,dNoOmega
    call absolute
    call splitSquare
dNoOmega:
    call bracket
    ld a,'A'
    call put
    ld hl,(dDelta)
    ld a,h
    or l
    jr z,dSlopeIV
    bit 7,h
    ld hl,dCosh
    jr z,dEmitCos
    ld hl,dCos1
dEmitCos:
    call puts
    call dFrequency
dSlopeIV:
    call plusSign
    ld hl,(dAlpha)
    ld a,h
    or l
    jr nz,dCoupleIV
    ld a,'B'
    call put
    jr dIVRate
dCoupleIV:
    call bracket
    ld a,'B'
    call put
    ld hl,(dAlpha)
    bit 7,h
    jr z,dIVMinus
    call plusSign
    call negative
    jr dIVWrite
dIVMinus:
    call minus
dIVWrite:
    ld de,(dDbl)
    call dIVMagnitude
    ld a,'A'
    call put
    call endBracket
dIVRate:
    ld hl,(dDelta)
    ld a,h
    or l
    jr nz,dWaveIV
    call dStar
    call symbolX
    jr dIVEnd
dWaveIV:
    bit 7,h
    ld hl,dSinh
    jr z,dEmitSin
    ld hl,dSin2
dEmitSin:
    call puts
    call dFrequency
    ld hl,(dDbl)
    ld de,(outside)
    or a
    sbc hl,de
    add hl,de
    jr z,dIVRad
    call dStar
    call frac
dIVRad:
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    jr z,dIVEnd
    call slash
    ld hl,dSqrt
    call puts
    ld hl,(rad)
    call number
    call endBracket
dIVEnd:
    call endBracket
    ld hl,(dAlpha)
    ld de,(dDbl)
    jp dExp
dCosh: .db "*COSH(",0
dSinh: .db "*SINH(",0
dSqrt: .db "SQRT(",0
dIVLimit: .db "ODE OUTPUT LIMIT",0

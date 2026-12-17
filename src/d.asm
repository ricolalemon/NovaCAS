; Real linear ODEs with constant integer coefficients and polynomial
; forcing. :a:P means y'=a*y+P. :a:b:c[:P] means a*y''+b*y'+c*y=P.
#include "shared.inc"
#include "odstate.inc"
.org mathSlot
dA = lcd+270
dB = dA+2
dC = dB+2
dPower = dC+2
dLead = dPower+1
dFactor = dLead+2
dDelta = dFactor+2
dDbl = dDelta+2
dAlpha = dDbl+2
dSpecial = dAlpha+2
dForcing = lcd+300
dAnswer = dForcing+18
dResidual = dAnswer+18
dTerm = dResidual+18
dIV = dTerm+18
dV = dIV+1
dW = dV+4
dU = dW+4
dPure = dU+4
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(special)
    cp odHomBank
    jp z,dForced
    call clearRows
    ld hl,0
    ld (firsterr),hl
    ld (attempt),hl
    ld a,(input+1)
    cp ':'
    call z,dParam
    ld hl,dCompute
    call protect
    jp nc,doneEngine
    ld a,(input+1)
    cp ':'
    jr nz,dExtended
    ld a,(input+2)
    cp ':'
    jr z,dReportError
    ld a,27
    ld (nextBank),a
    jp doneEngine
dExtended:
    ld a,odReadBank
    ld (nextBank),a
    jp doneEngine
dReportError:
    call puts
    call newline
    jp doneEngine
dCompute:
    xor a
    ld (dIV),a
    ld (dPure),a
    ld (level),a
    ld a,(input+1)
    cp ':'
    jp z,dIntegralMode
    ld hl,input
    ld (readptr),hl
    call dRead
    call dConstant
    ld (dA),hl
    call dRead
    call peek
    or a
    jr nz,dSecond
    ld hl,(dA)
    call negative
    ld (dC),hl
    ld hl,0
    ld (dA),hl
    inc hl
    ld (dB),hl
    jr dReady
dSecond:
    call dConstant
    ld (dB),hl
    call dRead
    call dConstant
    ld (dC),hl
    call initPoly
    call peek
    or a
    call nz,dRead
dReady:
    ld hl,poly
    ld de,dForcing
    call dCopy
    call peek
    or a
    jr z,dNoIV
    ld a,1
    ld (dIV),a
    call dInitial
    ld (dV),hl
    ld (dV+2),de
    ld hl,(dA)
    ld a,h
    or l
    jr z,dNoDeriv
    call dInitial
    ld (dW),hl
    ld (dW+2),de
dNoDeriv:
    call peek
    or a
    jp nz,syntaxError
dNoIV:
    ld hl,(dA)
    ld a,h
    or l
    jr nz,dNondegenerate
    ld hl,(dB)
    ld a,h
    or l
    jp z,dNeedODE
dNondegenerate:
    ld hl,dForcing
    call dLoad
    call dEquation
    call dParticular
    call dSetIV
    ld hl,dHom
    call puts
    call dHomogeneous
    call newline
    ld hl,dPart
    call puts
    ld hl,dAnswer
    call dLoad
    call original
    call newline
    ld a,(dPure)
    or a
    jr z,dSymbolicFinal
    ld a,'Y'
    call tag
    call dFitPolynomial
    call original
    call newline
    jp doneEngine
dSymbolicFinal:
    ld hl,dFinal
    call puts
    call newline
    jp doneEngine
dRead:
    call peek
    cp ':'
    jp nz,syntaxError
    call advance
    ld ix,poly
    jp sumExpr
dConstant:
    call degree
    inc a
    cp 2
    jr nc,dNeedODE
    ld hl,(poly+16)
    dec hl
    ld a,h
    or l
    ld hl,(poly)
    ret z
dNeedODE:
    ld hl,dSyntax
    jp problem
dSyntax: .db "USE :A:P OR :A:B:C:P",0
dHom: .db "H=",0
dPart: .db "P=",0
dFinal: .db "Y=H+P",0
dEquation:
    xor a
    ld (nonzero),a
    ld hl,(dA)
    ld b,2
    call dEqTerm
    ld hl,(dB)
    ld b,1
    call dEqTerm
    ld hl,(dC)
    ld b,0
    call dEqTerm
    call equals
    call original
    jp newline
dEqTerm:
    ld a,h
    or l
    ret z
    bit 7,h
    jr z,dEqPlus
    call minus
    call negative
    jr dEqVal
dEqPlus:
    ld a,(nonzero)
    or a
    call nz,plusSign
dEqVal:
    call magnitude
    ld a,1
    ld (nonzero),a
    ld a,'Y'
    call put
    inc b
    dec b
    ret z
dPrimes:
    ld a,39
    call put
    djnz dPrimes
    ret
dLoad:
    ld de,poly
    ld ix,poly
dCopy:
    ld bc,18
    ldir
    ret
dParticular:
    ld ix,dAnswer
    call initPoly
    ld hl,dForcing
    ld de,dResidual
    call dCopy
dReduce:
    ld ix,dResidual
    call degree
    cp 255
    ret z
    ld (dPower),a
    add a,a
    ld l,a
    ld h,0
    ld de,dResidual
    add hl,de
    ld e,(hl)
    ld (hl),0
    inc hl
    ld d,(hl)
    ld (hl),0
    ld (dLead),de
    ; Solve one top-degree term, integrating once or twice on resonance.
    ld hl,(dC)
    ld a,h
    or l
    jr nz,dHaveDivisor
    ld hl,dPower
    inc (hl)
    ld hl,(dB)
    ld a,h
    or l
    jr nz,dFirst
    ld hl,(dA)
    call dTimesN
    ld de,dPower
    ld a,(de)
    inc a
    ld (de),a
dFirst:
    call dTimesN
dHaveDivisor:
    ex de,hl
    ld hl,(dLead)
    bit 7,d
    jr z,dRatio
    call negative
    ex de,hl
    call negative
    ex de,hl
dRatio:
    call reduce
    push hl
    ld hl,(dResidual+16)
    call mul16
    push hl
    ld ix,dTerm
    call initPoly
    pop hl
    ld (dTerm+16),hl
    pop de
    ld a,(dPower)
    cp 8
    jp nc,dDegreeErr
    add a,a
    ld l,a
    ld h,0
    ld bc,dTerm
    add hl,bc
    ld (hl),e
    inc hl
    ld (hl),d
    call normalize
    ld hl,dAnswer
    call dLoad
    ld hl,dTerm
    ld de,poly+18
    call dCopy
    ld ix,poly+18
    call addPoly
    ld hl,poly
    ld de,dAnswer
    call dCopy
    ; The leading residual was removed above. Subtract only the
    ; lower-degree terms of L(term) to finish the elimination step.
    ld hl,(dC)
    ld a,h
    or l
    jr z,dSkipFirst
    ld hl,(dB)
    ld a,h
    or l
    jr z,dDoSecond
    ld (dFactor),hl
    ld hl,dTerm
    call dLoad
    call differentiate
    call dSubtract
    jr dDoSecond
dSkipFirst:
    ld hl,(dB)
    ld a,h
    or l
    jp z,dReduce
dDoSecond:
    ld hl,(dA)
    ld a,h
    or l
    jp z,dReduce
    ld (dFactor),hl
    ld hl,dTerm
    call dLoad
    call differentiate
    call differentiate
    call dSubtract
    jp dReduce
dDegreeErr:
    ld hl,errDegree
    jp problem
dTimesN:
    ld a,(dPower)
    ld e,a
    ld d,0
    jp mul16
dSubtract:
    ld ix,poly+18
    call initPoly
    ld hl,(dFactor)
    call negative
    ld (poly+18),hl
    call multiply
    ld hl,dResidual
    ld de,poly+18
    call dCopy
    ld ix,poly+18
    call addPoly
    ld hl,poly
    ld de,dResidual
    jp dCopy

dHomogeneous:
    ld hl,(dA)
    ld a,h
    or l
    jr nz,dQuadratic
    ld hl,(dC)
    call negative
    ld de,(dB)
    bit 7,d
    jr z,dLinearReady
    call negative
    ex de,hl
    call negative
    ex de,hl
dLinearReady:
    ld a,(dIV)
    dec a
    jr nz,dHaveLinear
    ld (dDbl),de
    ld b,h
    ld c,l
    call dActiveV
    jp z,dZeroH
    call dGetV
    jp dIVExponential
dHaveLinear:
    push hl
    push de
    call dC1
    pop de
    pop hl
    jp dExp
dQuadratic:
    ld de,(dC)
    call mul16
    ld de,4
    call mul16
    call negative
    push hl
    ld hl,(dB)
    ld d,h
    ld e,l
    call mul16
    pop de
    call add16
    ld (dDelta),hl
    ld hl,(dA)
    call absolute
    ld de,2
    call mul16
    ld (dDbl),hl
    ld hl,(dB)
    ld a,(dA+1)
    bit 7,a
    call z,negative
    ld (dAlpha),hl
    ld a,(dIV)
    cp 2
    jp z,dGeneralIV
    ld hl,(dDelta)
    ld a,h
    or l
    jr z,dRepeated
    call absolute
    call splitSquare
    ld a,(dDelta+1)
    bit 7,a
    jr nz,dOsc
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    jp nz,dIrrational
    call dDistinct
    ld a,(dIV)
    or a
    jp nz,dDistinctIV
    call dC1
    ld hl,(outside)
    ld de,(dAlpha)
    call add16
    ld de,(dDbl)
    call dExp
    call plusSign
    call dC2
    ld hl,(outside)
    call negative
    ld de,(dAlpha)
    call add16
    ld de,(dDbl)
    jp dExp
dRepeated:
    call dAdjust
    ld a,(dIV)
    or a
    jp nz,dIVPair
dRepeatedFree:
    ld hl,dRepeatMsg
    call puts
dRepeatedExp:
    ld hl,(dAlpha)
    ld de,(dDbl)
    jp dExp
dOsc:
    call dFrequencyCoeff
    ld a,(dIV)
    or a
    jp nz,dIVPair
    ld hl,(dAlpha)
    ld a,h
    or l
    jr z,dNoDamping
    ld hl,fExp
    call puts
    ld hl,(dAlpha)
    ld de,(dDbl)
    call dArg
    call dStar
dNoDamping:
    call bracket
    call dC1
    ld hl,dCos1
    call puts
    call dFrequency
    call plusSign
    call dC2
    call dInvRoot
    ld hl,dSin2
    call puts
    call dFrequency
    jp endBracket
dFrequency:
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    ld hl,(outside)
    ld de,(dDbl)
    jp z,dArg
    call reduce
    call magnitude
    call dRad
    call dStar
    call symbolX
    call denom
    jp endBracket
dIrrational:
    call dFrequencyCoeff
    call dIrrPlus
    ld a,'+'
    call dIrrExp
    call plusSign
    call dIrrMinus
    ld a,'-'
dIrrExp:
    push af
    ld hl,dExpOpen
    call puts
    call bracket
    ld hl,(dAlpha)
    call signedNum
    pop af
    call put
    ld hl,(outside)
    call magnitude
    call dRad
    call endBracket
    call dStar
    call symbolX
    ld de,(dDbl)
    call denom
    jp endBracket
dRad:
    ld a,'$'
    call put
    ld hl,(rad)
    jp number
dC1:
    ld a,(dIV)
    or a
    jr z,dC1Free
    cp 2
    ld a,'A'
    jp z,put
    call dGetV
    jp dWrite
dC1Free:
    ld a,'1'
    jr dConst
dC2:
    ld a,(dIV)
    or a
    jr z,dC2Free
    call dGetW
    jp dWrite
dC2Free:
    ld a,'2'
dConst:
    push af
    ld a,'C'
    call put
    pop af
    jp put
dExp:
    ld a,h
    or l
    ret z
    push hl
    ld hl,dExpOpen
    call puts
    pop hl
dArg:
    call reduce
    bit 7,h
    jr z,dArgPos
    call minus
    call negative
dArgPos:
    call magnitude
    call symbolX
    call denom
    jp endBracket
dStar:
    ld a,'*'
    jp put
dRepeatMsg: .db "(C1+C2*X)",0
dCos1: .db "*COS(",0
dSin2: .db "*SIN(",0
dExpOpen: .db "*EXP(",0

; Initial-value problem at x=0. V and W are the initial value and
; derivative after removing the particular solution and damping.
dInitial:
    call dRead
    call degree
    inc a
    cp 2
    jp nc,dNeedODE
    ld hl,(poly)
    ld de,(poly+16)
    ret
dGetV:
    ld hl,(dV)
    ld de,(dV+2)
    ret
dGetW:
    ld hl,(dW)
    ld de,(dW+2)
    ret
dSaveW:
    ld (dW),hl
    ld (dW+2),de
    ret
dSaveV:
    ld (dV),hl
    ld (dV+2),de
    ret
dSetIV:
    ld a,(dIV)
    or a
    ret z
    call dGetV
    call fKeep
    ld hl,(dAnswer)
    ld de,(dAnswer+16)
    call fMinus
    call dSaveV
    ld hl,(dA)
    ld a,h
    or l
    ret z
    call dGetW
    call fKeep
    ld hl,(dAnswer+2)
    ld de,(dAnswer+16)
    call fMinus
    jp dSaveW
dAdjust:
    ld a,(dIV)
    or a
    ret z
    call dGetV
    call fKeep
    ld hl,(dAlpha)
    call negative
    ld de,(dDbl)
    call fTimes
    call fKeep
    call dGetW
    call fPlus
    call dSaveW
    ld hl,(dB)
    ld de,(dC)
    ld a,h
    or l
    or d
    or e
    ret nz
    inc a
    ld (dPure),a
    ret
dFrequencyCoeff:
    call dAdjust
    ld a,(dIV)
    or a
    ret z
    call dGetW
    call fKeep
    ld hl,(dDbl)
    ld de,(outside)
    call fTimes
    jp dSaveW
dDistinct:
    call dFrequencyCoeff
    ld a,(dIV)
    or a
    ret z
    call dGetV
    call fKeep
    call dGetW
    call fPlus
    call dHalf
    push hl
    push de
    call dGetW
    call fMinus
    call dHalf
    call dSaveW
    pop de
    pop hl
    jp dSaveV
dHalf:
    bit 0,l
    jr nz,dDoubleDen
    sra h
    rr l
    ret
dDoubleDen:
    ex de,hl
    add hl,hl
    bit 7,h
    jp nz,tooBig
    ex de,hl
    ret
dWrite:
    bit 7,h
    jp z,frac
    call bracket
    call frac
    jp endBracket
dInvRoot:
    ld a,(dIV)
    or a
    ret z
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    ret z
    call slash
    jp dRad
dIrrPlus:
    ld a,(dIV)
    or a
    jp z,dC1
    call bracket
    call bracket
    call dC1
    call plusSign
    jr dIrrEnd
dIrrMinus:
    ld a,(dIV)
    or a
    jp z,dC2
    call bracket
    call bracket
    call dC1
    call minus
dIrrEnd:
    call dC2
    call dInvRoot
    ld hl,dHalfText
    jp puts
dHalfText: .db ")/2)",0
; Pure acceleration: fold the initial conditions into one polynomial.
dFitPolynomial:
    ld ix,poly+18
    call initPoly
    call dGetV
    ld (poly+18),hl
    ld (poly+34),de
    call addPoly
    ld ix,poly+18
    call initPoly
    call dGetW
    ld (poly+20),hl
    ld (poly+34),de
    jp addPoly
#include "fractions.inc"

; ::P:lo:hi integrates a polynomial between rational bounds.
; :::P:n[:y0] separates y'=P(x)y^n, with an optional value at x=0.
dIntegralMode:
    ld hl,input+1
    ld a,(input+2)
    cp ':'
    jr nz,dPlainIntegral
    inc hl
    ld a,1
    ld (dIV),a
dPlainIntegral:
    ld (readptr),hl
    call dRead
    ld hl,poly
    ld de,dForcing
    call dCopy
    call dPrimitive
    ld a,(dIV)
    or a
    jp nz,dSeparable
    call dInitial
    call dSaveV
    call dInitial
    call dSaveW
    call dEndArgs
    ld hl,dBounds
    call puts
    call dGetV
    call frac
    ld a,','
    call put
    call dGetW
    call frac
    call newline
    call dGetW
    call dEval
    push hl
    push de
    call dGetV
    call dEval
    pop bc
    ld (fBelow),bc
    pop bc
    ld (fLeft),bc
    call fMinus
    push hl
    ld hl,dIntLabel
    call puts
    pop hl
    call frac
    jp newline
dEndArgs:
    call peek
    or a
    ret z
    jp syntaxError
dEval:
    ld (dU),hl
    ld (dU+2),de
    ld hl,0
    ld de,1
    ld a,8
dHorner:
    ld (dPower),a
    call fKeep
    ld a,(dPower)
    dec a
    add a,a
    ld l,a
    ld h,0
    ld bc,dForcing
    add hl,bc
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
    ld de,(dForcing+16)
    call reduce
    push de
    ld a,(dPower)
    ld e,a
    ld d,0
    call reduce
    ex (sp),hl
    call mul16
    ex de,hl
    pop hl
    call fPlus
    call fKeep
    ld hl,(dU)
    ld de,(dU+2)
    call fTimes
    ld a,(dPower)
    dec a
    jr nz,dHorner
    ret
dPrimitive:
    ld a,'F'
    call tag
    ld ix,poly
    call degree
    cp 255
    jr nz,dPrimitiveNonzero
    ld a,'0'
    call put
    jp newline
dPrimitiveNonzero:
    call integral
    call dDropOne
    call dDropOne
    jp newline
dDropOne:
    ld hl,(outptr)
    dec hl
    ld (hl),' '
    ld (outptr),hl
    ld hl,col
    ld a,(hl)
    or a
    jr nz,dShorten
    ld (hl),24
    inc hl
    dec (hl)
    dec hl
dShorten:
    dec (hl)
    ret
dSeparable:
    call dRead
    call dConstant
    ld (dC),hl
    call peek
    or a
    jr z,dGeneralSep
    call dInitial
    call dSaveV
    call dEndArgs
    ld a,2
    ld (dIV),a
    ld hl,(dV)
    ld a,h
    or l
    jr nz,dGeneralSep
    ld hl,(dC)
    bit 7,h
    jp nz,badDiv
    ld a,h
    or l
    jr z,dGeneralSep
    ld hl,dZeroSol
    jp dSepEnd
dGeneralSep:
    ld hl,(dC)
    call negative
    ld de,1
    call add16
    ld (dPowerN),hl
    ld a,h
    or l
    jr nz,dNotExponential
    ld a,'Y'
    call tag
    call dInitOrC
    ld hl,dEF
    jr dSepEnd
dNotExponential:
    ld hl,dPowY
    call puts
    call dN
    call equals
    call dInitOrC
    ld a,(dIV)
    cp 2
    jr nz,dInitialReady
    call dN
dInitialReady:
    call plusSign
    call bracket
    ld hl,(dPowerN)
    call signedNum
    call endBracket
    ld hl,dMulF
    call puts
    ld hl,(dC)
    ld a,h
    or l
    jp z,newline
    bit 7,h
    jr nz,dNonzeroY
    ld a,(dIV)
    cp 2
    jp z,newline
    call newline
    ld hl,dOther
    jr dSepEnd
dNonzeroY:
    call newline
    ld hl,dExcept
dSepEnd:
    call puts
    jp newline
dInitOrC:
    ld a,(dIV)
    cp 2
    ld a,'C'
    jp nz,put
    call bracket
    call dGetV
    call frac
    jp endBracket
dN:
    ld a,'^'
    call put
    call bracket
    ld hl,(dPowerN)
    call signedNum
    jp endBracket
dPowerN = dPure+2
dBounds: .db "FROM,TO=",0
dIntLabel: .db "INT=",0
dZeroSol: .db "Y=0",0
dEF: .db "*EXP(F)",0
dPowY: .db "Y",0
dMulF: .db "*F",0
dOther: .db "ALSO Y=0",0
dExcept: .db "Y!=0",0

#include "odhom.inc"

#include "odpair.inc"

; Symbolic bounds and parameters use the general expression engine.
; Leave the established numeric and improper integral rules in place.
dParam:
    ld hl,input+2
    ld a,(hl)
    cp ':'
    ret z
    ld c,0
dParamNext:
    ld a,(hl)
    or a
    ret z
    cp ':'
    jr nz,dParamName
    inc c
    jr dParamSkip
dParamName:
    cp 'T'
    jr z,dCheckLetter
    cp 'U'
    jr z,dCheckLetter
    cp 'N'
    jr nz,dNameMore
dCheckLetter:
    dec hl
    ld a,(hl)
    inc hl
    cp 'A'
    jr nc,dParamSkip
    inc hl
    ld a,(hl)
    dec hl
    cp 'A'
    jr c,dParamFound
    jr dParamSkip
dNameMore:
    cp 'Y'
    jr z,dParamFound
    cp 'Z'
    jr z,dParamFound
    cp 'X'
    jr nz,dParamA
    ld a,c
    or a
    jr nz,dParamFound
    jr dParamSkip
dParamA:
    cp 'A'
    jr z,dMaybeA
    cp 'B'
    jr z,dMaybeB
    cp 'F'
    jr c,dParamSkip
    cp 'H'+1
    jr nc,dParamSkip
    dec hl
    ld a,(hl)
    inc hl
    cp 'A'
    jr nc,dParamSkip
    inc hl
    ld a,(hl)
    dec hl
    cp '('
    jr z,dParamFound
    jr dParamSkip
dMaybeB:
    dec hl
    ld a,(hl)
    inc hl
    cp 'A'
    jr nz,dParamFound
    jr dParamSkip
dMaybeA:
    dec hl
    ld a,(hl)
    inc hl
    cp 'T'
    jr z,dParamSkip
    inc hl
    ld a,(hl)
    dec hl
    cp 'A'
    jr c,dParamFound
    cp 'B'
    jr z,dParamSkip
    cp 'C'
    jr z,dParamSkip
    cp 'S'
    jr z,dParamSkip
    cp 'T'
    jr nz,dParamFound
dParamSkip:
    inc hl
    jp dParamNext
dParamFound:
    ld a,115
    ld (nextBank),a
    jp doneEngine

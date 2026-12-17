; Work in Q[X]/S for each monic quadratic S=X^2+aX+b.
; For D=S^m E, extract C = N/E mod S and replace N by (N-CE)/S.
; Both divisions by S are checked, including the exact zero remainders.
; Each entry is (b,a,m,c0,c1) and C=c0+c1 X.
riNumQuad = rrWork+639
riS = rpM
riA = riS+4
riB = riS
riU = rpH
riV = rpH+4
riAdj = rrWork+640
riProd = riAdj+4
riNorm = riProd+4
riT = riNorm+4
riPtr = riT+4
riK = riPtr+2
riBlock = riK+1
riQuadratics:
    ld a,(rfCount)
    ld e,a
    ld d,0
    ld l,a
    ld h,d
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,de
    ld de,rfList
    add hl,de
    ld (riPtr),hl
    ld hl,riBlock
    call rpClear
riQuadLoop:
    ld a,(riVia)
    cp riDefinite
    jr z,riNeedsDomain
    ld hl,rpN
    call rpDegree
    ret m
riNeedsDomain:
    ld hl,rpD
    call rpDegree
    or a
    ret z
    bit 0,a
    jp nz,syntaxError
    ld (rfDegree),a
    cp 2
    jr nz,riFind
    ld hl,rpD
    ld de,riS
    call rpMove
    jr riExtract
riFind:
    cp 4
    jr nz,riMore
    ld hl,riFindFactor
    call riTry
    jp c,riBiquadratic
    jr riExtract
riMore:
    call riFindFactor
riExtract:
    xor a
    ld (riK),a
riLift:
    ld hl,rpD
    ld de,riS
    call rpDivide
    ld hl,rpR
    call rpDegree
    jp p,riCofactor
    ld hl,riK
    inc (hl)
    ld hl,rpQ
    ld de,rpD
    call rpMove
    jr riLift
riCofactor:
    ld a,(riK)
    or a
    jp z,syntaxError
    ld hl,rpR
    ld de,riU
    ld bc,8
    ldir
    ; (u+vX)^(-1)=[(u-av)-vX]/[u(u-av)+bv^2].
    ld hl,riA
    ld de,riV
    call riMul
    call negative
    call fKeep
    ld hl,riU
    call rpPair
    call fPlus
    ld bc,riAdj
    call rpPut
    ld hl,riB
    ld de,riV
    call riMul
    ld bc,riProd
    call rpPut
    ld hl,riU
    ld de,riAdj
    call riMul
    call riHold
    ld hl,riV
    ld de,riProd
    call riMul
    call riAddHeld
    call rpRecip
    ld bc,riNorm
    call rpPut
riResidue:
    ld hl,rpN
    ld de,riS
    call rpDivide
    ; c0 = ((u-av)*s + bv*t)/norm
    ld hl,riAdj
    ld de,rpR
    call riMul
    call riHold
    ld hl,riProd
    ld de,rpR+4
    call riMul
    call riAddHeld
    call riNormalize
    ld bc,riBlock
    call rpPut
    ; c1 = (u*t-v*s)/norm
    ld hl,riV
    ld de,rpR
    call riMul
    call negative
    call riHold
    ld hl,riU
    ld de,rpR+4
    call riMul
    call riAddHeld
    call riNormalize
    ld bc,riBlock+4
    call rpPut
    ld hl,riS
    ld de,(riPtr)
    ld bc,8
    ldir
    ld a,(riK)
    ld (de),a
    inc de
    ld hl,riBlock
    ld bc,8
    ldir
    ld (riPtr),de
    ld hl,riNumQuad
    inc (hl)
    ld hl,rpD
    ld de,riBlock
    ld bc,rpB
    call rpMultiply
    ld hl,rpN
    ld de,rpB
    ld bc,rpN
    ld a,'-'
    call rpLinear
    ld hl,rpN
    ld de,riS
    call rpDivide
    ld hl,rpR
    call rpDegree
    jp p,syntaxError
    ld hl,rpQ
    ld de,rpN
    call rpMove
    ld hl,riK
    dec (hl)
    jp nz,riResidue
    jp riQuadLoop
riMul:
    push de
    call rpPair
    call fKeep
    pop hl
    call rpPair
    jp fTimes
riNormalize:
    call fKeep
    ld hl,riNorm
    call rpPair
    jp fTimes
riHold:
    ld bc,riT
    jp rpPut
riAddHeld:
    call fKeep
    ld hl,riT
    call rpPair
    jp fPlus
#include "rifind.inc"

#include "riquart.inc"

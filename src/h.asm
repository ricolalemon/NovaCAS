; Cardano and the trigonometric form of cubic roots. When entered
; from the rational integration stage, D has already been certified
; square-free by gcd(D,D')=1. Preserve the partial primitive.
#include "shared.inc"
.org mathSlot
hN = lcd+300
hD = hN+18
hSeen = hN+109
hU = lcd+446
hP = hU+4
hV = hP+4
hK = hV+4
hOK = hK+4
hB = hOK+1
hC = hB+4
hU2 = hC+4
hA = hU2+4
hWhere = hA+2
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(lines)
    or a
    jp nz,hRational
    ld (special),a
    ld (hOK),a
    ld hl,hCompute
    call protect
    jr c,hCubic
    ld a,1
    ld (hOK),a
hCubic:
    ld hl,hCards
    jp showCards
hCards: .dw original,hRoots,derivative,integral
hRoots:
    ld hl,(outptr)
    ld (hWhere),hl
    call roots
    ld a,(hOK)
    or a
    ret z
    ld hl,(hWhere)
    ld de,(outptr)
hScan:
    ld a,h
    cp d
    jr nz,hMore
    ld a,l
    cp e
    ret z
hMore:
    ld a,(hl)
    inc hl
    cp '%'
    jr z,hExact
    cp 'U'
    jr nz,hScan
hExact:
    ; The exact form resolves any 'n UNSOLVED' suffix.
    ld hl,(hWhere)
    ld de,(outptr)
hWalk:
    ld a,h
    cp d
    jr nz,hInspect
    ld a,l
    cp e
    jr z,hSeparated
hInspect:
    ld a,(hl)
    inc hl
    cp 'U'
    jr nz,hWalk
    dec hl
    dec hl
    dec hl
    ld bc,(hWhere)
    ld a,l
    sub c
    jr z,hClear
    dec hl
hClear:
    ld a,h
    cp d
    jr nz,hBlank
    ld a,l
    cp e
    jr z,hSeparated
hBlank:
    ld (hl),' '
    inc hl
    jr hClear
hSeparated:
    call newline
    ld a,(hK+1)
    bit 7,a
    jp nz,hThree
    ld hl,hAll
    call puts
    call newline
    jp hCardano
hThree:
    ld hl,hThreeText
    call puts
    call newline
    ld hl,hPP
    call puts
    ld hl,hP
    call hPrint
    jp hUV
hThreeText: .db "X=2*SQRT(-P)*COS((ACOS(V/SQRT((-P)^3))+2*K*PI)/3)-U  K=0,1,2",0
hAll: .db "X=T+W-U,(-T-W)/2-U#&$3*(T-W)/2",0
hCardano:
    ld hl,hTW
    call puts
    call newline
    ld hl,hDD
    call puts
    ld hl,hK
    call hPrint
hUV:
    ld hl,hVV
    call puts
    ld hl,hV
    call hPrint
    ld hl,hUU
    call puts
    ld hl,hU
    jp hPrint
hPP: .db "P=",0
hDD: .db "J0=",0
hVV: .db " V=",0
hUU: .db " U=",0
hTW: .db "T=CBRT(V+$J0) W=CBRT(V-$J0)",0
; x = t-U, t^3+3Pt-2V=0. K=V^2+P^3.
hCompute:
    ld hl,(poly+6)
    ld (hA),hl
    ld hl,(poly+4)
    call hMonic
    ld ix,hB
    call hSet
    call hThird
    ld ix,hU
    call hSet
    call fKeep
    call fTimes
    ld ix,hU2
    call hSet
    ld hl,(poly+2)
    call hMonic
    ld ix,hC
    call hSet
    call hThird
    call fKeep
    ld hl,hU2
    call hGet
    call fMinus
    ld ix,hP
    call hSet
    ld hl,hC
    call hKeep
    ld hl,hU2
    call hGet
    call fMinus
    call fKeep
    ld hl,hU2
    call hGet
    call fMinus
    call fKeep
    ld hl,hU
    call hGet
    call fTimes
    call fKeep
    ld hl,(poly)
    call hMonic
    call fMinus
    call fKeep
    ld hl,1
    ld de,2
    call fTimes
    ld ix,hV
    call hSet
    call fKeep
    call fTimes
    ld ix,hK
    call hSet
    ld hl,hP
    call hKeep
    call fTimes
    call fTimes
    call fKeep
    ld hl,hK
    call hGet
    call fPlus
    ld ix,hK
    jp hSet
hThird:
    call fKeep
    ld hl,1
    ld de,3
    jp fTimes
hMonic:
    ld de,(hA)
    jp fNormalize
hKeep:
    call hGet
    jp fKeep
hSet:
    ld (ix+0),l
    ld (ix+1),h
    ld (ix+2),e
    ld (ix+3),d
    ret
hPrint:
    call hGet
    jp frac
hGet:
    push hl
    pop ix
    ld l,(ix+0)
    ld h,(ix+1)
    ld e,(ix+2)
    ld d,(ix+3)
    ret

hRational:
    ld a,9
    ld (special),a
    ld ix,hD
    call degree
    cp 3
    jp nz,hSum
    ld hl,hD
    call hLoad
    ld hl,hCompute
    call protect
    jp c,hSum
    ld hl,(hK)
    bit 7,h
    jp nz,hSum
    ld a,h
    or l
    jp z,hSum
    ; R is the sole real root. D(x)=a(x-R)(x^2+M*x+N).
    ; Z is the residue there. B and J are the linear numerator
    ; of the real quadratic remainder. S is its completed width.
    ld hl,hRealForm
    call protect
    jr nc,hFinish
    jp hSum
hFinish:
    call newline
    jp doneEngine
hLead:
    ld a,(hSeen)
    or a
    ret z
    jp plusSign
hRealForm:
    call hLead
    ld hl,(hB)
    ld de,(hN+2)
    ld a,h
    or l
    or d
    or e
    ld hl,(hN+4)
    or h
    or l
    jr nz,hGeneral
    ld hl,hShort
    call puts
    call newline
    ld hl,hShortQ
    call puts
    call newline
    jr hResidue
hGeneral:
    ld hl,hFull
    call puts
    call newline
    ld hl,hQuadratic
    call puts
    call newline
    ld hl,hBB
    call puts
    ld hl,(hN+4)
    call hNum
    call frac
    ld hl,hJJ
    call puts
    ld hl,(hN+2)
    call hNum
    call frac
    ld hl,hJPlus
    call puts
    call newline
    ld hl,hMM
    call puts
    ld hl,hB
    call hPrint
    call newline
hResidue:
    ld hl,hCC
    call puts
    ld hl,hC
    call hPrint
    call newline
    ld hl,hZZ
    call puts
    ld hl,hN
    call hLoad
    call hOfR
    call slash
    ld hl,hD
    call hLoad
    call differentiate
    call hOfR
    call newline
    ld hl,hRR
    call puts
    call newline
    call hCardano
    ld a,(lines)
    cp 24
    ret c
    jp tNo
hShort: .db "Z*(LN(ABS(X-R))-LN(Q)/2-3R/S*ATAN((2X+R)/S))+C",0
hShortQ: .db "Q=X^2+R*X+R^2+F S=$(3R^2+4F)",0
hFull: .db "Z*LN(ABS(X-R))+B/2*LN(Q)+(2J-M*B)/S*ATAN((2X+M)/S)+C",0
hQuadratic: .db "Q=X^2+M*X+N N=R*M+F S=$(4N-M^2)",0
hBB: .db "B=",0
hJJ: .db "-Z J=",0
hJPlus: .db "+R*B-M*Z",0
hMM: .db "M=R+",0
hCC: .db "F=",0
hZZ: .db "Z=",0
hRR: .db "R=T+W-U",0
hNum:
    ld de,(hN+16)
    call reduce
    push hl
    ld hl,(hA)
    call mul16
    ex de,hl
    pop hl
    jp fNormalize
hOfR:
    ld hl,(outptr)
    push hl
    call bracket
    call original
    call endBracket
    pop hl
    ld de,(outptr)
hChange:
    ld a,h
    cp d
    jr nz,hCharacter
    ld a,l
    cp e
    ret z
hCharacter:
    ld a,(hl)
    cp 'X'
    jr nz,hSkip
    ld (hl),'R'
hSkip:
    inc hl
    jr hChange
hLoad:
    ld de,poly
    ld bc,18
    ldir
    ld ix,poly
    ret
; Other square-free denominators: an exact finite sum over *all*
; complex roots. Taking real parts gives a real primitive on each
; connected component of the real domain.
hSum:
    ld hl,hRootSum
    call card
    jp doneEngine
hRootSum:
    call hLead
    ld hl,hRe
    call puts
    ld hl,hN
    call hLoad
    call hOfR
    call slash
    ld hl,hD
    call hLoad
    call differentiate
    call hOfR
    ld hl,hLogSum
    call puts
    call newline
    ld hl,hOver
    call puts
    ld hl,hD
    call hLoad
    call hOfR
    ld hl,hZero
    jp puts
hRe: .db "RE(SUM(",0
hLogSum: .db "*LN(X-R)))+C",0
hOver: .db "ALL R: ",0
hZero: .db "=0",0
#include "fractions.inc"

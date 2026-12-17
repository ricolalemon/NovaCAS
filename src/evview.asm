; A block B has subdiagonal 1s and last column c. Its monic polynomial
; is L^r-sum c_i L^i. For v the first chain column, the polynomial
; vector (P(L)-P(A))/(L-A) v is nonzero at every root of this block.
; Use Q_j=A^j v already in memory. Process highest j first so shorter
; prefixes of the chain are available unmodified.
#include "shared.inc"
#include "evstate.inc"
#include "cxstate.inc"
#include "realstate.inc"
#include "rpstate.inc"
exBlock = lcd+268
exAny = lcd+269
exDegree = lcd+270
.org mathSlot
    ld (oldsp),sp
    ld sp,stacktop
    call clearRows
    ld hl,exRun
    call protect
    jp nc,doneEngine
    push hl
    call clearRows
    pop hl
    call puts
    call newline
    jp doneEngine
exRun:
    xor a
    ld (exBlock),a
exNext:
    ld (evFirst),a
    ld hl,evEnds
    ld e,a
    ld d,0
    add hl,de
    ld a,(hl)
    ld (evLast),a
    ld hl,exBlock
    inc (hl)
    ld a,'P'
    call exLabel
    xor a
    ld (exAny),a
    ld a,(evFirst)
    ld b,a
    ld a,(evLast)
    sub b
    inc a
    ld (exDegree),a
    ld hl,1
    ld de,1
    call exTerm
    ld a,(evLast)
exChar:
    ld (evJ),a
    ld hl,exDegree
    dec (hl)
    call exLastCol
    call rpPair
    call negative
    call exTerm
    ld a,(evJ)
    ld hl,evFirst
    cp (hl)
    jr z,exVector
    dec a
    jr exChar
exVector:
    call newline
    ld a,(cxValid)
    or a
    call nz,exLambda
    ld a,'V'
    call exLabel
    call bracket
    xor a
exRow:
    ld (evI),a
    ld a,(evLast)
exConvert:
    ld (evJ),a
    ld c,a
    call exQ
    call rpPair
    call exSave
    ld a,(evFirst)
exSum:
    ld (evM),a
    ld hl,evJ
    cp (hl)
    jr z,exHave
    ld c,a
    call exQ
    call rpPair
    call fKeep
    ld a,(evLast)
    ld hl,evJ
    sub (hl)
    ld hl,evM
    add a,(hl)
    inc a
    call exLastCol
    call rpPair
    call fTimes
    call negative
    call fKeep
    call exRecall
    call fPlus
    call exSave
    ld a,(evM)
    inc a
    jr exSum
exHave:
    ld a,(evJ)
    ld c,a
    call exQ
    ld b,h
    ld c,l
    call exRecall
    call rpPut
    ld a,(evJ)
    ld hl,evFirst
    cp (hl)
    jr z,exWriteVector
    dec a
    jr exConvert
exWriteVector:
    xor a
    ld (exAny),a
    ld a,(evLast)
    ld hl,evFirst
    sub (hl)
    ld (exDegree),a
    ld a,(evFirst)
exWrite:
    ld (evJ),a
    ld c,a
    call exQ
    call rpPair
    call exTerm
    ld a,(evJ)
    ld hl,evLast
    cp (hl)
    jr z,exEnd
    ld hl,exDegree
    dec (hl)
    inc a
    jr exWrite
exEnd:
    ld a,(exAny)
    or a
    ld a,'0'
    call z,put
    ld a,(evI)
    inc a
    ld hl,evDim
    cp (hl)
    jr z,exEndV
    push af
    ld a,','
    call put
    pop af
    jp exRow
exEndV:
    call endBracket
    call newline
    ld a,(evLast)
    inc a
    ld hl,evDim
    cp (hl)
    jp c,exNext
    ret
exQ:
    ld a,(evI)
    add a,4
    jr exCell
exLastCol:
    ld hl,evLast
    ld c,(hl)
exCell:
    add a,a
    add a,a
    add a,c
    ld hl,evC
    jp rpAddr
exSave:
    ld (evSum),hl
    ld (evSum+2),de
    ret
exRecall:
    ld hl,(evSum)
    ld de,(evSum+2)
    ret
exLabel:
    call put
    ld a,(exBlock)
    add a,'0'
    jp tag
exTerm:
    ld a,(lines)
    cp 23
    jp nc,tooDeep
    ld a,h
    or l
    ret z
    bit 7,h
    jr z,exPositive
    call minus
    call negative
    jr exAbs
exPositive:
    ld a,(exAny)
    or a
    call nz,plusSign
exAbs:
    ld a,1
    ld (exAny),a
    ld a,(exDegree)
    or a
    jp z,frac
    ld a,h
    or a
    jr nz,exScale
    ld a,l
    cp 1
    jr z,exLetter
exScale:
    call number
    ld a,'*'
    call put
exLetter:
    ld a,'L'
    call put
    ld a,(exDegree)
    cp 1
    jp z,denom
    ld a,'^'
    call put
    ld a,(exDegree)
    add a,'0'
    call put
    jp denom
#include "fractions.inc"
#include "rpbase.inc"

exLambda:
    ld a,'L'
    call exLabel
    ld a,'%'
    call put
    ld a,(evFirst)
exLValue:
    ld (evI),a
    add a,a
    add a,a
    add a,a
    add a,a
    ld e,a
    ld d,0
    ld hl,evU
    add hl,de
    call cxShow
    ld a,(evI)
    ld hl,evLast
    cp (hl)
    jp z,newline
    ld a,','
    call put
    ld a,(evI)
    inc a
    jr exLValue
#include "fp.inc"
#include "fpprint.inc"
#include "cxprint.inc"

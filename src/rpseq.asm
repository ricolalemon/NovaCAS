; Rational sums and products use the same shift-orbit reduction.
; For sums, w at pole a means w/(X-a)^k. For products it means
; (X-a)^w. Moving a term by one adds just a boundary term.
#include "shared.inc"
#include "opstate.inc"
#include "rpstate.inc"
#include "rfstate.inc"
#include "rsstate.inc"
.org fullSlot
    jp rsMain
rsMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,endout
    ld (outptr),hl
    ld hl,rsCompute
    call protect
    jr nc,rsCheck
    push hl
    call clearRows
    pop hl
    call puts
    call newline
rsCheck:
    ld a,(lines)
    cp 25
    jp c,doneEngine
    call clearRows
    ld hl,rsOut
    call puts
    call newline
    jp doneEngine
rsOut: .db "OUTPUT LIMIT",0
rsUnsupported:
    ld hl,rsMiss
    jp problem
rsMiss: .db "UNSOLVED",0
rsCompute:
    ld a,(rfIncomplete)
    or a
    jp nz,rsUnsupported
    ld a,(sqLKind)
    cp 4
    jp nc,rsUnsupported
    ld a,(sqHKind)
    cp 4
    jp z,rsUnsupported
    xor a
    ld (rsInfinite),a
    ld (rsScope),a
    ld (rsSeenRoot),a
    ld (rsGroupsUsed),a
    ld (rsTermsUsed),a
    ld hl,300
    ld (rsBudget),hl
    ld hl,0
    ld (rsA0),hl
    inc hl
    ld (rsA0+2),hl
    ld a,(sqHKind)
    cp 5
    jr nz,rsCheckPoly
    ld a,1
    ld (rsInfinite),a
rsCheckPoly:
    ld a,(opID)
    or a
    jr nz,rsStart
    ld hl,rpG
    call rpDegree
    jp m,rsStart
    ld a,(rsInfinite)
    or a
    jp z,rsUnsupported
    ld a,1
    ld (rsScope),a
rsStart:
    ld a,(rfCount)
    ld ix,rfList
    or a
    jr z,rsReady
rsEach:
    ld (rsRun),a
    ld (rsOrigin),ix
    push ix
    pop hl
    ld de,rsFactor
    ld bc,9
    ldir
    call rsDomain
    ld a,(opID)
    or a
    jr z,rsAsSum
    ld a,(rsK)
    ld hl,1
    cp 1
    jr z,rsPos
    ld hl,-1
rsPos:
    ld (rsC),hl
    ld a,1
    ld (rsK),a
rsAsSum:
    ld hl,(rsC)
    ld a,h
    or l
    jr z,rsAdvance
    ld de,(rsC+2)
    ld a,(rsK)
    dec a
    jr nz,rsAdd
    call fKeep
    ld hl,(rsA0)
    ld de,(rsA0+2)
    call fPlus
    ld (rsA0),hl
    ld (rsA0+2),de
rsAdd:
    call rsCollect
rsAdvance:
    ld ix,(rsOrigin)
    ld de,9
    add ix,de
    ld a,(rsRun)
    dec a
    jr nz,rsEach
rsReady:
    call clearRows
    ld a,'Y'
    call tag
    ld a,(opID)
    or a
    jp nz,rsProductCheck
    ld a,(rsScope)
    or a
    jp nz,rsDiverge
    ld a,(rsInfinite)
    or a
    jr z,rsRender
    ld hl,(rsA0)
    ld a,h
    or l
    jp nz,rsDiverge
    jr rsRender
rsProductCheck:
    ld a,(rfZero)
    or a
    jr z,rsProductNonzero
    ; The reciprocal of a constant zero product is undefined.
    ld a,(sqLKind)
    ld hl,sqHKind
    or (hl)
    jp nz,rsGiveZero
    ld hl,(sqStop)
    ld de,(sqIndex)
    call rsLess
    jp c,badDiv
    jp rsGiveZero
rsProductNonzero:
    ld a,(rsInfinite)
    or a
    jr z,rsRender
    ld hl,(rfLeading)
    dec hl
    ld a,h
    or l
    jp nz,rsUnsupported
    ld hl,(rfLeading+2)
    dec hl
    ld a,h
    or l
    jp nz,rsUnsupported
    ld hl,(rsA0)
    ld a,h
    or l
    jp nz,rsUnsupported
rsRender:
    jp rsAnswer
rsGiveZero:
    ld a,'0'
    call put
    call newline
    jp rsGuard
rsDiverge:
    ld hl,rsDivergent
    call puts
    call newline
    jp rsGuard
rsDivergent: .db "DIVERGES",0

; All expressions on the conditional branch are valid to the right
; of the greatest integral pole. Numeric infinite ranges are checked
; against the original, unreduced denominator, even at zero residues.
rsDomain:
    ld hl,(rsFactor+2)
    dec hl
    ld a,h
    or l
    ret nz
    ld hl,(rsFactor)
    ld a,(rsSeenRoot)
    or a
    jr z,rsNewMax
    ld de,(rsMax)
    call rsLess
    jr c,rsCheckPoint
rsNewMax:
    ld hl,(rsFactor)
    ld (rsMax),hl
    ld a,1
    ld (rsSeenRoot),a
rsCheckPoint:
    ld a,(sqLKind)
    or a
    ret nz
    ld a,(sqHKind)
    or a
    jr nz,rsAscending
    ld hl,(sqStop)
    ld de,(sqIndex)
    call rsLess
    jr nc,rsAscending
    ; Reversed sums and reciprocal products omit both endpoints.
    ld hl,(sqStop)
    ld de,(rsFactor)
    call rsLess
    ret nc
    ld hl,(rsFactor)
    ld de,(sqIndex)
    call rsLess
    jp c,badDiv
    ret
rsAscending:
    ld hl,(rsFactor)
    ld de,(sqIndex)
    call rsLess
    ret c
    ld a,(sqHKind)
    cp 5
    jr z,rsEncounter
    or a
    jr z,rsToNumber
    ; An initial zero settles any nonempty product if no later
    ; denominator pole can occur. Other records are still checked.
    ld a,(opID)
    or a
    jp z,rsUnsupported
    ld a,(rsK)
    cp 1
    jp nz,rsUnsupported
    ld hl,(rsFactor)
    ld de,(sqIndex)
    or a
    sbc hl,de
    jp z,rsEncounter
    jp rsUnsupported
rsToNumber:
    ld hl,(sqStop)
    ld de,(rsFactor)
    call rsLess
    ret c
rsEncounter:
    ld a,(opID)
    or a
    jp z,badDiv
    ld a,(rsK)
    cp 255
    jp z,badDiv
    ld a,1
    ld (rfZero),a
    ret
rsLess:
    ld a,h
    xor 128
    ld h,a
    ld a,d
    xor 128
    ld d,a
    or a
    sbc hl,de
    ret

rsCollect:
    ld ix,rsGroups
    ld a,(rsGroupsUsed)
    or a
    jr z,rsNewOrbit
    ld b,a
rsFindOrbit:
    push bc
    call rsRelation
    pop bc
    jr nc,rsSame
    ld de,9
    add ix,de
    djnz rsFindOrbit
rsNewOrbit:
    ld hl,rsGroupsUsed
    ld a,(hl)
    cp 30
    jp nc,tooBig
    inc (hl)
    jp rsAppend
rsRelation:
    ld a,(rsK)
    cp (ix+4)
    jr nz,rsNotRelated
    ld hl,(rsFactor+2)
    ld a,l
    cp (ix+2)
    jr nz,rsNotRelated
    ld a,h
    cp (ix+3)
    jr nz,rsNotRelated
    ld l,(ix)
    ld h,(ix+1)
    call negative
    ld de,(rsFactor)
    call add16
    ld a,h
    push af
    call absolute
    ld de,(rsFactor+2)
    call divide
    pop af
    bit 7,a
    call nz,negative
    ld a,b
    or c
    ret z
rsNotRelated:
    scf
    ret
rsSame:
    ld (rsJump),hl
    call rsAcc
    ld hl,(rsJump)
    ld a,h
    or l
    ret z
    bit 7,h
    jr z,rsForward
    call negative
    ld (rsJump),hl
    ld hl,(rsC)
    call negative
    ld (rsC),hl
    ld a,1
    jr rsWalker
rsForward:
    xor a
rsWalker:
    ld (rsSide),a
    ld hl,(rsBudget)
    ld de,(rsJump)
    or a
    sbc hl,de
    jp c,rsUnsupported
    ld (rsBudget),hl
rsWalk:
    ld a,(rsSide)
    or a
    jr z,rsEmitStep
    ld hl,(rsFactor)
    ld de,(rsFactor+2)
    call add16
    ld (rsFactor),hl
rsEmitStep:
    call rsAddTerm
    ld a,(rsSide)
    or a
    jr nz,rsWalkNext
    ld hl,(rsFactor+2)
    call negative
    ld de,(rsFactor)
    call add16
    ld (rsFactor),hl
rsWalkNext:
    ld hl,(rsJump)
    dec hl
    ld (rsJump),hl
    ld a,h
    or l
    jr nz,rsWalk
    ret
rsAddTerm:
    ld ix,rsTerms
    ld a,(rsTermsUsed)
    or a
    jr z,rsInsert
    ld b,a
rsSearch:
    push bc
    ld hl,rsFactor
    push ix
    pop de
    ld b,5
rsCompare:
    ld a,(de)
    cp (hl)
    jr nz,rsNotThis
    inc hl
    inc de
    djnz rsCompare
    pop bc
    jr rsAcc
rsNotThis:
    pop bc
    ld de,9
    add ix,de
    djnz rsSearch
rsInsert:
    ld hl,rsTermsUsed
    ld a,(hl)
    cp 101
    jp nc,rsUnsupported
    inc (hl)
rsAppend:
    push ix
    pop de
    ld hl,rsFactor
    ld bc,9
    ldir
    ret
rsAcc:
    ld hl,(rsC)
    ld de,(rsC+2)
    call fKeep
    push ix
    pop hl
    ld de,5
    add hl,de
    push hl
    call rpPair
    call fPlus
    pop bc
    jp rpPut
#include "rpbase.inc"
#include "fractions.inc"
#include "rsanswer.inc"

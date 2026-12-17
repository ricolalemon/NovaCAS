rsAnswer:
    ld a,(opID)
    ld l,a
    ld h,0
    ld de,1
    call rsSave
    xor a
    ld (rsSeen),a
    ld hl,0
    ld (rsTop),hl
    ld (rsDefer),hl
    ld (rsDefer+2),hl
    ld hl,rsPowers
    call rpClear
    ld a,(rsInfinite)
    or a
    jr z,rsRegular
    ld a,(opID)
    or a
    jp nz,rsInfProduct
    ld hl,rsZetaEvaluate
    ld a,2
    call rsTry
    ld a,(rsDefer+2)
    or a
    jr z,rsNumeric
    ld hl,rsPowers
    call rpClear
    call rsZetaEvaluate
    jr rsNumeric
rsRegular:
    ld a,(sqLKind)
    or a
    jr nz,rsUpperMatch
    ld (rsSide),a
    call rsTryGroup
rsUpperMatch:
    ld a,(sqHKind)
    or a
    jr nz,rsNumeric
    ld a,1
    ld (rsSide),a
    call rsTryGroup
rsNumeric:
    ld a,(sqLKind)
    or a
    jr nz,rsTopBound
    ld hl,(sqIndex)
    ld (rsBound),hl
    xor a
    ld (rsSide),a
    call rsTryTerms
rsTopBound:
    ld a,(sqHKind)
    or a
    jr nz,rsStartOutput
    ld hl,(sqStop)
    ld de,1
    call add16
    ld (rsBound),hl
    ld a,1
    ld (rsSide),a
    call rsTryTerms
rsStartOutput:
    call rsInitial
    call rsEmitDeferred
    ld a,(opID)
    or a
    call nz,rsScaleProduct
    ld a,(sqLKind)
    or a
    jr z,rsDrawHigh
    ld (rsSymbol),a
    xor a
    ld (rsSide),a
    ld hl,rsWriteTerm
    call rsForTerms
    ld hl,rsWriteGroup
    call rsForGroups
rsDrawHigh:
    ld a,(sqHKind)
    cp 5
    jr z,rsDrawZeta
    or a
    jr z,rsOutputDone
    ld (rsSymbol),a
    ld a,1
    ld (rsSide),a
    ld hl,rsWriteTerm
    call rsForTerms
    ld hl,rsWriteGroup
    call rsForGroups
    jr rsOutputDone
rsDrawZeta:
    call rsConstants
rsOutputDone:
    ld a,(rsSeen)
    or a
    jr nz,rsOutputEnd
    ld a,(opID)
    add a,'0'
    call put
rsOutputEnd:
    call newline
    jp rsGuard
rsForTerms:
    ld ix,rsTerms
    ld a,(rsTermsUsed)
    jr rsFor
rsForGroups:
    ld ix,rsGroups
    ld a,(rsGroupsUsed)
rsFor:
    or a
    ret z
rsLoop:
    push af
    push hl
    push ix
    push ix
    pop hl
    ld de,rsFactor
    ld bc,9
    ldir
    pop ix
    pop hl
    push hl
    push ix
    ld de,(rsC)
    ld a,d
    or e
    call nz,invokeHL
    pop ix
    pop hl
    ld de,9
    add ix,de
    pop af
    dec a
    jr nz,rsLoop
    ret
rsSave:
    ld (rsY),hl
    ld (rsY+2),de
    ret
rsLoad:
    ld hl,(rsY)
    ld de,(rsY+2)
    ret
rsTotal:
    call fKeep
    call rsLoad
    call fPlus
    jr rsSave
rsTimes:
    call fKeep
    call rsLoad
    call fTimes
    jr rsSave
; HL minus the current pole.
rsDiff:
    ld de,1
    call fKeep
    ld hl,(rsFactor)
    ld de,(rsFactor+2)
    jp fMinus
rsEvaluate:
    ld hl,(rsBound)
    call rsDiff
    ld a,(opID)
    or a
    jr nz,rsMult
    call rpRecip
    ld a,(rsK)
    call rsPow
    call fKeep
    ld hl,(rsC)
    ld de,(rsC+2)
    call fTimes
    ld a,(rsSide)
    or a
    call nz,negative
    jr rsTotal
rsMult:
    ld a,(rsSide)
    or a
    ld a,(rsC)
    jr z,rsExponent
    neg
rsExponent:
    bit 7,a
    jr z,rsExpPos
    neg
    push af
    call rpRecip
    pop af
rsExpPos:
    call rsPow
    jr rsTimes
rsPow:
    ld (rsVal),hl
    ld (rsVal+2),de
    ld b,a
    ld hl,1
    ld de,1
    or a
    ret z
rsPowNext:
    push bc
    call fKeep
    ld hl,(rsVal)
    ld de,(rsVal+2)
    call fTimes
    pop bc
    djnz rsPowNext
    ret
rsLowGroup:
    ld hl,(sqIndex)
    dec hl
    xor a
    jr rsFiniteGroup
rsHighGroup:
    ld hl,(sqStop)
    ld a,1
rsFiniteGroup:
    ld (rsSide),a
    call rsDiff
    dec de
    ld a,d
    or e
    jp nz,rsUnsupported
    bit 7,h
    jp nz,rsUnsupported
    ld a,h
    or l
    ret z
    ld a,h
    or a
    jp nz,rsUnsupported
    ld a,l
    cp 17
    jp nc,rsUnsupported
rsGroupNumeric:
    ld (rsJ),a
    ld l,a
    ld h,0
    ld de,1
    ld a,(opID)
    or a
    jr z,rsAccH
    ld a,(rsC)
    ld b,a
    ld a,(rsSide)
    or a
    ld a,b
    jr nz,rsAccP
    neg
rsAccP:
    call rsExponent
    jr rsGroupNext
rsAccH:
    call rpRecip
    ld a,(rsK)
    call rsPow
    call fKeep
    ld hl,(rsC)
    ld de,(rsC+2)
    call fTimes
    ld a,(rsSide)
    or a
    call z,negative
    call rsTotal
rsGroupNext:
    ld a,(rsJ)
    dec a
    jr nz,rsGroupNumeric
    ret
#include "rsinf.inc"
#include "rswrite.inc"

#include "rsdefer.inc"
#include "product.inc"
#include "wideprint.inc"

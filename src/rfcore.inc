rfCompute:
    ld hl,rpD
    ld de,rpM
    call rpMove
    ld hl,rpD
    call rpDegree
    jp m,badDiv
    ld (rfDenDegree),a
    ld hl,rpD
    call rpFetch
    call rpRecip
    ld (rfLeading),hl
    ld (rfLeading+2),de
    ld bc,rpD
    call rpScale
    ld hl,rpN
    call rpDegree
    ld (rfNumDegree),a
#ifndef RI_ENABLED
    ld a,(opID)
    cp 1
    jp z,rfProduct
#endif

    ld hl,(rfLeading)
    ld de,(rfLeading+2)
    ld bc,rpN
    call rpScale
    ld hl,rpN
    ld de,rpD
    call rpDivide
    ld hl,rpQ
    ld de,rpG
    call rpMove
    ld hl,rpR
    ld de,rpN
    call rpMove
    xor a
    ld (rfSign),a
    call rfFactor
#ifdef RI_ENABLED
    ret
#else
    ld a,(opID)
    cp rpCmdPart
    ld a,rfSequenceBank
    jr nz,rfNext
    ld a,(rfIncomplete)
    or a
    ld a,rpDisplayBank
    jr z,rfNext
    ld a,rfSplitBank
rfNext:
    ld (nextBank),a
    ret
rfProduct:
    ld a,255
    ld (rfSign),a
    call rfFactor
    ld a,(rfNumDegree)
    cp 255
    jr nz,rfNonzero
    ld a,1
    ld (rfZero),a
    jr rfDone
rfNonzero:
    ld hl,rpN
    call rpFetch
    call fKeep
    ld hl,(rfLeading)
    ld de,(rfLeading+2)
    call fTimes
    ld (rfLeading),hl
    ld (rfLeading+2),de
    ld hl,rpN
    call rpMonic
    ld hl,rpN
    ld de,rpD
    call rpMove
    ld a,1
    ld (rfSign),a
    call rfFactor
rfDone:
    ld a,rfSequenceBank
    jr rfNext
#endif
rfFactor:
    ld hl,rpD
    call rpDegree
    ld (rfDegree),a
    or a
    ret z
    call rfFind
    jr nc,rfHit
    ld a,1
    ld (rfIncomplete),a
    ret
rfHit:
    xor a
    ld (rfMultiplicity),a
rfEat:
    ld hl,rfMultiplicity
    inc (hl)
    ld hl,rpA
    ld de,rpD
    call rpMove
    ld hl,rpD
    call rfSynthetic
    ld a,h
    or l
    jr z,rfEat
    ld (rfConst),hl
    ld (rfConst+2),de
rfEach:
    ld a,(rfSign)
    or a
    jr nz,rfProductRecord
    ld hl,rpN
    call rfSynthetic
    call fKeep
    ld hl,(rfConst)
    ld de,(rfConst+2)
    call rpRecip
    call fTimes
    ld (rfSave),hl
    ld (rfSave+2),de
    ld a,(rfMultiplicity)
    call rfAppend
    ld hl,rpD
    ld de,rpB
    call rpMove
    ld bc,rpB
    ld hl,(rfSave)
    ld de,(rfSave+2)
    call rpScale
    ld hl,rpN
    ld de,rpB
    ld bc,rpN
    ld a,'-'
    call rpLinear
    ld hl,rpN
    call rfSynthetic
    ld a,h
    or l
    jp nz,tooBig
    ld hl,rpA
    ld de,rpN
    call rpMove
    jr rfContinue
rfProductRecord:
    ld hl,1
    ld de,1
    call rfAppend
rfContinue:
    ld hl,rfMultiplicity
    dec (hl)
    jp nz,rfEach
    jp rfFactor
rfAppend:
    push hl
    push de
    push af
    ld hl,rfCount
    ld a,(hl)
    cp 30
    jp nc,tooBig
    inc (hl)
    ld e,a
    add a,a
    add a,a
    add a,a
    ld d,0
    ld l,a
    ld h,d
    add hl,de
    ld de,rfList
    add hl,de
    ex de,hl
    ld hl,rfRoot
    ld bc,4
    ldir
    pop af
    ld (de),a
    inc de
    ld b,d
    ld c,e
    pop de
    pop hl
    jp rpPut

#include "rffind.inc"

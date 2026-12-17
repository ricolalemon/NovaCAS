; Collect a DAG in place. Live roots are addressed by offsets from base.
; The children of every nonliteral precede that node. A descending mark
; pass and ascending relocation pass suffice even for shared subtrees.
; No recursion, OS allocation or writes outside the private workspace.
gcMap = lcd+288
gcEnd = lcd+384
gcRootList = lcd+385
gcCompact:
    ld (gcRootList),hl
    ld a,(tCount)
    ld (gcEnd),a
    ld hl,gcMap
    ld de,gcMap+1
    ld bc,95
    ld (hl),0
    ldir
    ld hl,(gcRootList)
gcSeed:
    ld a,(hl)
    inc hl
    or a
    jr z,gcStart
    push hl
    ld e,a
    ld d,0
    ld hl,base
    add hl,de
    ld a,(hl)
    call gcMark
    pop hl
    jr gcSeed
gcStart:
    ld a,(gcEnd)
gcBack:
    dec a
    cp 5
    jr c,gcBeginMove
    push af
    call gcLookup
    pop af
    bit 7,(hl)
    jr z,gcBack
    push af
    call tGet
    jr z,gcLeaf
    ld a,b
    call gcMark
    ld a,c
    call gcMark
gcLeaf:
    pop af
    jr gcBack
gcBeginMove:
    ld hl,gcMap
    xor a
gcBase:
    ld (hl),a
    inc hl
    inc a
    cp 5
    jr c,gcBase
    ld (tCount),a
gcForward:
    ld hl,gcEnd
    cp (hl)
    jr nc,gcRoots
    push af
    call gcLookup
    pop af
    bit 7,(hl)
    jr z,gcAdvance
    push af
    push hl
    call tGet
    jr z,gcKeep
    push af
    ld a,b
    call gcLookup
    ld b,(hl)
    ld a,c
    call gcLookup
    ld c,(hl)
    pop af
gcKeep:
    ; All input nodes are interned, so no two survivors have equal
    ; keys. Move each record once, including records already in place.
    push bc
    push af
    ld a,(tCount)
    call tPtr
    pop af
    pop bc
    ld (hl),a
    inc hl
    ld (hl),b
    inc hl
    ld (hl),c
    pop hl
    ld a,(tCount)
    ld (hl),a
    inc a
    ld (tCount),a
    pop af
gcAdvance:
    inc a
    jr gcForward
gcRoots:
    ld hl,(gcRootList)
gcRelocate:
    ld a,(hl)
    inc hl
    or a
    ret z
    push hl
    ld e,a
    ld d,0
    ld hl,base
    add hl,de
    ld a,(hl)
    push hl
    call gcLookup
    ld a,(hl)
    pop hl
    ld (hl),a
    pop hl
    jr gcRelocate
gcMark:
    call gcLookup
    set 7,(hl)
    ret
gcLookup:
    cp tMax
    jp nc,tNo
    ld l,a
    ld h,0
    ld de,gcMap
    add hl,de
    ret

; Rendering only. Count incoming arcs of reachable nodes in topological
; order, then bind repeated larger expressions. Restore every tag even
; if a definition overflows the screen. User inputs are never rewritten.
cbRoot = lcd+288
cbCount = lcd+289
cbI = lcd+290
cbCost = lcd+291
cbMap = lcd+292
cbRefs = lcd+326
cbSizes = lcd+422
cbLabels: .db "UVBJMKPQRSTZ"
cbLet: .db "LET ",0
cbCompact:
    ld (cbRoot),a
    xor a
    ld (cbCount),a
    ld hl,cbShort
    call protect
    jr nc,cbEnd
    push hl
cbCleanup:
    ld a,(cbCount)
    or a
    jr z,cbFail
    call cbUnbind
    jr cbCleanup
cbFail:
    pop hl
    call puts
cbEnd:
    jp newline
cbShort:
    ld hl,cbRefs
    ld de,cbRefs+1
    ld bc,191
    ld (hl),0
    ldir
    ld a,(cbRoot)
    call cbAdd
    ld a,(tCount)
cbDescend:
    dec a
    cp 5
    jr c,cbInit
    ld (cbI),a
    call cbFind
    ld a,(hl)
    or a
    jr z,cbLower
    ld a,(cbI)
    call tGet
    jr z,cbLower
    ld a,b
    call cbAdd
    ld a,c
    call cbAdd
cbLower:
    ld a,(cbI)
    jr cbDescend
cbInit:
    ld a,5
cbAscend:
    ld hl,tCount
    cp (hl)
    jr nc,cbOutput
    ld (cbI),a
    call cbFind
    ld a,(hl)
    or a
    jr z,cbHigher
    ld a,(cbI)
    call tGet
    jr z,cbHigher
    cp 9
    ld d,5
    jr c,cbFunction
    cp 'a'
    jr nc,cbFunction
    ld d,2
cbFunction:
    ld a,d
    ld (cbCost),a
    ld a,b
    call cbAddCost
    ld a,c
    call cbAddCost
    ld a,(cbI)
    call cbFind
    ld a,(hl)
    cp 2
    jr c,cbStore
    ld b,8
    jr z,cbCompare
    ld b,5
cbCompare:
    ld a,(cbCost)
    cp b
    jr c,cbStore
    call cbBind
cbStore:
    ld a,(cbI)
    call cbMeasure
    ld a,(cbCost)
    ld (hl),a
cbHigher:
    ld a,(cbI)
    inc a
    jr cbAscend
cbOutput:
    ld a,(cbRoot)
    call tOutput
#ifdef CB_PRIMITIVE
    call plusSign
    ld a,'C'
    call put
#endif
    ld a,(cbCount)
    or a
    ret z
    call newline
    ld hl,cbLet
    call puts
cbDefinitions:
    call cbUnbind
    push bc
    call tag
    pop bc
    ld a,b
    call tOutput
    ld a,(cbCount)
    or a
    ret z
    ld a,','
    call put
    jr cbDefinitions
cbAdd:
    cp 5
    ret c
    call cbFind
    inc (hl)
    ret
cbFind:
    ld hl,cbRefs
    jr cbIndex
cbMeasure:
    ld hl,cbSizes
cbIndex:
    ld e,a
    ld d,0
    add hl,de
    ret
cbAddCost:
    call cbMeasure
    ld a,(cbCost)
    add a,(hl)
    inc a
    cp 48
    jr c,cbSum
    ld a,48
cbSum:
    ld (cbCost),a
    ret
cbBind:
    ld a,(cbCount)
    cp 12
    ret nc
    ld hl,cbLabels
    call cbIndex
    ld b,(hl)
    call cbBinding
    ld a,(cbI)
    ld (hl),a
    inc hl
    push hl
    call tPtr
    ld a,(hl)
    ld (hl),b
    pop hl
    ld (hl),a
    ld hl,cbCount
    inc (hl)
    xor a
    ld (cbCost),a
    ret
cbBinding:
    add a,a
    ld hl,cbMap
    jr cbIndex
cbUnbind:
    ld hl,cbCount
    dec (hl)
    ld a,(hl)
    call cbBinding
    ld b,(hl)
    inc hl
    ld c,(hl)
    ld a,b
    call tPtr
    ld a,(hl)
    ld (hl),c
    ret

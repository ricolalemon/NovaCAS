; Bottom-up rewrite of a shared expression. Handles of the two
; children always precede a newly interned expression. Retain guards
; on reciprocals, logarithms and square roots.
vMap = lcd+312
vIndex = base+40
#ifndef MAKE_ONLY
vSimplify:
    ld a,(tMark)
    ld (vEnd),a
    xor a
    ld (tMark),a
    ld hl,vWalk
    call protect
    ld a,(tCount)
    ld (tMark),a
    ret
vEnd = base+41
vWalk:
    xor a
vNext:
    ld (vIndex),a
    call tGet
    jr z,vKeep
    cp '^'
    jr z,vBuild
    cp 'A'
    jr nc,vKeep
vBuild:
    push af
    ld a,b
    call vRead
    ld b,a
    ld a,c
    call vRead
    ld c,a
    pop af
    call vMake
    jr vSave
vKeep:
    ld a,(vIndex)
vSave:
    ld c,a
    ld a,(vIndex)
    call vLocate
    ld (hl),c
    ld a,(vIndex)
    inc a
    ld hl,vEnd
    cp (hl)
    jr c,vNext
    ld a,(tRoot)
    call vRead
    ld (tRoot),a
    ret
vRead:
    call vLocate
    ld a,(hl)
    ret
vLocate:
    ld l,a
    ld h,0
    ld de,vMap
    add hl,de
    ret
#endif
#ifndef NUMBERS_ONLY
vMake:
    cp '+'
    jp z,vPlus
    cp '-'
    jp z,vNumbers
    cp '*'
    jp z,vNumbers
    cp '^'
    jp nc,tMake
    cp 4
    jr z,vLn
    cp 6
    jr z,vSqrt
    cp 7
    jp nc,tMake
    inc b
    dec b
    jp nz,tMake
    cp 2
    jr z,vOne
    cp 5
    jr z,vOne
    xor a
    ret
vSqrt:
    dec b
    jr z,vOne
    inc b
    jp nz,tMake
    xor a
    ret
vLn:
    dec b
    jr z,vZero
    inc b
    push bc
    ld a,b
    call tGet
    cp 5
    ld a,b
    pop bc
    ret z
    ld a,4
    jp tMake
vZero:
    xor a
    ret
vOne:
    ld a,1
    ret
; Match both orders of sin(u)^2 + cos(u)^2, requiring the SAME u.
vPlus:
    push bc
    ld a,b
    call vSquare
    jr nz,vNotTrig
    pop de
    push de
    push bc
    ld a,e
    call vSquare
    pop de
    jr nz,vNotTrig
    ld a,d
    cp b
    jr nz,vNotTrig
    ld a,e
    add a,c
    cp 3
    pop bc
    jr z,vOne
    jr vAdd
vNotTrig:
    pop bc
vAdd:
    ld a,'+'
    jr vNumbers
vSquare:
    call tGet
    cp '^'
    ret nz
    ld a,c
    cp 2
    ret nz
    ld a,b
    call tGet
    ld c,a
    cp 1
    ret z
    cp 2
    ret
#endif
; Fold small nonnegative integer combinations, and let the general
; constructor keep a symbolic result if the pair is not numeric.
vNumbers:
    push af
    push bc
    ld a,b
    call tGet
    jr nz,vPass
    ld a,b
    or a
    jr nz,vPass
    ld h,b
    ld l,c
    pop de
    push de
    push hl
    ld a,e
    call tGet
    pop de
    jr nz,vPass
    ld a,b
    or a
    jr nz,vPass
    pop hl
    pop af
    push af
    push hl
    ld h,b
    ld l,c
    cp '+'
    jr nz,vNotSum
    add hl,de
    jr vGood
vNotSum:
    cp '-'
    jr nz,vMul
    ex de,hl
    or a
    sbc hl,de
    jr c,vPass
    jr vGood
vMul:
    ld a,l
    or e
    bit 7,a
    jr nz,vPass
    call mul16
vGood:
    pop bc
    pop af
    ld b,h
    ld c,l
    jp tConst
vPass:
    pop bc
    pop af
    jp tMake

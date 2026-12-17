xcExtra:
    cp 'i'
    jr nz,xcFindName
    ld a,'&'
    jp put
xcFindName:
    ld hl,xTokens
xcSeek:
    cp (hl)
    inc hl
    jr z,xcKnown
    push af
    call xSkip
    pop af
    ld d,a
    ld a,(hl)
    or a
    ld a,d
    jr nz,xcSeek
    jp tNo
xcKnown:
    cp 'n'
    jp z,puts
    push bc
    call puts
    pop af
    call tOutput
    jp endBracket


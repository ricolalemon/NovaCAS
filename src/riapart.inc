; APART may use the same verified quadratic residues. Until the
; extraction is complete leave all old records and the residual intact.
riApart:
    ld hl,endout
    ld (outptr),hl
    ld hl,result
    ld de,rpN
    ld bc,128
    ldir
    ld hl,lcd
    ld de,rfList
    ld bc,135
    ldir
    ld a,(base+45)
    ld (rfCount),a
    xor a
    ld (riNumQuad),a
    ld (riHas4),a
    ld hl,riQuadratics
    call protect
    jr c,riShow
    ld a,(riHas4)
    or a
    jr nz,riShow
    ld hl,rpN
    call rpDegree
    jp p,riShow
    xor a
    ld (base+52),a
    ld hl,result
    call rpClear
    ld hl,rfList
    ld de,lcd
    ld bc,135
    ldir
    ld a,(riNumQuad)
    ld (rfQuadratics),a
riShow:
    ld a,rpDisplayBank
    jp riNext

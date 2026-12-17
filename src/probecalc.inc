pxStart:
    ld de,afterprobe
    jp beginEngine
afterprobe:
    jr c,pxNumeric
    ld a,(special)
    or a
    jr nz,pxNumeric
    ld a,'X'
    call tag
    ld hl,(point)
    call signedNum
    call newline
    ld hl,horner
    call protect
    jr nc,showProbe
pxNumeric:
    ld a,67
    ld (nextBank),a
    jp doneEngine
showProbe:
    ld a,'Y'
    call tag
    ld hl,(yvalue)
    ld de,(poly+16)
    call frac
    call newline
    ld a,'D'
    call tag
    ld hl,(slope)
    ld de,(poly+16)
    call frac
    call newline
    ld a,'T'
    call tag
    ld hl,tangent
    call card
    jp doneEngine
horner:
    ld hl,0
    ld (yvalue),hl
    ld (slope),hl
    ld ix,poly+14
    ld b,8
hornerNext:
    ld hl,(slope)
    ld de,(point)
    call mul16
    ld de,(yvalue)
    call add16
    ld (slope),hl
    ld hl,(yvalue)
    ld de,(point)
    call mul16
    ld e,(ix+0)
    ld d,(ix+1)
    call add16
    ld (yvalue),hl
    dec ix
    dec ix
    djnz hornerNext
    ret
tangent:
    xor a
    ld (nonzero),a
    ld hl,(slope)
    ld de,(poly+16)
    call reduce
    ld a,1
    call term
    ld hl,(slope)
    ld de,(point)
    call mul16
    call negative
    ld de,(yvalue)
    call add16
    ld de,(poly+16)
    call reduce
    xor a
    call term
    jp fmtZero

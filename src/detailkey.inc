; WINDOW: extra algebra for polynomials. Display the leading coefficient,
; exact rational linear factors found and a monic residual factor.
factoring = base+80
snapshot  = temp+psize+80
detailsKey:
    ld a,(editing)
    cp 3
    ld hl,4
    jr z,expandAt
requestDetails:
    ld hl,details
    call runCommand
    jr nz,expandKey
    ld a,(special)
    or a
    jr nz,expandKey
    ld hl,0
    ld (point),hl
    jr detailsShow
expandKey:
    ld hl,0
expandAt:
    ld a,l
    or a
    jp p,expandPositive
    ld a,4
expandPositive:
    cp 5
    jr c,expandSelected
    xor a
expandSelected:
    ld l,a
    ld h,0
    ld (point),hl
    ld hl,expand
    call runCommand
    jp nz,scan
detailsShow:
    ld a,3
    ld (editing),a
    jp refresh
details:
    ld de,afterdetails
    jp beginEngine
afterdetails:
    jp c,parseError
    ld a,(special)
    or a
    jp nz,doneEngine
    ld a,13
    call checkQuartic
    ld a,65
    jp extraScan
expand:
    ld (oldsp),sp
    ld a,59
    jp extraScan

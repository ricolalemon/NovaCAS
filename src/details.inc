detailsStart:
    ld hl,poly
    ld de,snapshot
    ld bc,psize
    ldir
    ld a,'F'
    call tag
    ld hl,factor
    call card
    xor a
    ld (factoring),a
    ld hl,snapshot
    ld de,poly
    ld bc,psize
    ldir
    ld hl,atOrigin
    call puts
    ld hl,(poly)
    ld de,(poly+16)
    call frac
    call newline
    ld hl,second
    call puts
    ld hl,deriveTwice
    call card
    ld hl,stationary
    call puts
    ld hl,stationRoots
    call card
    jp doneEngine

deriveTwice:
    call differentiate
    jp derivative
stationRoots:
    ld hl,snapshot
    ld de,poly
    ld bc,psize
    ldir
    call differentiate
    jp roots
atOrigin: .db "Y(0)=",0
second: .db "D2=",0
stationary: .db "D=0: X=",0

factor:
    ld a,(special)
    cp 13
    jp z,mathSlot+3
    ld ix,poly
    call degree
    cp $ff
    jp z,original
    or a
    jp z,original
    add a,a
    ld e,a
    ld d,0
    ld hl,poly
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    ld de,(poly+16)
    call reduce
    bit 7,h
    jr z,factorLead
    call minus
    call negative
factorLead:
    ld a,d
    or a
    jr nz,factorFraction
    ld a,e
    dec a
    jr nz,factorFraction
    call magnitude
    jr factorBody
factorFraction:
    call frac
    ld a,'*'
    call put
factorBody:
    ld a,1
    ld (factoring),a
    jp rootsStart

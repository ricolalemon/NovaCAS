tInt:
    call tSafe
    push af
    call tGet
    pop de
    jp nz,tNotC
    ld b,d
    ld c,4
    ld a,'*'
    jp tMake
tNotC:
    cp '*'
    jr z,tProduct
    cp '/'
    jr nz,tOtherI
    ld a,c
    push bc
    call tGet
    pop bc
    jp nz,tRatioI
    ld hl,tQuotI
    jp tRun
tOtherI:
    cp '^'
    jp z,gPower
    cp 8
    jp c,gUnary
    ld hl,tITable
    jp tSelect
tProduct:
    ld a,b
    push bc
    call tGet
    pop bc
    ld hl,tScaleI
    jp z,tRun
    ld a,c
    push bc
    call tGet
    pop bc
    ld hl,tScaleR
    jp z,tRun
    push bc
    call gMix
    pop bc
    jr c,gReturn
    push bc
    call tPartsCheck
    pop de
    jp nz,vTryParts
    ld hl,tParts
    jp tSelect
gReturn:
    ret
; Recognize X*f(X) in either order. Z when the inner argument is X.
tPartsCheck:
    ld a,b
    cp 4
    ld a,c
    jr z,tPartsCheckR
    cp 4
    ret nz
    ld a,b
tPartsCheckR:
    call tGet
    ld d,a
    ld a,b
    cp 4
    ld a,d
    ret

tQuotI:  .db "iv/",0
tScaleI: .db "uj*",0
tScaleR: .db "iv*",0
tITable:
    .db "Xom^m/",0
    .db "+ij+",0,"-ij-",0
    .db "^up^p/r/",0
    .db 1,"ku",2,"-r/",0,2,"u",1,"r/",0
    .db 4,"uu",4,"l-*r/",0,5,"u",5,"r/",0
    .db 6,"mu*u",6,"*n/r/",0,0
tParts:
    .db 4,"om^m/o",4,"lm/-*",0
    .db 5,"ol-o",5,"*",0
    .db 1,"o",1,"oo",2,"*-",0
    .db 2,"oo",1,"*o",2,"+",0,0


; u' * f(u) where the two subtrees match structurally.
tSub:
    push de
    ld a,e
    call tGet
    push af
    push bc
    ld a,b
    call tDiff
    pop bc
    pop hl
    pop de
    cp d
    jp nz,tNo
    ld a,h
    ld hl,tSubTable
    jp tSelect
tSubTable:
    .db 1,"ku",2,"-",0,2,"u",1,0,5,"u",5,0,0

; Integral of v'/v on each interval on which v is nonzero.
tRatioI:
    push bc
    call gRatio
    pop bc
    ret c
    push bc
    ld a,c
    call tDiff
    pop bc
    cp b
    jp nz,tNo
    ld b,c
    ld c,0
    ld a,8
    jp tIntern

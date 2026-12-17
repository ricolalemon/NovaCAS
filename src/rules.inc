; Derivatives and primitives are constructed as DAGs, using short
; postfix recipes. u,v = children, d,e = derivatives, i,j = integrals,
; k..o = 0,1,2,3,X. r requires a nonzero constant du. p/h adjust v.
tValue:
    ld a,(tRoot)
    jp tOutput
tDerivative:
    ld a,(tRoot)
    call tDiff
    jp tOutput

tDiff:
    call tSafe
    call tGet
    ret z
    cp '^'
    jr z,tPowerDiff
    cp 'A'
    jr c,tRegular
    cp 'a'
    jr c,tVarDiff
    ld hl,special
    ld e,a
    ld a,(hl)
    cp 42
    ld a,e
    jp z,mathSlot+9
tVarDiff:
    ld hl,diffVar
    cp (hl)
    ld a,0
    ret nz
    inc a
    ret
tPowerDiff:
    push bc
    ld a,c
    call tGet
    pop bc
    ld hl,tDGeneral
    jr nz,tRun
    ld hl,tDPower
    jr tRun
tRegular:
    cp '/'
    jr nz,tGeneralDiff
    push bc
    ld a,c
    call tGet
    pop bc
    ld hl,tConstantDivisor
    jr z,tRun
    ld a,'/'
tGeneralDiff:
    ld hl,tDTable
tSelect:
    ld d,a
tFind:
    ld a,(hl)
    inc hl
    or a
    jp z,tNo
    cp d
    jr z,tRun
tNextRule:
    ld a,(hl)
    inc hl
    or a
    jr nz,tNextRule
    jr tFind
tRun:
    ld a,(hl)
    inc hl
    or a
    jp z,tResult
    cp 'a'
    jr c,tOperator
    push hl
    push bc
    cp 'k'
    jr c,tRecursive
    cp 'p'
    jr nc,tSpecial
    ; 'm' means two, as in k,l,m,n,o. 'h' decrements an exponent.
tSmall:
    sub 'k'
    jr tSave
tRecursive:
    cp 'h'
    jr z,tMinusOne
    cp 'i'
    jr nc,tRecurseI
    cp 'd'
    ld a,b
    jr z,tRecurseD
    ld a,c
tRecurseD:
    call tDiff
    jr tSave
tRecurseI:
    cp 'i'
    ld a,b
    jr z,tCallI
    ld a,c
tCallI:
    call mathSlot+3
    jr tSave
tSpecial:
    cp 'u'
    jr c,tCheckSlope
    ld a,b
    jr z,tSave
    ld a,c
    jr tSave
tCheckSlope:
    cp 'p'
    jr z,tPlusOne
    ld a,b
    call tDiff
    or a
    jp z,tNo
    push af
    call tGet
    jp nz,tNo
    pop af
    jr tSave
tPlusOne:
    ld a,c
    call tGet
    jp nz,tNo
    inc bc
    bit 7,b
    jp nz,tooBig
    jr tAdjusted
tMinusOne:
    ld a,c
    call tGet
    dec bc
tAdjusted:
    call tConst
    jr tSave
tOperator:
    pop de
    cp 9
    jr c,tUnary
    ex (sp),hl
    push bc
    ld b,h
    ld c,d
    jr tConstruct
tUnary:
    push hl
    push bc
    ld b,d
    ld c,0
tConstruct:
    call tMake
tSave:
    pop bc
    pop hl
    push af
    jp tRun
tResult:
    pop af
    ret

tConstantDivisor: .db "dv/",0
tDPower: .db "vuh^*d*",0
tDGeneral: .db "uv^eu",4,"*vd*u/+*",0
tDTable:
    .db "+de+",0,"-de-",0
    .db "*dv*ue*+",0,"/dv*ue*-vm^/",0
    .db 1,"du",2,"*",0,2,"kdu",1,"*-",0,3,"du",2,"m^/",0
    .db 4,"du/",0,5,"du",5,"*",0,6,"dmu",6,"*/",0,7,"kd-um^/",0,8,"du/",0,0

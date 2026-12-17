; Extra roots for the tree evaluator. Work only with known positive
; literal integer powers and recognizable arguments.
tRaised:
    ld a,c
    push bc
    call tGet
    pop bc
    jp nz,tNo
    ld a,b
    cp 4
    jr z,tZero
    call tGet
    ld d,a
    ld a,b
    cp 4
    jp nz,tNo
    ld a,d
    cp '-'
    jr z,tRootC
    cp '+'
    jp nz,tNo
    call minus
tRootC:
    ld a,c
    call tGet
    jp nz,tNo
    ld h,b
    ld l,c
    jp number
tZero:
    xor a
    jp tOutput
tTrigSq:
    ld a,b
    call tGet
    cp '^'
    jp nz,tNo
    ld a,b
    cp 4
    jp nz,tNo
    ld a,c
    cp 2
    jp nz,tNo
    ld hl,tWave
    jp puts
tWave: .db "#$(K*PI)  K>=0",0
tBi:
    ld d,a
    ld a,b
    cp 4
    ld a,d
    jr nz,tBinom
    cp '-'
    jr z,tRootC
    call minus
    jr tRootC
tBinom:
    push af
    push bc
    ld a,b
    call tGet
    cp '^'
    jp nz,tNo
    ld a,b
    cp 4
    jp nz,tNo
    ld a,c
    call tGet
    jp nz,tNo
    pop de
    push bc
    ld a,e
    call tGet
    jp nz,tNo
    ld h,b
    ld l,c
    pop bc
    pop af
    cp '-'
    call z,negative
    ld de,1
    jp polar

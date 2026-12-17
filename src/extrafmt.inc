pExtra:
    cp 'z'
    ld hl,fInfinity
    jp z,puts
    cp 's'
    jp z,jSelf
    cp 't'
    jr c,jFirst
    sub 7
    jr pBasic
jFirst:
    cp 'q'
    jp z,pGaussOne
    cp 'r'
    jp z,pGaussRoot
    cp 'g'
    jp z,pPhi
    cp 'h'
    jp z,pKummer
    cp 'i'
    jr z,pImag
    cp 'n'
    jr z,pPiName
    cp 'j'
    jr c,pBasic
    sub 4
pBasic:
    sub 'a' 
    cp 16
    jp nc,tNo
    push af
    push bc
    add a,a
    ld e,a
    ld d,0
    ld hl,pNames
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
    call puts
    pop af
    call tOutput
    pop af
    cp 14
    jr nz,jNotE
    ld hl,jModulus
    call puts
    jp endBracket
jNotE:
    cp 4
    call z,endBracket
    jp endBracket
jModulus: .db ",2",0
pImag:
    ld a,'&'
    jp put
pPiName:
    ld hl,pPiText
    jp puts
pNames: .dw pAtanName,pAsinName,pEiName,pSiName,pCiName,pReName,pImName,pErfName,pErfiName,pDummyName,pFsName,pFcName
    .dw jClausen,jSign,jElliptic,jDilog
jClausen: .db "CL2(",0
jSign: .db "SIGN(",0
jElliptic: .db "ELLIPTICE(",0
jDilog: .db "LI2(",0
pPiText: .db "PI",0
pReName: .db "RE(",0
pImName: .db "IM(",0
pErfName: .db "ERF(",0
pErfiName: .db "ERFI(",0
pDummyName: .db 0
pFsName: .db "FRESNELS(",0
pFcName: .db "FRESNELC(",0

pAtanName: .db "ATAN(",0
pAsinName: .db "ASIN(",0
pEiName: .db "EI(",0
pSiName: .db "SI(",0
pCiName: .db "CI(ABS(",0
pPhi:
    push bc
    ld hl,pPhi1
    call puts
    pop bc
    push bc
    ld a,b
    call tOutput
    ld hl,pPhi2
    call puts
    pop bc
    ld a,c
    call tOutput
    ld hl,pPhi3
    jp puts
pPhi1: .db "RE(PHI(-EXP(2*&*(",0
pPhi2: .db ")),1,(",0
pPhi3: .db ")/(2*&)))",0
pGaussOne:
    ld hl,pGauss1
    jr pHyper
pGaussRoot:
    ld hl,pGauss2
    jr pHyper
pKummer:
    ld hl,pKumName
pHyper:
    push bc
    call puts
    pop bc
    push bc
    ld a,b
    call tOutput
    ld hl,pKumPlus
    call puts
    pop bc
    push bc
    ld a,b
    call tOutput
    ld a,','
    call put
    pop bc
    ld a,c
    call tOutput
    jp endBracket
pKumName: .db "HYP1F1(",0
pKumPlus: .db ",1+",0

pGauss1: .db "HYP2F1(1,",0
pGauss2: .db "HYP2F1(-1/2,",0

; Pure compositions of sin and cos are entire. Emit one recurrence
; shared across the layers, innermost first. A Maclaurin expansion
; suffices globally. This also avoids quadratic display growth.
jSelf:
    push bc
    ld hl,jSelf1
    call puts
    pop bc
    push bc
    ld a,c
    call tOutput
    ld hl,jSelf2
    call puts
    pop af
    call tOutput
    ld hl,jSelf3
    jp puts
jSelf1: .db "SUM(N=0..INF,(",0
jSelf2: .db ")^N*SUM(K=0..N,(-1)^(N-K)*LN(",0
jSelf3: .db ")^K/(K!*(N+1)^(N-K+1))))",0


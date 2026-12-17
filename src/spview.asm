; Render the exact result. Differentiation and integration map each
; nonzero monomial to a distinct monomial, so no recollection is needed.
#include "shared.inc"
#include "spstate.inc"
svFirst = sFence-600
svBegin = lcd+380
svLast = lcd+382
svNow = lcd+384
svOp = lcd+386
svSeen = lcd+388
svDegree = lcd+389
svCount = lcd+391
.org mathSlot
    jp svMain
    jp syntaxError
    jp syntaxError
svMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,result
    ld de,svFirst
    ld bc,600
    ldir
    call clearRows
    ld hl,svDraw
    call protect
    jr nc,svCheck
    push hl
    call clearRows
    pop hl
    call puts
    call newline
svCheck:
    ld a,(lines)
    cp 25
    jp c,doneEngine
    ; Exactly filling the final row is ambiguous with dropped text.
    call clearRows
    ld hl,svFull
    call puts
    call newline
    jp doneEngine
svDraw:
    ld hl,0
    ld (svOp),hl
    ld hl,svFirst
    ld de,(spRest)
    add hl,de
    ld (svBegin),hl
    ld bc,(spSize)
    add hl,bc
    ld (svLast),hl
    ld a,d
    or e
    jr nz,svRemainder
    ld a,(spMode)
    cp 4
    jp z,svFact
    or a
    jr z,svExpand
    dec a
    ld hl,svGradient
    jr z,svList
    dec a
    ld hl,svHessian
    jr z,svList
    ld hl,svPrimitive
    jr svList
svExpand:
    ld a,'F'
    call tag
    call svTerms
    ld hl,svDeg
    call puts
    ld a,(svCount)
    or a
    jr z,svEmpty
    ld hl,(svDegree)
    call number
    jr svNumber
svEmpty:
    ld a,'-'
    call put
svNumber:
    ld hl,svSize
    call puts
    ld a,(svCount)
    ld l,a
    ld h,0
    call number
    call newline
    jr svGuards
svRemainder:
    ld a,'Q'
    call tag
    call svTerms
    ld hl,(svBegin)
    ld (svLast),hl
    ld hl,svFirst
    ld (svBegin),hl
    ld a,'R'
    call tag
    call svTerms
    ld hl,svBy
    call puts
    ld a,(spDivisor)
    call tOutput
    call newline
    jr svGuards
svList:
    ld a,(hl)
    or a
    jr z,svGuards
    ld b,a
    inc hl
    ld a,(hl)
    inc hl
    ld c,a
    ld (svOp),bc
    ld a,(spFlags)
    cpl
    and (hl)
    inc hl
    push hl
    jr nz,svNextCard
    call puts
    call svTerms
svNextCard:
    pop hl
svNextTag:
    ld a,(hl)
    inc hl
    or a
    jr nz,svNextTag
    jr svList
svGuards:
    ld a,(spGuards)
    or a
    ret z
    ld b,a
    ld hl,spList
svGuard:
    push bc
    push hl
    ld a,(hl)
    push af
    ld hl,svIf
    call puts
    pop af
    call tOutput
    ld hl,svNotZero
    call puts
    call newline
    pop hl
    inc hl
    pop bc
    djnz svGuard
    ret
svTerms:
    call svInline
    jp newline
svInline:
    xor a
    ld (svSeen),a
    ld (svCount),a
    ld hl,0
    ld (svDegree),hl
    ld hl,(svBegin)
svLoop:
    ld (svNow),hl
    ld de,(svLast)
    or a
    sbc hl,de
    jr z,svEnd
    ld hl,(svNow)
    ld de,spTmp
    ld bc,7
    ldir
    ld a,(svOp+1)
    or a
    jr z,svOutput
    bit 7,a
    jr nz,svIntegrate
    call svDifferentiate
    jr c,svSkip
    ld a,(svOp)
    or a
    jr z,svOutput
    call svDifferentiate
    jr c,svSkip
svOutput:
    call svWrite
svSkip:
    ld hl,(svNow)
    ld de,7
    add hl,de
    jr svLoop
svEnd:
    ld a,(svSeen)
    or a
    jr nz,svEndSign
    ld a,'0'
    call put
svEndSign:
    ld a,(svOp+1)
    bit 7,a
    ret z
    ld hl,svAddC
    jp puts
svIntegrate:
    and 127
    call svIndex
    inc (hl)
    ld e,(hl)
    ld d,0
    ld hl,1
    call svScale
    jr svOutput
svIndex:
    ld e,a
    ld d,0
    ld hl,spTmp-1
    add hl,de
    ret
svDifferentiate:
    call svIndex
    ld a,(hl)
    or a
    scf
    ret z
    dec (hl)
    ld l,a
    ld h,0
    ld de,1
svScale:
    call fKeep
    ld hl,(spNum)
    ld de,(spDen)
    call fTimes
    ld (spNum),hl
    ld (spDen),de
    or a
    ret
#include "spwrite.inc"
#include "spfactfmt.inc"
#include "fractions.inc"

svGradient:
    .db 1,0,0,"DX=",0,2,0,1,"DY=",0,3,0,2,"DA=",0,0
svHessian:
    .db 1,1,0,"DXX=",0,1,2,1,"DXY=",0,1,3,2,"DXA=",0
    .db 2,2,1,"DYY=",0,2,3,3,"DYA=",0,3,3,2,"DAA=",0,0
svPrimitive:
    .db 129,0,0,"IX=",0,130,0,1,"IY=",0,131,0,2,"IA=",0,0
svAddC: .db "+C",0
svIf: .db "IF ",0
svNotZero: .db "!=0",0
svBy: .db "BY=",0
svDeg: .db "DEG=",0
svSize: .db " TERMS=",0
svFull: .db "OUTPUT LIMIT",0

; Higher derivatives and Taylor polynomials. Each pass visits a shared
; node just once. Compact after a pass, keeping prior samples and the
; live expression, so space follows the result rather than its history.
#include "shared.inc"
#include "hdstate.inc"
#define HD_ENGINE 1
kMap = lcd+288
pSlots = result+128
hdRoots = result+64
hdNa = result+156
hdDa = result+158
hdN = result+160
hdD = result+162
.org fullSlot
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,endout
    ld (outptr),hl
    ld hl,hdRun
    call protect
    jr c,hdFailed
    ld (hdAnswer),a
    ld a,hdViewBank
    ld (nextBank),a
    jp doneEngine
hdFailed:
    ; A range or DAG limit during Taylor expansion is recoverable.
    ; The CAS can replay the untouched input with rescaled rational
    ; jets. Never reinterpret a domain error as a removable point.
    ld a,(hdMode)
    cp 2
    jr nz,hdReport
    ld a,(hdOrder)
    cp 13
    jr nc,hdReport
    ld de,tSpace
    or a
    sbc hl,de
    add hl,de
    jr z,hdRetry
    ld de,errRange
    or a
    sbc hl,de
    add hl,de
    jr nz,hdReport
hdRetry:
    ld a,115
    ld (nextBank),a
    jp doneEngine
hdReport:
    ; tNo points to a string under the overlay. Do not dereference it.
    ld de,unknown
    or a
    sbc hl,de
    add hl,de
    jr nz,hdError
    ld hl,hdNo
hdError:
    push hl
    call clearRows
    pop hl
    call puts
    call newline
    ld a,16
    ld (special),a
    jp doneEngine
hdNo: .db "UNSOLVED",0
hdDomain: .db "CHECK REGULAR POINT",0

hdRun:
    xor a
    ld (hdDegree),a
    ld (hdSmooth),a
    ld a,(hdMode)
    or a
    jr z,hdStart
    ; Simplify the replacement in its own scope before insertion. X
    ; inside a replacement is a free symbol, never replaced recursively.
    ld a,(kAt)
    ld b,a
    ld a,(hdTarget)
    push af
    ld a,4
    ld (hdTarget),a
    ld (kAt),a
    ld a,b
    call kFixed
    ld (kAt),a
    pop af
    ld (hdTarget),a
    ld a,(hdMode)
    cp 3
    ld a,(tRoot)
    jp z,kFixed
    ld a,(hdMode)
    cp 2
    jr z,hdAtPoint
    ld a,(hdOrder)
hdAtPoint:
    ld (hdSmooth),a
    ; Check the original domain even if differentiating drops a pole.
    ld a,(tRoot)
    call kFixed
    call hdRemember
    ld hl,hdSmooth
    ld (hl),0
    call hdCollect
hdStart:
    ld a,(hdIndex)
    ld hl,hdOrder
    cp (hl)
    jr z,hdFinish
    ld a,(hdMixed)
    or a
    jr z,hdOnlyVar
    ld a,(hdIndex)
hdOnlyVar:
    ld e,a
    ld d,0
    ld hl,hdVars
    add hl,de
    ld a,(hl)
    ld (diffVar),a
    call hdDerivative
    ld (tRoot),a
    ld hl,hdIndex
    inc (hl)
    ld a,(hdMode)
    cp 2
    jr nz,hdReclaim
    call hdCollect
    ld a,(tRoot)
    call kFixed
    call hdRemember
hdReclaim:
    call hdCollect
    jr hdStart
hdFinish:
    ld a,(hdMode)
    cp 1
    ld a,(tRoot)
    jp z,kFixed
    ret
hdRemember:
    ld b,a
    ld a,(hdMode)
    cp 2
    ret nz
    ld hl,hdDegree
    ld e,(hl)
    inc (hl)
    ld d,0
    ld hl,hdTerms
    add hl,de
    ld (hl),b
    ret
hdCollect:
    ld a,(tCount)
    cp 23
    ret c
    ld hl,hdRoots
    ld (hl),tRoot-base
    inc hl
    ld (hl),kAt-base
    inc hl
    ld a,(hdDegree)
    or a
    jr z,hdGc
    ld b,a
    ld a,hdTerms-base
hdKeep:
    ld (hl),a
    inc hl
    inc a
    djnz hdKeep
hdGc:
    ld (hl),0
    ld hl,hdRoots
    jp gcCompact
#include "compact.inc"

hdDerivative:
    ld hl,kMap
    ld de,kMap+1
    ld bc,95
    ld (hl),255
    ldir
    call mkPi
    ld (pSlots+4),a
    ld a,(tRoot)
hdDerive:
    call tSafe
    ld l,a
    ld h,0
    ld de,kMap
    add hl,de
    ld a,(hl)
    cp 255
    ret nz
    push hl
    or a
    sbc hl,de
    ld a,l
    call hdNode
    pop hl
    ld (hl),a
    ret
hdNode:
    push af
    call tGet
    jr z,hdConst
    cp 'n'
    jr z,hdConst
    cp 'X'
    jr z,hdSymbol
    cp 'A'
    jr z,hdSymbol
    cp 'Y'
    jr nz,hdOp
hdSymbol:
    ld hl,diffVar
    cp (hl)
    jr nz,hdConst
    pop hl
    ld a,1
    ret
hdConst:
    pop hl
    xor a
    ret
hdOp:
    push af
    push bc
    ld a,b
    call hdDerive
    pop bc
    push bc
    push af
    ld a,c
    call hdDerive
    ld (pSlots+7),a
    pop de
    pop bc
    pop hl
    pop af
    ld (pSlots+15),a
    ld a,d
    ld (pSlots+3),a
    ld a,b
    ld (pSlots),a
    ld a,c
    ld (pSlots+1),a
    ld a,(pSlots+7)
    or d
    ret z
    ld a,h
    cp '^'
    jr z,hdPower
    cp '/'
    jp z,hdRaisedQuot
    cp 9
    jr c,hdUnary
    cp 'a'
    jr c,hdBasic
hdUnary:
    ld a,(pSlots+15)
    ld (pSlots+1),a
hdBasic:
    ld d,h
    ld hl,hdRules
hdLookup:
    ld a,(hl)
    inc hl
    or a
    jp z,tNo
    cp d
    jp z,pRun
hdSkip:
    ld a,(hl)
    inc hl
    or a
    jr nz,hdSkip
    jr hdLookup
hdPower:
    ld a,(pSlots+7)
    or a
    ld hl,hdGeneral
    jp nz,pRun
    inc c
    dec c
    ld a,0
    ret z
    ld hl,hdExponent
    jp pRun
hdQuotient:
    ld a,(pSlots+7)
    or a
    ld hl,hdByConstant
    jp z,pRun
    inc d
    dec d
    ld hl,hdQuot
    jp nz,pRun
    ld hl,hdConstNumer
    jp pRun
hdExponent: .db "BAB1-^*D*",0
hdGeneral: .db "PHA",4,"*BD*A/+*",0
hdByConstant: .db "DB/",0
hdQuot: .db "DB*AH*-B2^/",0
hdConstNumer: .db "0AH*-B2^/",0
hdRules:
    .db "+DH+",0,"-DH-",0,"*DB*AH*+",0
    .db 1,"DA",2,"*",0,2,"0DA",1,"*-",0,3,"DA",2,"2^/",0
    .db 4,"DA/",0,5,"DB*",0,6,"DA012/-^*2/",0,7,"0D-A2^/",0,8,"DA/",0
#include "xdtable.inc"
pNumber:
    jp tNo
#include "postfix.inc"

; Preserve exact expression syntax when folding a scalar would exceed
; the signed rational limit. Division errors and tree errors propagate.
hdBuild:
    ld hl,hdSmooth
    inc (hl)
    dec (hl)
    jr z,hdTry
    push af
    push bc
    call hdRegular
    pop bc
    pop af
    jr hdTry
; A Taylor remainder O(T^(n+1)) requires local smoothness even for
; n=0. Reject known branch endpoints rather than sampling a zero.
hdRegular:
    inc b
    dec b
    jr nz,hdBoundary
    cp 'u'
    jr z,hdKink
    cp $81
    jr z,hdKink
    cp 6
    jr z,hdKink
    cp 't'
    jr z,hdKink
    cp '^'
    ret nz
    ld a,c
    call moGet
    jr c,hdKink
    or a
    jr nz,hdKink
    dec de
    ld a,d
    or e
    ret z
    jr hdKink
hdBoundary:
    cp 'b'
    jr z,hdBothEnds
    cp $80
    jr z,hdBothEnds
    cp $86
    jr z,hdAtOne
    cp 'w'
    ret nz
hdAtOne:
    dec b
    ret nz
    jr hdKink
hdBothEnds:
    ld a,b
    call moGet
    ret c
    or a
    ret nz
    call absolute
    or a
    sbc hl,de
    ret nz
hdKink:
    ld hl,hdDomain
    jp problem
hdTry:
    push af
    push bc
    ld hl,(catchsp)
    push hl
    ld hl,hdFoldFailed
    push hl
    ld (catchsp),sp
    call hdConstruct
    pop hl
    pop hl
    ld (catchsp),hl
    pop bc
    pop bc
    ret
hdFoldFailed:
    pop de
    ld (catchsp),de
    ld de,errRange
    or a
    sbc hl,de
    add hl,de
    jp nz,problem
    pop bc
    pop af
    jp tMake
hdConstruct:
    cp '^'
    jp z,hdMakePower
    jp kBuild
#include "hdpow.inc"
; splitSquare is in the full-slot region on normal math banks.
hdSplit:
#include "splitsquare.inc"
#include "kbody.inc"
#include "kdomain.inc"

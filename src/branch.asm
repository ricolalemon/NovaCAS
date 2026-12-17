; Real Lambert W branch selection. A guard remains part of the answer
; whenever a strict comparison to the branch point cannot be certified.
#include "shared.inc"
#define NEW_INTEGRAL 1
.org mathSlot
    jp brMain
    jp tNo
    jp brExtra
#include "recipes.inc"
#include "lambert.inc"
brMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,brClassify
    call protect
    jr nc,brReady
    ld a,5
brReady:
    ld (lwMode),a
    ld hl,brShow
    call protect
    call c,puts
    jp lwResume
brShow:
    ld a,(lwMode)
    cp 3
    jp z,noRoots
    or a
    jr z,brCompose
    cp 4
    jr z,brPoint
    ld a,(lwArg)
    ld b,a
    ld c,0
    ld a,'w'
    call tIntern
    jr brCompose
brPoint:
    ld bc,1
    ld a,'-'
    call tMake
brCompose:
    ld (lwValue),a
    ld a,(lwSelf)
    or a
    ld hl,brLog
    jr nz,brBuild
    ld hl,brSlope
    call pRun
    ld (lwMult),a
    call wEval
    ld a,h
    and $80
    ld (lwPath),a
    jr z,brPositive
    ld hl,brMinusSlope
    call pRun
    ld (lwMult),a
brPositive:
    ld hl,brOffset
    call pRun
    ld (pD),a
    ld hl,brLinear
    ld a,(lwPath)
    or a
    jr z,brBuild
    ld hl,brNegative
brBuild:
    call pRun
    call wFold
    call tOutput
    ld a,(lwMode)
    cp 2
    ld hl,brBoth
    jp z,puts
    cp 5
    ret nz
    ld hl,brGuard
    call puts
    ld a,(lwArg)
    jp tOutput
brExtra:
    cp 'w'
    jp nz,tNo
    ld a,(lwMode)
    cp 5
    ld hl,brGuarded
    jp z,puts
    push bc
    cp 2
    ld hl,brW
    jr nz,brFormat
    ld hl,brWK
brFormat:
    call puts
    pop af
    call tOutput
    jp endBracket
brSlope: .db "EC*~",0
brMinusSlope: .db "0M-~",0
brOffset: .db "DC/~",0
brLinear: .db "OMT*/D-",0
brNegative: .db "0OMT*/-D-",0
brLog: .db "O",5,"D-C/",0
brW: .db "W(",0
brWK: .db "W(K,",0
brGuarded: .db "W(K,Z)",0
brBoth: .db " K=0,-1",0
brGuard: .db " K=0,-1 IF Z>=-1/EXP(1) Z=",0
brClassify:
    ld a,(lwQ)
    or a
    ret z
    call wEval
    ld a,(lwNegative)
    xor h
    ld a,1
    ret p
    ld a,(lwBase)
    or a
    jr nz,brCompare
    ld a,(lwQ)
    call brMinusOne
    jr nz,brCompare
    ld a,(lwS)
    call brMinusOne
    ld a,4
    ret z
; z<0. Compare ln(-z)+1 = 1+ln|Q|+ln|T|+S*T with zero.
; The logarithm bounds round outwards in each occurrence. A strict
; negative upper bound proves two roots; a positive lower proves none.
brLogQ = lcd+338
brT = lcd+340
brError = lcd+342
brPartial = lcd+344
brCompare:
    ld a,(lwQ)
    call wEval
    call absolute
    call lgLog
    ld (brLogQ),hl
    ld hl,2048
    ld a,(lwBase)
    or a
    jr z,brUnit
    call wEval
    call lgLog
brUnit:
    ld (brT),hl
    ld hl,5
    call brBound
    bit 7,h
    ld a,2
    ret nz
    ld hl,-5
    call brBound
    bit 7,h
    ld a,5
    ret nz
    ld a,h
    or l
    ld a,5
    ret z
    ld a,3
    ret
brBound:
    ld (brError),hl
    ld de,(brLogQ)
    call add16
    ld de,2048
    call add16
    ld (brPartial),hl
    ld a,(lwBase)
    or a
    jr z,brST
    ld hl,(brT)
    call absolute
    ld de,(brError)
    call add16
    bit 7,h
    jp nz,tNo
    ld de,2048
    call lgLog
    ld de,(brError)
    call add16
    ld de,(brPartial)
    call add16
    ld (brPartial),hl
brST:
    ld a,(lwS)
    call wEval
    ld b,h
    ld c,l
    push de
    ld hl,0
    ld a,(lwBase)
    or a
    jr z,brUnshifted
    ld hl,(brError)
    bit 7,b
    call nz,negative
brUnshifted:
    ld de,(brT)
    call add16
    pop de
    call lgScale
    ld de,(brError)
    bit 7,d
    ld de,1
    jr z,brRound
    ld de,-1
brRound:
    call add16
    ld de,(brPartial)
    jp add16
brMinusOne:
    call wEval
    add hl,de
    ld a,h
    or l
    ret

#include "logbound.inc"

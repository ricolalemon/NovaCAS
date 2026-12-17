; Six pages on the physical number pad. No calls into the displaced
; editor. Compose in unused LCD memory and commit after the length check.
#include "shared.inc"
#include "panel9.inc"
.org fullSlot
    jp palMain
#include "panel.inc"
#include "paldata.inc"
palMode = base+22
palLen = base+23
palToken = base+24
palSize = base+26
palAt = base+27
palWrap = base+28
palNew = base+29
palRecord = base+30
palMain:
    ld (oldsp),sp
    ld sp,qFence
    ld hl,0
    ld (firsterr),hl
    ld a,(pState)
    cp pInput
    jp nc,palView
    cp $80
    jr nz,palKey
    ld a,(editing)
    or a
    jr z,palOpen
    ld a,(lines)
    or a
    jr z,palOpen
    ld a,pOutput
    jr palTryView
palOpen:
    ld a,$81
    jp palDrawNew
palKey:
    sub $81
    cp palCount
    jp nc,palBack
    ld a,(menuPress)
    cp $27
    jr z,palForward
    cp 3
    jr z,palForward
    cp 1
    jr z,palForward
    cp 4
    jr z,palPrev
    cp 2
    jr z,palPrev
    cp 9
    jr nz,palChoose
    ld a,(length)
    or a
    jp z,palBack
    ld a,pInput
palTryView:
    ld (pState),a
    xor a
    ld (pSelection),a
    ld (pShift),a
    ld (pShift+1),a
    ld (pVert),a
    ld (menuPress),a
palView:
    ld a,nvId1
    ld (nextBank),a
    jp doneEngine
palPrev:
    ld a,(pState)
    dec a
    cp $80
    jp nz,palDrawNew
    ld a,$80+palCount
    jp palDrawNew
palForward:
    ld a,(pState)
    inc a
    cp $81+palCount
    jp c,palDrawNew
    ld a,$81
    jp palDrawNew
palChoose:
    ld hl,palKum
    cp $32
    jr z,palSpecial
    cp $34
    jr nz,palNumbers
    ld hl,palEin
palSpecial:
    ld a,(pState)
    cp $84
    jp nz,palBack
    jr palReadItem
palEin:
    .db 2,4,"EIN(",0,"EIN(X)     EIN(0)=0",0,"EIN(X)",0
palKum:
    .db 2,4,"KUM(",0,"KUM(A:B:Z)    B>0",0,"KUM(2:3:X)",0
palNumbers:
    ld hl,palKeys
    ld bc,9
    cpir
    jp nz,palBack
    ld a,8
    sub c
    add a,a
    add a,100
    push af
    call palAddress
    pop af
    ld c,a
    ld b,0
    add hl,bc
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
palReadItem:
    ld a,(hl)
    ld (palMode),a
    inc hl
    ld a,(hl)
    ld (palLen),a
    inc hl
    ld (palToken),hl
    xor a
    ld (palWrap),a
    ld a,(fresh)
    or a
    jr nz,palReset
    ld a,(palMode)
    cp 3
    jr z,palReset
    ld a,(cursor)
    ld (palAt),a
    ld b,a
    ld a,(length)
    ld (palSize),a
    or a
    jr z,palCapacity
    cp b
    jr nz,palCapacity
    ld a,(palMode)
    or a
    jr z,palCapacity
    ; Wrap only a closed expression. In the middle of a group, or
    ; after an operator, a command is an ordinary inline insertion.
    ld hl,input
    ld c,0
palBalance:
    ld a,(hl)
    inc hl
    cp '('
    jr nz,palCloser
    inc c
palCloser:
    cp ')'
    jr nz,palCountNext
    dec c
    jp m,palCapacity
palCountNext:
    djnz palBalance
    inc c
    dec c
    jr nz,palCapacity
    cp ')'
    jr z,palWrapped
    cp '!'
    jr z,palWrapped
    cp '0'
    jr c,palCapacity
    cp ':'
    jr z,palCapacity
    cp '^'
    jr z,palCapacity
palWrapped:
    ld a,1
    ld (palWrap),a
    xor a
    ld (palAt),a
    jr palCapacity
palReset:
    xor a
    ld (palAt),a
    ld (palSize),a
palCapacity:
    ld a,(palLen)
    ld hl,palSize
    add a,(hl)
    ld hl,palWrap
    add a,(hl)
    cp maxlen+1
    jp nc,palTooLong
    ld (palNew),a
    ld de,lcd
    ld hl,input
    ld a,(palAt)
    call palPartial
    push hl
    ld hl,(palToken)
    ld a,(palLen)
    call palPartial
    inc hl
    ld (palRecord),hl
    pop hl
    ld a,(palAt)
    ld c,a
    ld a,(palSize)
    sub c
    call palPartial
    ld a,(palWrap)
    or a
    jr z,palEndWord
    ld a,(palMode)
    cp 2
    ld a,')'
    jr nz,palSuffix
    ld a,':'
palSuffix:
    ld (de),a
    inc de
palEndWord:
    xor a
    ld (de),a
    ld a,(fresh)
    or a
    jr nz,palCommit
    ld a,(length)
    or a
    jr z,palCommit
    ld a,(palMode)
    or a
    jr z,palCommit
    ld hl,(cursor)
    ld (entryCache),hl
    ld hl,input
    ld de,entryCache+2
    ld bc,70
    ldir
palCommit:
    ld hl,lcd
    ld de,input
    ld a,(palNew)
    ld (length),a
    inc a
    call palPartial
    ld a,(palWrap)
    or a
    ld a,(palNew)
    jr nz,palCursor
    ld a,(palAt)
    ld hl,palLen
    add a,(hl)
palCursor:
    ld (cursor),a
    xor a
    ld (fresh),a
    ld (editing),a
    ld (editCache),a
    ld (firsterr),a
    ld (firsterr+1),a
    ld (lines),a
    ld a,(palAt)
    or a
    jp nz,palBack
    ld (editGuide),a
    ld a,(palMode)
    or a
    jp z,palBack
    ld a,(palLen)
    ld (editGuide),a
    ld hl,(palToken)
    ld de,result+48
    call palPartial
    ld hl,(palRecord)
    ld de,result
    call palCopy
    ld de,result+24
    push hl
    ld hl,palDemo
    ld bc,9
    ldir
    pop hl
    call palCopy
palBack:
    xor a
    ld (menuPage),a
    ld (pState),a
    jp doneEngine
palTooLong:
    ld a,5
    ld (menuPage),a
    jp doneEngine
palCopy:
    ld a,(hl)
    ldi
    or a
    jr nz,palCopy
    ret
palPartial:
    or a
    ret z
    ld c,a
    ld b,0
    ldir
    ret
palAddress:
    ld a,(pState)
    sub $81
    add a,a
    ld hl,palTables
    ld c,a
    ld b,0
    add hl,bc
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
    ret
palDrawNew:
    ld (pState),a
    call panel_fillLCD
    call palAddress
    ld de,lcd+12
    call panel_drawText
    inc hl
    ld de,lcd+132
    call panel_drawText
    inc hl
    ld de,lcd+264
    call panel_drawText
    inc hl
    ld de,lcd+396
    call panel_drawText
    ld hl,lcd+120
    ld b,3
palGroup:
    push bc
    ld b,7
palBlock:
    push hl
    ld de,4
    ld c,3
palKeyInvert:
    ld a,(hl)
    srl a
    xor $f8
    ld (hl),a
    add hl,de
    dec c
    jr nz,palKeyInvert
    pop hl
    ld de,12
    add hl,de
    djnz palBlock
    ld de,48
    add hl,de
    pop bc
    djnz palGroup
    ld a,(pState)
    cp $85
    ld hl,palSymbols
    jr z,palTip
    cp $86
    ld hl,palWith
    jr z,palTip
    cp $83
    ld hl,palFn
    jr z,palTip
    ld a,(fresh)
    or a
    jr nz,palStart
    ld a,(length)
    or a
    ld hl,palAround
    jr nz,palTip
palStart:
    ld hl,palEmpty
palTip:
    ld de,lcd+552
    call panel_drawText
    ld hl,palBottom
    ld de,lcd+696
    call panel_drawText
    ld hl,lcd
    call panel_invertBar
    ld hl,lcd+672
    call panel_invertBar
    jp doneEngine
palKeys: .db $22,$1a,$12,$23,$1b,$13,$24,$1c,$14
palDemo: .db "Y= TRY   "
palEmpty: .db " PICK 1-9   Y= EXAMPLE",0
palAround: .db " WRAP OR INSERT AT CARET",0
palSymbols: .db " TAP A NUMBER TO INSERT",0
palWith: .db " WITH(F:GT(A:0))",0
palFn: .db " DEF(H:X:Y:X*Y)   H(2:3)",0
palBottom: .db " <> PAGE ENTER 2D 0 BACK",0
palEnd:

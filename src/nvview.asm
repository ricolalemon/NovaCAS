; Display-only, proportional vertical layout for 96x64 monochrome LCD.
; Parse source spans into immutable boxes. Measure from the leaves up,
; then paint from the root down. Reading and panning do not change any
; expression, answer, cursor, scroll position, stored function or Ans.
#include "shared.inc"
#include "panel9.inc"
.org fullSlot
    jp vpMain
#include "panel.inc"
vpFont:
#include "mathfont.inc"
    ; <=  >=  <> in the main font.
    .db 8,48,192,48,8,0,248,128,96,24,96,128,0,248
    .db 0,16,248,32,248,64,0

    ; infinity, pi, lower-case d
    .db 0,68,170,146,170,68,0,0,0,248,80,80,80,72,8,8,120,136,136,136,120
    .db 0,0,112,136,248,128,112
    .db 248,128,128,128,128,128,128     ; capital Gamma
vpSource = base+22
vpLen = base+24
vpGroups = base+25
vpCount = base+26
vpDepth = base+27
vpStyle = base+28
vpRoot = base+29
vpX = base+30
vpY = base+32
vpInk = base+33
vpDrawStyle = base+34
vpBegin = base+35
vpEnd = base+36
vpBest = base+37
vpLevel = base+38
vpRank = base+39
vpFound = base+40
vpClose = base+41
vpOpen = base+42
vpMaxPan = base+43
vpShape = base+45
vpTall = base+46
vpFlat = base+47
vpKind = base+48
vpSizeX = base+49
vpUp = base+51
vpDown = base+52
vpL = base+53
vpR = base+61
; Box layout: operator, left, right, style, width(16), ascent, descent.
vpText = 0
vpJoin = 1
vpPar = 2
vpRad = 3
vpAbs = 4
vpInt = 5
vpStack = 6
vpSymbol = 7
vpExponential = 8
vpMain:
    ld (oldsp),sp
    ld sp,qFence
    ld hl,0
    ld (firsterr),hl
    ld a,(menuPress)
    or a
    jr z,vpFirst
    cp 9
    jp z,vpBack
    cp $27
    jp z,vpBack
    cp $37
    jp z,vpBack
    cp 2
    jr z,vpLeft
    cp 3
    jr z,vpRight
    cp 1
    jr z,vpNext
    cp 4
    jr z,vpPrev
    cp $0a
    jr z,vpLower
    cp $0b
    jr z,vpHigher
    jp vpBack
vpNext:
    ld hl,pSelection
    inc (hl)
    jr vpUnpan
vpPrev:
    ld hl,pSelection
    dec (hl)
vpUnpan:
    xor a
    ld (pVert),a
    ld (pShift),a
    ld (pShift+1),a
    jr vpFirst
vpHigher:
    ld a,(pVert)
    sub 12
    jr nc,vpVertSet
    xor a
    jr vpVertSet
vpLower:
    ld a,(pVert)
    add a,12
vpVertSet:
    ld (pVert),a
    jr vpFirst
vpLeft:
    ld hl,(pShift)
    ld de,36
    or a
    sbc hl,de
    jr nc,vpHSet
    ld hl,0
    jr vpHSet
vpRight:
    ld hl,(pShift)
    ld de,36
    add hl,de
vpHSet:
    ld (pShift),hl
vpFirst:
    xor a
    ld (vpFlat),a
    ld a,(pState)
    cp pInput
    jr nz,vpAnswers
    ld hl,input
    ld a,1
    ld (vpGroups),a
    xor a
    ld (pSelection),a
    ld a,(length)
    jp vpSubject
vpAnswers:
    ld a,(menuOrig)
    cp 21
    jp z,vpLong
    ld a,(lines)
    or a
    jp z,vpBack
    cp 26
    jp nc,vpBack
    ; Build a list of logical fields, including long answers which
    ; cross a 24-character line exactly at a result label.
    ld hl,result
    ld de,vpList
    ld b,a
    xor a
    ld c,a
    ld (vpGroups),a
vpAddField:
    ld a,(vpGroups)
    inc a
    ld (vpGroups),a
    ld a,c
    ld (de),a
    inc de
vpNextLine:
    push de
    ld de,24
    add hl,de
    pop de
    inc c
    djnz vpInspect
    ld a,c
    ld (de),a
    jr vpChoose
vpInspect:
    dec hl
    ld a,(hl)
    inc hl
    cp ' '
    jr z,vpAddField
    push hl
    push bc
    ld b,8
vpPrefix:
    ld a,(hl)
    inc hl
    cp '='
    jr z,vpFoundField
    cp ' '
    jr z,vpSep
    cp 'A'
    jr c,vpContinued
    cp 'Z'+1
    jr nc,vpContinued
    djnz vpPrefix
vpContinued:
    pop bc
    pop hl
    jr vpNextLine
vpSep:
    ld a,b
    cp 4
    jr c,vpFoundField
    cp 6
    jr nz,vpContinued
vpFoundField:
    pop bc
    pop hl
    jr vpAddField
vpChoose:
    ld a,(menuPress)
    or a
    jr nz,vpChoiceReady
    ld a,(scroll)
    cp c
    jr c,vpScrollSafe
    xor a
vpScrollSafe:
    ld hl,vpList+1
    ld c,0
vpWhich:
    cp (hl)
    jr c,vpUseChoice
    inc c
    inc hl
    jr vpWhich
vpUseChoice:
    ld a,c
    ld (pSelection),a
vpChoiceReady:
    ld a,(vpGroups)
    ld c,a
    ld a,(pSelection)
    cp c
    jr c,vpSelected
    cp 255
    ld a,0
    jr nz,vpSelected
    ld a,c
    dec a
vpSelected:
    ld (pSelection),a
    ld c,a
    ld b,0
    ld hl,vpList
    add hl,bc
    ld c,(hl)
    inc hl
    ld a,(hl)
    sub c
    cp 11
    jp nc,vpLong
    ld b,a
    ld hl,result
    ld de,24
    ld a,c
    or a
    jr z,vpHere
vpAdvance:
    add hl,de
    dec a
    jr nz,vpAdvance
vpHere:
    push hl
    xor a
vpLength:
    add hl,de
    add a,24
    djnz vpLength
    ld c,a
vpTrim:
    dec hl
    ld a,(hl)
    cp ' '
    jr nz,vpTrimEnd
    dec c
    jr nz,vpTrim
vpTrimEnd:
    ld a,c
    pop hl
vpSubject:
    or a
    jp z,vpBack
    ld (vpSource),hl
    ld (vpLen),a
    ld c,a
    ld b,0
    xor a
    ld (vpCount),a
    ld (vpDepth),a
    ld (vpStyle),a
    call vpParse
    jr vpLayout
vpFallback:
    ; A very dense formula can always be inspected as a single
    ; horizontally scrolling text span. Do not keep a partial tree.
    ld sp,qFence
    ld a,1
    ld (vpFlat),a
    xor a
    ld (vpCount),a
    ld (vpStyle),a
    ld b,a
    ld a,(vpLen)
    ld c,a
    call vpSpan
vpLayout:
    ld (vpRoot),a
    call vpIndex
    ld e,(ix+4)
    ld d,(ix+5)
    ld hl,94
    or a
    sbc hl,de
    jr c,vpWide
    srl h
    rr l
    inc hl
    ld (vpX),hl
    ld hl,0
    ld (vpMaxPan),hl
    ld (pShift),hl
    jr vpHeight
vpWide:
    ex de,hl
    ld hl,0
    or a
    sbc hl,de
    ld (vpMaxPan),hl
    ex de,hl
    ld hl,(pShift)
    or a
    sbc hl,de
    jr nc,vpFarEdge
    add hl,de
    ex de,hl
vpFarEdge:
    ld (pShift),de
    ld hl,1
    or a
    sbc hl,de
    ld (vpX),hl
vpHeight:
    ld a,(ix+6)
    add a,(ix+7)
    ld c,a
    ld a,45
    sub c
    jr c,vpClipY
    srl a
    ld b,a
    xor a
    ld (vpTall),a
    ld a,b
    jr vpCenterY
vpClipY:
    neg
    ld (vpTall),a
    ld b,a
    ld a,(pVert)
    cp b
    jr c,vpClipReady
    ld a,b
vpClipReady:
    ld (pVert),a
    neg
vpCenterY:
    add a,9
    add a,(ix+6)
    ld (vpY),a
    call panel_fillLCD
    ld a,(vpRoot)
    call vpPaint
    ld hl,vpOutTitle
    ld a,(pState)
    cp pInput
    jr nz,vpTop
    ld hl,vpInTitle
vpTop:
    ld a,(vpFlat)
    or a
    jr z,vpWrite
    ld hl,vpRawTitle
vpWrite:
    ld de,lcd+12
    call panel_drawText
    ld hl,vpPair
    ld a,(pSelection)
    inc a
    call vpTwo
    ld (hl),'/'
    inc hl
    ld a,(vpGroups)
    call vpTwo
    ld (hl),0
    ld hl,vpPair
    ld de,lcd+21
    call panel_drawText
    ld hl,vpFooter
    ld a,(vpTall)
    or a
    jr nz,vpVertical
    ld a,(pState)
    cp pInput
    jr nz,vpFooterReady
    ld hl,vpInFoot
    jr vpFooterReady
vpVertical:
    ld hl,vpTallFoot
vpFooterReady:
    ld de,lcd+696
    call panel_drawText
    ld hl,(pShift)
    ld a,h
    or l
    jr z,vpRightMark
    push hl
    ld hl,vpBefore
    ld de,lcd+12
    call panel_drawText
    pop hl
vpRightMark:
    ld de,(vpMaxPan)
    or a
    sbc hl,de
    jr z,vpBars
    ld hl,vpAfter
    ld de,lcd+23
    call panel_drawText
vpBars:
    ld hl,lcd
    call panel_invertBar
    ld hl,lcd+672
    call panel_invertBar
    jp doneEngine
vpTwo:
    ld (hl),'0'-1
vpTens:
    inc (hl)
    sub 10
    jr nc,vpTens
    add a,'0'+10
    inc hl
    ld (hl),a
    inc hl
    ret
vpLong:
    call panel_fillLCD
    ld hl,vpLongText
    ld de,lcd+348
    call panel_drawText
    ld hl,vpFooter
    ld de,lcd+696
    call panel_drawText
    jr vpBars
vpBack:
    xor a
    ld (menuPage),a
    ld (pState),a
    jp doneEngine
vpInTitle: .db "  2D / INPUT",0
vpOutTitle: .db "  2D / RESULT",0
vpRawTitle: .db "  TEXT / SCROLL",0
vpLongText: .db "  LONG FIELD: USE LIST",0
vpFooter: .db " <> PAN  UP/DN  0 BACK",0
vpInFoot: .db " <> PAN   ENTER TO EDIT",0
vpTallFoot: .db " <> PAN    +/- VERTICAL",0
vpBefore: .db "<",0
vpAfter: .db " >",0

#include "viewparse.inc"
#include "viewdraw.inc"
#include "intview.inc"
vpCodeEnd:
vpList = vpCodeEnd
vpPair = vpList+26
vpNodes = vpPair+6
vpNmax = 140
vpFloor = vpNodes+(vpNmax*8)

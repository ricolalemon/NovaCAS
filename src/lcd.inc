; 3x5 pixel alphabet, two characters to a byte, eight body rows and two bars.
; HL = string, DE = top-left byte on a scan line. Stop after 24 glyphs or NUL.
drawText:
    ld b,24
drawNext:
    ld a,(hl)
    or a
    ret z
    inc hl
    push hl
    push de
    push bc
    ; Fetch the five three-bit rows in a single word, MSB first.
    add a,a
    ld l,a
    ld h,0
    ld bc,font-64
    add hl,bc
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    pop bc
    push bc
    ld c,b
    ld b,5
drawGlyph:
    ld a,h
    and $e0
    bit 0,c
    jr z,drawBits
    rrca
    rrca
    rrca
    rrca
drawBits:
    ex de,hl
    or (hl)
    ld (hl),a
    ex de,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld a,12
    add a,e
    ld e,a
    jr nc,drawStride
    inc d
drawStride:
    djnz drawGlyph
drawDone:
    pop bc
    pop de
    pop hl
    bit 0,b
    jr z,drawNoInc
    inc de
drawNoInc:
    djnz drawNext
    ret
fillLCD:
    ld hl,lcd
fillPage:
    xor a
    ld d,h
    ld e,l
    inc de
    ld bc,767
    ld (hl),a
    ldir
    ret
invertBar:
    ld b,96
invLoop:
    ld a,(hl)
    cpl
    ld (hl),a
    inc hl
    djnz invLoop
    ret
; Put a cursor over an arbitrary character. A is 0..69, HL the row start.
cursorAt:
    call cursorCell
    ld b,6
    jr cursorFlip
cursorCell:
    ld de,84
cursorRow:
    cp 24
    jr c,cursorIn
    sub 24
    add hl,de
    jr cursorRow
cursorIn:
    srl a
    ld e,a             ; D is still the high byte of 84, zero
    ld a,$f0
    jr nc,cursorEven
    ld a,$0f
cursorEven:
    add hl,de
    ld c,a
    ld de,12
    ret
cursorFlip:
    ld a,(hl)
    xor c
    ld (hl),a
    add hl,de
    djnz cursorFlip
    ret

; The body has 4 extra-spaced rows when the answer is short. Longer
; answers use 8 compact rows with vertical scrolling.
editCache = base+82
view:
    ; Dropping or changing any character of the command name invalidates
    ; the hint. Ordinary edits and cursor moves never load another bank.
    ld a,(editGuide)
    or a
    jr z,viewCache
    cp 255
    jr z,checkTask
    ld b,a
    ld hl,input
    ld de,result+48
guideCheck:
    ld a,(de)
    cp (hl)
    jr nz,guideDrop
    inc de
    inc hl
    djnz guideCheck
    jr viewCache
checkTask:
    ld a,(length)
    or a
    jr nz,viewCache
guideDrop:
    xor a
    ld (editGuide),a
    ld (editCache),a
viewCache:
    ; Preserve the static title, help and footer during ordinary edits.
    ld a,(editCache)
    or a
    jr z,fullView
    xor a
    ld (editCache),a
    ld hl,(firsterr)
    ld a,h
    or l
    ld hl,editing
    or (hl)
    dec hl              ; fresh
    or (hl)
    jr nz,fullView
    ld hl,lcd+132
    ld de,lcd+133
    ld bc,239
    ld (hl),a
    ldir
    call editRows
    ld a,1
    ld (editCache),a
    jp present
fullView:
    call fillLCD
    ld a,(editing)
    or a
    jp z,viewEdit
    ; Result captions are a single independently checked page. Offsets
    ; are link-time constants. An absent file leaves MODE available.
    ld a,9
    call pageAddress
    jr nc,captionReady
    ld hl,0
captionReady:
    push hl
    pop ix
    ld a,(editing)
    dec a
    jr nz,notScan
    ld a,(special)
    or a
    ld hl,titleResult
    jr z,resultTop
    cp 113
    ld hl,titlePoint
    jr z,resultTop
    ld hl,titleTree
    jr resultTop
notScan:
    cp 3
    jr nz,notSeries
    ld hl,titleSeries
    ld a,(special)
    cp 52
    jr nz,resultTop
    ld hl,titleSides
    jr resultTop
notSeries:
    dec a
    ld hl,titleDetails
    jr nz,resultTop
    ld hl,titleProbe
resultTop:
    call caption
    call drawTitle
    ld a,(lines)
    cp 5
    ld b,4
    ld de,lcd+156
    ld hl,144
    jr c,resultCount
    ld b,8
    ld de,lcd+108
    ld hl,72
resultCount:
    ld (screenptr),hl
    ld hl,result
    ld a,(scroll)
    or a
    jr z,resultRows
    push de
    ld de,24
    push af
    ld a,(special)
    cp 21
    jr nz,normalStep
    ld e,12
normalStep:
    pop af
skipRow:
    add hl,de
    dec a
    jr nz,skipRow
    pop de
resultRows:
    push bc
    push de
    call drawAnswer
    pop de
    pop bc
    push hl
    ld hl,(screenptr)
    add hl,de
    ex de,hl
    pop hl
    djnz resultRows
    ld hl,barResults
    ld a,(special)
    or a
    jr z,barSelect
    cp 8
    jr z,showK
    cp 4
showK:
    ld hl,barTrig
    jr z,barSelect
    jr c,barSelect
    ld hl,barExtra
barSelect:
    ld a,(editing)
    cp 4
    ld de,barSeries
    jr nz,ordinaryBar
    ld a,(special)
    cp 52
    jr nz,seriesBar
    ld de,barSides
seriesBar:
    ex de,hl
    jr barNormal
ordinaryBar:
    cp 1
    jr nz,otherOutput
    ld a,(special)
    cp 113
    jr nz,barNormal
    ld hl,barPoint
    jr barNormal
otherOutput:
    cp 3
    jr z,barGoBack
    cp 2
    jr nz,barNormal
barGoBack:
    ld a,(special)
    cp 61
    ld hl,barPages
    jr z,barNormal
    ld hl,barProbe
barNormal:
    ld a,(lines)
    cp 9
    jr c,resultBar
    call scrollRange
    ld a,(editing)
    dec a
    ld hl,barOtherScroll
    jr nz,resultBar
    ld hl,barScroll
resultBar:
    call caption
    jp viewEnd
; The last eight cells show e.g. 08-15/25. The scratch area was
; already released after the expression or long number was rendered.
scrollRange:
    ld hl,base+25
    ld a,(scroll)
    inc a
    call rowPair
    ld (hl),'-'
    inc hl
    ld a,(scroll)
    add a,8
    call rowPair
    ld (hl),'/'
    inc hl
    ld a,(lines)
    call rowPair
    ld (hl),0
    ld hl,base+25
    ld de,lcd+704
    jp drawText
rowPair:
    ld (hl),'0'-1
rowTens:
    inc (hl)
    sub 10
    jr nc,rowTens
    add a,'0'+10
    inc hl
    ld (hl),a
    inc hl
    ret
caption:
    push ix
    pop bc
    ld a,b
    or a
    jr z,captionMissing
    add hl,bc
    ret
captionMissing:
    ld hl,msgModule
    ret
#include "captions.inc"
viewEdit:
    ld hl,titleEdit
    call drawTitle
    call editRows
    ld hl,(firsterr)
    ld a,h
    or l
    jr nz,viewMessage
    ld hl,keyHelp
    ld a,(entryCache+1)
    or a
    jr z,viewStandard
    ld hl,lastHelp
viewStandard:
    ld a,(fresh)
    or a
    jr nz,viewFresh
    inc a
    ld (editCache),a
    ld a,(editGuide)
    or a
    jr z,viewMessage
    ld hl,result
    ld de,lcd+432
    call drawText
    ld hl,result+24
    jr viewSecond
viewFresh:
    ld hl,demoHelp
viewMessage:
    ld de,lcd+432
    call drawText
    ld hl,editHelp
viewSecond:
    ld de,lcd+540
    call drawText
    ld hl,barEdit
    ld a,(editGuide)
    cp 255
    jr nz,viewEnd
    ld hl,barTask
viewEnd:
    ld de,lcd+696
    call drawText
    ld hl,lcd
    call invertBar
    ld hl,lcd+672
    call invertBar
present:
    rst $28
    .dw $486A           ; _GrBufCpy
    ret
editRows:
    ld hl,input
    ld de,lcd+132
    call drawText
    ld de,lcd+216
    call drawText
    ld de,lcd+300
    call drawText
    ld a,(cursor)
    ld hl,lcd+132
    call cursorAt
    ; Underline the opening delimiter of the current group. Just
    ; after a closing parenthesis mark both ends instead. Ignore all
    ; unrelated complete groups when moving left across a long input.
    ld a,(cursor)
    or a
    ret z
    ld b,0
    ld c,a
    ld hl,input
    add hl,bc
    dec hl
    ld b,c
    ld c,1
    ld a,(hl)
    cp ')'
    jr nz,matchBack
    dec c
matchBack:
    ld a,(hl)
    dec hl
    cp ')'
    jr nz,matchOpen
    inc c
    jr matchMore
matchOpen:
    cp '('
    jr nz,matchMore
    dec c
    jr z,matchHere
matchMore:
    djnz matchBack
    ret
matchHere:
    ld a,b
    dec a
    call markCell
    ld a,(cursor)
    dec a
    ld c,a
    ld b,0
    ld hl,input
    add hl,bc
    ld a,(hl)
    cp ')'
    ret nz
    ld a,c
markCell:
    ld hl,lcd+192
    call cursorCell
    ld a,c
    and $ee
    or (hl)
    ld (hl),a
    ret
drawTitle:
    push hl
    ld hl,titlePrefix
    ld de,lcd+12
    call drawText
    pop hl
    ld de,lcd+17
    jp drawText
titlePrefix: .db " @ NOVA 9 ",0
titleEdit:   .db " APPS CAS",0
demoHelp:    .db "2ND 0 MENU Y= DEMO",0
keyHelp:     .db "2ND 0 MENU <> MOVE",0
editHelp:    .db "DEL BACK  ZOOM HELP",0
barEdit:     .db " ENTER SCAN    MODE EXIT",0
#include "font.inc"

helpOpen = base+81
helpScreen:
    ld a,1
showPage:
    ld (helpOpen),a
    ld hl,editCache
    ld (hl),0
    call pageAddress
    jp c,demoMissing
    inc hl
pageTitle:
    push hl
    call fillLCD
    pop hl
    ld de,lcd+12
    call drawText
    ld de,lcd+108
    ld b,8
helpNext:
    inc hl
    push bc
    push de
    call drawText
    pop de
    pop bc
    push hl
    ld hl,72
    add hl,de
    ex de,hl
    pop hl
    djnz helpNext
    inc hl
    ld a,(helpOpen)
    dec a
    jr nz,showPower
    ld a,(savedApd)
    or a
    jr z,showPower
    ld de,24
    add hl,de
showPower:
    call viewEnd
    jp beforeWait

; Expand a single packed line on demand. Never disturb the input,
; screen state, or the following packed rows while scrolling.
drawAnswer:
    ld a,(special)
    cp 21
    jp nz,drawText
    ld a,(hl)
    cp $ff
    jr z,wideFoot
    push de
    ld de,base+25
    ld b,12
wideRow:
    ld a,(hl)
    rrca
    rrca
    rrca
    rrca
    call wideChar
    ld a,(hl)
    call wideChar
    inc hl
    djnz wideRow
    pop de
    push hl
    ld hl,base+25
    call drawText
    pop hl
    ret
wideChar:
    push hl
    and 15
    ld c,a
    ld hl,wideChars
    ld a,l
    add a,c
    ld l,a
    jr nc,wideRead
    inc h
wideRead:
    ld a,(hl)
    ld (de),a
    inc de
    pop hl
    ret
wideFoot:
    ld hl,wideLast
    jp drawText
wideChars: .db "0123456789 Y=-/ "
wideLast: .db "X=NONE D=0 I=Y*X+C",0

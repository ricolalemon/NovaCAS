; Dynamic Ans picker. Resolve field labels again on every selection.
; Addresses in the nine display slots are never reused across a keypress.
#include "shared.inc"
.org mathSlot
    jp mnMain
#include "panel.inc"
mnText = lcd+310
mnSize = base+67
mnRows = base+68
mnRow = base+69
mnPreview = base+25    ; 24 cells
mnSlots = base+49      ; up to nine pointers
mnOffset = base+76     ; first basis index minus one
mnMoreGB = base+77
mnDrawn = base+78
mnSlot = base+79
mnStride = base+80
mnMain:
    ld (oldsp),sp
    ld sp,stacktop
    xor a
    ld (firsterr),a
    ld (firsterr+1),a
    ld a,(menuPage)
    cp 2
    jp nz,mnError
    ld a,(menuPress)
    cp $29
    jr nz,mnArrow
    xor a
    ld (mnOffset),a
    jr mnRebuild
mnArrow:
    cp 5
    jr nc,mnRebuild
    ld a,(menuOrig)
    cp 104
    jr nz,mnRebuild
    ld a,(result)
    cp 'G'
    jr nz,mnRebuild
    ld a,(menuPress)
    and 1
    ld a,(mnOffset)
    jr nz,mnForward
    sub 8
    jr c,mnRebuild
    jr mnTurn
mnForward:
    add a,8
    cp 24
    jr nc,mnRebuild
mnTurn:
    ld (mnOffset),a
mnRebuild:
    xor a
    ld (mnMoreGB),a
    ld (mnSize),a
    ld hl,mnSlots
    ld de,mnSlots+1
    ld (hl),a
    ld bc,17
    ldir
    ld a,(editing)
    or a
    jp z,mnPick
    ld a,(menuOrig)
    cp 21
    jp z,mnPick
    ; Definite integrals with a local Z, a complex projection or
    ; convergence branches must stay together. Read the rendered
    ; lines, which survive display changes and menu reloads.
    cp 115
    jr nz,mnNotVM
    ld hl,(result)
    ld de,$4e49                ; IN
    or a
    sbc hl,de
    jr nz,mnScanRows
    ld a,(lines)
    or a
    jp z,mnPick
    ld b,a
    ld hl,result
mnIntRow:
    ld a,(hl)
    cp 'Z'                     ; Z=...
    jp z,mnPick
    cp 'I'
    jr nz,mnIntChars
    inc hl
    ld a,(hl)
    dec hl
    cp 'F'                     ; IF ...
    jp z,mnPick
mnIntChars:
    ld c,24
mnIntChar:
    ld a,(hl)
    cp 'D'                     ; DIVERGES in a result or on its own row
    jr nz,mnIntUnit
    inc hl
    ld a,(hl)
    dec hl
    cp 'I'
    jp z,mnPick
mnIntUnit:
    cp '&'                     ; imaginary unit
    jp z,mnPick
    inc hl
    dec c
    jr nz,mnIntChar
    djnz mnIntRow
    jr mnScanRows
mnNotVM:
    ; A finite series uses local names, not standalone expressions.
    cp 113
    jp z,mnPick
    cp 108
    jr nz,mnScanRows
    ld hl,(result+2)
    ld de,$4552       ; RE(
    or a
    sbc hl,de
    jp z,mnPick
mnScanRows:
    ld a,(lines)
    or a
    jp z,mnPick
    cp 26
    jp nc,mnError
    ld (mnRows),a
    ld de,result
mnList:
    ld (mnRow),de
    call mnFindTag
    or a
    jr z,mnContinue
    call mnSlotAt
    ld a,(hl)
    inc hl
    or (hl)
    jr z,mnFree
    ; Distinct guarded answers occupy individual digit slots. Retain
    ; the familiar 3,6,9 for the first three antiderivatives.
    ld a,(menuOrig)
    cp 115
    jr nz,mnContinue
    ld de,(mnRow)
    ld a,(de)
    cp 'I'
    ld bc,mnIntegralChoices
    jr z,mnVacancy
    ; A stand-alone set of roots starts with a variable and '='.
    ; Do not displace the derivative and integral on a SCAN card.
    ld hl,result
    cp (hl)
    jr nz,mnContinue
    inc hl
    ld a,(hl)
    cp '='
    jr nz,mnContinue
    ld bc,mnRootChoices
mnVacancy:
    ld a,(bc)
    inc bc
    or a
    jr z,mnContinue
    call mnSlotAt
    inc hl
    ld a,(hl)
    or a
    jr nz,mnVacancy
mnFree:
    ld de,(mnRow)
    ld (hl),d
    dec hl
    ld (hl),e
    ld hl,mnSize
    inc (hl)
mnContinue:
    call mnAdvanceRow
    jr nz,mnList
    ; A request beyond the last basis page clamps to the last page.
    ld a,(mnOffset)
    or a
    jp z,mnPick
    ld hl,(mnSlots)
    ld a,h
    or l
    jr nz,mnPick
    ld a,(mnOffset)
    sub 8
    ld (mnOffset),a
    jp mnRebuild
mnPick:
    ld a,(menuPress)
    cp $29
    jp z,mnDisplay
    cp 5
    jp c,mnDisplay
    ld hl,mnKeys
    ld bc,9
    cpir
    jr nz,mnBack
    ld a,9
    sub c
    call mnSlotAt
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld a,d
    or a
    jp z,mnError
    ld (mnRow),de
    ld hl,result
    ld bc,24
    ld a,(lines)
mnCountRows:
    or a
    sbc hl,de
    jr z,mnLocated
    add hl,de
    add hl,bc
    dec a
    jr nz,mnCountRows
    jp mnError
mnLocated:
    ld (mnRows),a
    ld b,9
mnSkipLabel:
    ld a,(de)
    inc de
    cp '='
    jp z,mnFound
    djnz mnSkipLabel
    jp mnError
mnKeys: .db $22,$1a,$12,$23,$1b,$13,$24,$1c,$14
mnBack:
    xor a
    ld (menuPage),a
    jp doneEngine
mnSlotAt:
    add a,a
    ld e,a
    ld d,0
    ld hl,mnSlots-2
    add hl,de
    ret

; Curated tags keep familiar keys stable. The parser independently
; rejects multiple roots, unsupported labels, conditions and ellipses.
mnFindTag:
    ld a,(menuOrig)
    cp 104
    jr nz,mnFields
    ld a,(de)
    cp 'G'
    jr nz,mnFields
    inc de
    ld a,(de)
    sub '0'
    cp 10
    jr nc,mnNoTag
    ld b,a
    inc de
    ld a,(de)
    cp '='
    jr z,mnGB
    sub '0'
    cp 10
    jr nc,mnNoTag
    ld c,a
    ld a,b
    add a,a
    add a,a
    add a,b
    add a,a
    add a,c
    ld b,a
    inc de
    ld a,(de)
    cp '='
    jr nz,mnNoTag
mnGB:
    ld a,(mnOffset)
    ld c,a
    ld a,b
    sub c
    ret z
    jr c,mnNoTag
    cp 9
    ret c
    ld (mnMoreGB),a
mnNoTag:
    xor a
    ret
mnFields:
    ld a,(menuOrig)
    cp 108
    jr z,mnODE
    cp 16
    jr nz,mnAllTags
mnODE:
    ; P and H have a direct mathematical meaning for a linear ODE.
    ; The line Y=H+P by itself is not valid syntax for a fresh input.
    ld a,(de)
    ld b,1
    cp 'P'
    jr z,mnPart
    ld b,7
    cp 'A'
    jr z,mnPart
    inc b
    cp 'B'
    jr z,mnPart
    cp 'H'
    jr nz,mnAllTags
    inc de
    ld a,(de)
    cp '='
    jr nz,mnNoTag
    inc de
    push de
    ld b,22
mnCheckConst:
    ld a,(de)
    inc de
    cp 'A'
    jr z,mnHasConst
    cp 'B'
    jr z,mnHasConst
    cp 'C'
    jr nz,mnNextConst
    ld a,(de)
    cp '1'
    jr z,mnHasConst
    cp '2'
    jr z,mnHasConst
mnNextConst:
    djnz mnCheckConst
    pop de
    ld a,2
    jp mnEligible
mnHasConst:
    pop de
    xor a
    ret
mnPart:
    inc de
    ld a,(de)
    cp '='
    jr nz,mnNoTag
    inc de
    ld a,b
    jp mnEligible
mnAllTags:
    ld hl,mnTags
    ld a,(menuOrig)
    cp 115
    jr nz,mnTry
    ; Only fields written by the symbolic pretty-printer.
    ld hl,mnCasTags
mnTry:
    ld a,(hl)
    inc hl
    or a
    ret z
    ld b,a
    ld de,(mnRow)
mnMatch:
    ld a,(hl)
    or a
    ld a,b
    jp z,mnEligible
    ld a,(de)
    inc de
    cp (hl)
    inc hl
    jr z,mnMatch
mnSkip:
    ld a,(hl)
    inc hl
    or a
    jr nz,mnSkip
    jr mnTry
; Filter obvious nonexpressions and ambiguous strings before displaying
; a shortcut. Full syntax validation still runs on the complete field.
mnEligible:
    push af
    ld hl,(mnRow)
    ld bc,24
    add hl,bc
    or a
    sbc hl,de
    ld b,l
    ld a,(menuOrig)
    cp 115
    jr nz,mnLegacyTag
    ld a,(de)
    inc de
    ld l,a
    ld a,(de)
    dec de
    cp 'L'
    jr nz,mnNotAll
    ld a,l
    cp 'A'                     ; ALL IN DOMAIN
    jr z,mnRejectField
mnNotAll:
    ld a,(de)
    cp 'U'
    jr nz,mnNotUnsolved
    inc de
    ld a,(de)
    dec de
    cp 'N'                     ; UNSOLVED
    jr z,mnRejectField
mnNotUnsolved:
    ld a,(de)
    cp 'N'
    jr nz,mnEligibleLoop
    inc de
    ld a,(de)
    dec de
    cp 'O'                     ; NONE IN REALS
    jr z,mnRejectField
    jr mnEligibleLoop
mnLegacyTag:
    ld a,(de)
    cp 'N'                     ; NONE
    jr z,mnRejectField
    cp 'G'                     ; local function G is defined on following rows
    jr z,mnRejectField
mnEligibleLoop:
    ld a,(de)
    inc de
    cp 'K'
    jr z,mnRejectField
    cp $27
    jr z,mnRejectField
    cp '#'
    jr z,mnRejectField
    cp '$'
    jr z,mnRejectField
    cp '?'
    jr z,mnRejectField
    cp ','
    jr z,mnRejectField
    cp '='
    jr z,mnRejectField
    cp '!'
    jr z,mnRejectField
    cp ':'
    jr z,mnRejectField
    cp '['
    jr z,mnRejectField
    cp ']'
    jr z,mnRejectField
    cp '%'
    jr nz,mnEligibleNext
    ld a,(menuOrig)
    cp 69
    jr nz,mnRejectField
mnEligibleNext:
    djnz mnEligibleLoop
    pop af
    ret
mnRejectField:
    pop af
    xor a
    ret
mnCasTags:
    .db 1,"Y=",0,2,"D=",0,3,"I=",0,4,"X=",0
    .db 5,"F=",0,6,"INT=",0,7,"DX=",0,8,"DY=",0,9,"DA=",0
    .db 1,"P=",0,1,"LIM=",0,6,"DET=",0,2,"DY/DX=",0
    .db 4,"A=",0,4,"B=",0,4,"T=",0,4,"Z=",0,4,"U=",0,4,"N=",0,0
mnTags:
    .db 1,"Y=",0, 2,"D=",0, 3,"I=",0, 4,"X=",0
    .db 5,"F=",0, 6,"INT=",0, 7,"DX=",0, 8,"DY=",0, 9,"T=",0
    .db 4,"ROOT=",0, 9,"DA=",0, 2,"DY/DX=",0
    .db 1,"Q=",0, 2,"R=",0, 5,"BY=",0
    .db 7,"A=",0, 6,"DET=",0, 2,"TR=",0
    .db 1,"DXX=",0, 2,"DXY=",0, 3,"DXA=",0
    .db 4,"DYY=",0, 5,"DYA=",0, 6,"DAA=",0
    .db 1,"IX=",0, 2,"IY=",0, 3,"IA=",0
    .db 2,"D2=",0, 1,"Y(0)=",0
    .db 4,"AT=",0, 1,"LIM=",0, 7,"LEFT=",0, 8,"RIGHT=",0
    .db 0

; Switch back to the OS stack before drawing into the framebuffer.
mnDisplay:
    ld sp,(oldsp)
    call panel_fillLCD
    ld hl,mnTitle
    ld de,lcd+12
    call panel_drawText
    xor a
    ld (mnDrawn),a
    ld a,(mnSize)
    cp 5
    ld hl,lcd+108
    ld a,72
    jr nc,mnLayout
    ld hl,lcd+156
    ld a,144
mnLayout:
    ld (mnStride),a
    ld (mnRow),hl
    ld a,1
mnPreviewNext:
    ld (mnSlot),a
    call mnSlotAt
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld a,d
    or a
    jr z,mnPreviewSkip
    ld a,(mnSlot)
    add a,'0'
    ld (mnPreview),a
    ld a,' '
    ld (mnPreview+1),a
    ex de,hl
    ld de,mnPreview+2
    ld bc,21
    ldir
    ld a,' '
    ld b,3
mnClip:
    cp (hl)
    jr nz,mnLong
    inc hl
    djnz mnClip
    xor a
    jr mnMarkEnd
mnLong:
    ld a,'>'
mnMarkEnd:
    ld (mnPreview+23),a
    ld hl,mnPreview
    ld de,(mnRow)
    call panel_drawText
    ld hl,(mnRow)
    ld a,(mnStride)
    ld e,a
    ld d,0
    add hl,de
    ld (mnRow),hl
    ld hl,mnDrawn
    inc (hl)
    ld a,(hl)
    cp 8
    jr z,mnBottom
mnPreviewSkip:
    ld a,(mnSlot)
    inc a
    cp 10
    jr c,mnPreviewNext
mnBottom:
    ld a,(mnDrawn)
    or a
    jr nz,mnMorePages
    ld hl,mnNoResults
    ld de,lcd+300
    call panel_drawText
    ld hl,mnCancel
    jr mnDrawFoot
mnMorePages:
    ld a,(menuOrig)
    cp 115
    ld hl,mnCasFoot
    jr z,mnDrawFoot
    ld a,(mnOffset)
    ld hl,mnMoreGB
    or (hl)
    ld hl,mnPaging
    jr nz,mnDrawFoot
    ld hl,(mnSlots+4)
    ld a,h
    or a
    jr z,mnPlainFoot
    ld a,(hl)
    cp 'I'
    ld hl,mnIntegral
    jr z,mnDrawFoot
mnPlainFoot:
    ld hl,mnFooter
mnDrawFoot:
    ld de,lcd+696
    call panel_drawText
    ld hl,lcd
    call panel_invertBar
    ld hl,lcd+672
    jp panel_invertBar
mnTitle: .db " @ COPY ONE     MAX 69",0
mnNoResults: .db "  NO FORMULA TO COPY",0
mnFooter: .db " DIGIT COPY    0 BACK",0
mnCasFoot: .db " COPY WITHOUT IF OR +C",0
mnIntegral: .db " DIGIT  NO +C   0 BACK",0
mnPaging: .db " <> PAGE  DIGIT  0 BACK",0
mnCancel: .db " ENTER OR 0 BACK",0
mnIntegralChoices: .db 6,9,2,5,0
mnRootChoices: .db 5,6,7,8,9,1,2,3,0

mnFound:
    ld hl,(mnRow)
    ld bc,24
    add hl,bc
    ld (mnRow),hl
    or a
    sbc hl,de
    ld b,l
    ld hl,mnText
    ld c,0
mnCopy:
    ld a,(de)
    cp '&'
    jr nz,mnPlain
    ld a,'I'
mnPlain:
    cp '%'
    jr nz,mnScientific
    ld a,(menuOrig)
    cp 69
    jr z,mnSpace
    ld a,'%'
mnScientific:
    cp 'E'
    jr nz,mnLiteral
    ld a,(menuOrig)
    cp 69
    ld a,'E'
    jr nz,mnLiteral
    ld a,c
    cp maxlen-2
    jp nc,mnError
    ld (hl),'*'
    inc hl
    ld (hl),'1'
    inc hl
    ld (hl),'0'
    inc hl
    inc c
    inc c
    inc c
    ld a,'^'
mnLiteral:
    cp ' '
    jr nz,mnChar
    ld a,(menuOrig)
    cp 115
    jp z,mnEnd
    jr mnSpace
mnChar:
    inc c
    ld (hl),a
    inc hl
    ld a,c
    cp maxlen+3
    jp nc,mnError
mnSpace:
    inc de
    djnz mnCopy
    ld a,(mnRows)
    dec a
    ld (mnRows),a
    jp z,mnEnd
    push hl
    push de
    ld a,(menuOrig)
    cp 115
    jr nz,mnCheckLabel
    ld hl,mnAnnotations
mnNextNote:
    ld a,(hl)
    or a
    jr z,mnCheckLabel
    push de
mnNoteTag:
    ld a,(hl)
    or a
    jr z,mnNewNote
    ld a,(de)
    inc de
    cp (hl)
    inc hl
    jr z,mnNoteTag
mnSkipNote:
    ld a,(hl)
    inc hl
    or a
    jr nz,mnSkipNote
    pop de
    jr mnNextNote
mnNewNote:
    pop de
    jr mnNew
mnCheckLabel:
    ld b,9
mnLabel:
    ld a,(de)
    cp '='
    jr z,mnNew
    cp '/'
    jr c,mnPunc
    cp '9'+1
    jr c,mnLabelNext
    cp 'A'
    jr c,mnMore
    cp 'Z'+1
    jr nc,mnMore
    jr mnLabelNext
mnPunc:
    cp ','
    jr z,mnLabelNext
    cp '('
    jr z,mnLabelNext
    cp ')'
    jr nz,mnMore
mnLabelNext:
    inc de
    djnz mnLabel
mnMore:
    pop de
    pop hl
    ld b,24
    jp mnCopy
mnNew:
    pop de
    pop hl
mnEnd:
    ld a,c
    or a
    jr z,mnError
    dec hl
    ld a,(hl)
    cp 'C'
    jr nz,mnDone
    ld a,c
    cp 1
    jr nz,mnStrip
    ld (hl),'0'
    jr mnDone
mnStrip:
    dec hl
    ld a,(hl)
    cp '+'
    jr nz,mnError
    dec c
    dec c
    dec hl
mnDone:
    inc hl
    ld (hl),0
    ld a,c
    or a
    jr z,mnError
    cp maxlen+1
    jr nc,mnError
    ld (mnSize),a
    ld a,(menuOrig)
    cp 115
    jr nz,mnSend
    ; Reject formal derivative marks, multiple roots, the integer K
    ; and non-expression text, including on continuation rows.
    ld hl,mnText
    ld b,c
    ld c,0
mnInspect:
    ld a,(hl)
    inc hl
    cp 'K'
    jr z,mnError
    cp 'A'
    jr nc,mnContinueCheck
    cp '('
    jr c,mnError
    jr nz,mnNonOpening
    inc c
    jr mnContinueCheck
mnNonOpening:
    cp ')'
    jr nz,mnPunctuation
    dec c
    bit 7,c
    jr nz,mnError
    jr mnContinueCheck
mnPunctuation:
    cp ','
    jr z,mnError
    cp ':'
    jr nc,mnError
mnContinueCheck:
    djnz mnInspect
    ld a,c
    or a
    jr nz,mnError
mnSend:
    ld a,43
    ld (nextBank),a
    jp doneEngine
mnAdvanceRow:
    ld hl,(mnRow)
    ld de,24
    add hl,de
    ex de,hl
    ld hl,mnRows
    dec (hl)
    ret
mnError:
    ld a,5
    ld (menuPage),a
    jp doneEngine

mnAnnotations: .db "K ",0,"IF ",0,"WHERE ",0,"THROUGH ",0,"INTEGER ",0,0

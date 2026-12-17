; DIFF(F[:n[:point]]) or DIFF(F:var[:order]) or up to 3 variables.
; TAY(F:n[:center]), SUB(F:[var:]value). No string substitution.
hdParse:
    ld a,(opCount)
    ld b,a
    xor a
    ld (hdMixed),a
    ld (hdMode),a
    ld (kAt),a
    ld (hdIndex),a
    inc a
    ld (hdOrder),a
    ld a,'X'
    ld (hdVars),a
    ld a,4
    ld (hdTarget),a
    ld a,(opID)
    cp hdSubID
    jr z,hdParseSub
    cp hdTayID
    jr z,hdParseTay
    dec b
    jr z,hdParseDone
    ld a,(opL)
    call hdLetter
    jp z,hdParsePartial
    ld a,(opL)
    call hdReadOrder
    ld a,(opCount)
    cp 2
    jr z,hdParseDone
    cp 3
    jp nz,syntaxError
    ld a,1
    ld (hdMode),a
    ld a,(opH)
    ld (kAt),a
    jr hdParseDone
hdParseSub:
    ld a,3
    ld (hdMode),a
    ld a,b
    cp 2
    ld a,(opL)
    jr z,hdParsePoint
    dec b
    dec b
    dec b
    jp nz,syntaxError
    ld (hdTarget),a
    call hdLetter
    jp nz,syntaxError
    ld a,(opH)
hdParsePoint:
    ld (kAt),a
    jr hdParseDone
hdParseTay:
    ld a,b
    sub 2
    cp 2
    jp nc,syntaxError
    or a
    jr z,hdTayOrder
    ld a,(opH)
    ld (kAt),a
    call hdNoX
hdTayOrder:
    ld a,(opL)
    call hdReadOrder
    cp hdMax+1
    jp nc,syntaxError
    ld a,2
    ld (hdMode),a
hdParseDone:
    ; Complex projections require a separate branch convention.
    ld a,(tCount)
hdRealCheck:
    dec a
    cp 5
    jr c,hdRealDone
    push af
    call tGet
    cp 'i'
    jp z,syntaxError
    cp $88
    jp nc,syntaxError
    cp $81                    ; ABS or SIGN at a point needs both branches
    jr z,hdPointCheck
    cp 'u'
    jr nz,hdContinue
hdPointCheck:
    ld a,(hdMode)
    cp 2
    jr nc,hdContinue
    pop af
    ld a,115
    ret
hdContinue:
    pop af
    jr hdRealCheck
hdRealDone:
    ld a,(hdMode)
    dec a
    cp 2
    jr nc,hdByDAG
    ld a,(hdOrder)
    or a
    jr z,hdByDAG
    cp hdMax+1
    jr nc,hdByDAG
    ld a,hdJetBank
    ret
hdByDAG:
    ld a,hdCalcBank
    ret
hdParsePartial:
    ld (hdVars),a
    ld a,(opCount)
    cp 2
    jr z,hdParseDone
    ld a,(opH)
    call hdLetter
    jr z,hdParseTwo
    ld a,(opCount)
    cp 3
    jp nz,syntaxError
    ld a,(opH)
    call hdReadOrder
    jr hdParseDone
hdParseTwo:
    ld (hdVars+1),a
    ld a,(opCount)
    dec a
    ld (hdMixed),a
    ld (hdOrder),a
    cp 2
    jr z,hdParseDone
    ld a,(opD)
    call hdLetter
    jp nz,syntaxError
    ld (hdVars+2),a
    jp hdParseDone
hdReadOrder:
    call wEval
    jp c,syntaxError
    dec de
    ld a,d
    or e
    or h
    jp nz,syntaxError
    ld a,l
    ld (hdOrder),a
    ret
hdLetter:
    call tGet
    cp 'X'
    ret z
    cp 'Y'
    ret z
    cp 'A'
    ret
hdNoX:
    call tSafe
    call tGet
    ret z
    cp 'X'
    jp z,syntaxError
    push bc
    ld a,b
    call hdNoX
    pop bc
    ld a,c
    jr hdNoX

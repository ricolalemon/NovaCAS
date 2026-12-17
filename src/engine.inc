; On entry the LCD bytes can be reused. A private stack makes recursive
; parsing independent of the calculator's small OS stack. No calls to
; TI-OS inside the engine. Each card gets an independent error boundary.
analyze:
    ld a,(length)
    or a
    jr z,ordinaryScan
    ld c,a
    ld b,0
    ld hl,input
    ld a,':'
    cpir
    jr nz,ordinaryScan
    ld (oldsp),sp
    ld a,(input)
    cp ':'
    ld a,15
    jr nz,extraScan
    inc a
extraScan:
    ld (special),a
    jp runMath
ordinaryScan:
    ld de,afterAnalyze
beginEngine:
    ld (oldsp),sp
    ld sp,stacktop
    push de
    call clearRows
    ld hl,0
    ld (attempt),hl
    ld (firsterr),hl
    ld hl,parse
    jp protect
afterAnalyze:
    jr c,tFallback
    ld a,(special)
    or a
    jp nz,runMath
    ld ix,poly
    call degree
    cp 3
    jr nz,otherDegree
    ld a,20
    ld (special),a
    jp runMath
otherDegree:
    ld a,12
    call checkQuartic
polynomialCards:
    ld hl,polySet
showCards:
    ld de,tags
eachCard:
    ld a,(de)
    or a
    jr z,doneEngine
    inc de
    push de
    call tag
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    push hl
    ex de,hl
    call card
    pop hl
    pop de
    jr eachCard
tags: .db "YXDI",0
polySet: .dw original,roots,derivative,integral
tFallback:
    ld de,errDiv
    or a
    sbc hl,de
    add hl,de
    jr z,parseError
    ld de,errDepth
    or a
    sbc hl,de
    add hl,de
    jr z,parseError
    ld de,input
seekVar:
    ld a,(de)
    inc de
    or a
    jr z,bigTry
    cp 'Z'+1
    jr nc,seekVar
    cp 'A'
    jr c,seekVar
tryTree:
    ; Bank T can now parse its input in the verified grammar layer.
    ld a,112
    jp extraScan
bigTry:
    ld a,14
    jp extraScan
doneEngine:
    ld sp,(oldsp)
    ret
parseError:
    ld (firsterr),hl
    ld hl,(readptr)
    ld de,input
    or a
    sbc hl,de
    ld a,l
    ld (errorpos),a
    jr doneEngine
original:
    xor a
    jp formatPoly
derivative:
    ld a,1
    jp formatPoly
integral:
    ld a,2
    jp formatPoly
card:
    call protect
    call c,puts
    jp newline
protect:
    call checkStop
    ld (catchsp),sp
    ld de,cardOk
    push de
    ld de,(outptr)
    ld (catchpc),de
    ld de,(col)
    ld (hint),de
invokeHL:
    jp (hl)
cardOk:
    or a
    ret
tooBig:
    ld hl,(attempt)
    ld a,h
    or l
    jr z,rangeError
    ld sp,hl
    jp testFail
rangeError:
    ld hl,errRange
    jr problem
tooDeep:
    ld hl,errDepth
    jr problem
tooLarge:
    ld a,(special)
    cp 9
    jr nz,syntaxError
    ld hl,errDegree
    jr problem
errDegree: .db "DEGREE >7",0
badDiv:
    ld hl,errDiv
    jr problem
notPoly:

syntaxError:
    ld hl,errSyntax
problem:
    ld sp,(catchsp)
    push hl
    ld hl,(catchpc)
    ld (outptr),hl
    ld de,(hint)
    ld (col),de
    ld de,endout
clearTail:
    ld a,h
    cp d
    jr nz,clearOne
    ld a,l
    cp e
    jr z,cleared
clearOne:
    ld (hl),' '
    inc hl
    jr clearTail
cleared:
    pop hl
    scf
    ret
errRange: .db "RANGE >32767",0
errDepth: .db "DEPTH LIMIT",0
errDiv: .db "UNDEFINED",0
errSyntax: .db "CHECK SYNTAX",0

; The OS scanner publishes CLEAR or MODE while a command is running.
; Test without consuming it. No OS calls on the private arithmetic stack.
; oldsp is saved on entry by each bank. Returning through its ordinary
; epilogue lets the loader restore the executable before touching the UI.
checkStop:
    push af
    ld a,($843F)
    cp $0f
    jr z,stopEngine
    cp $37
    jr z,stopEngine
    pop af
    ret
stopEngine:
    xor a
    ld (nextBank),a
    ld hl,msgStopped
    ld (firsterr),hl
    jp doneEngine

series:
    ; Share the existing OS-stack entry with TRACE, keeping every
    ; resident address used by 9.4 archives unchanged.
    ld a,11
    jp probeCommand

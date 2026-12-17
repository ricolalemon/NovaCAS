; TRACE grammar. A bare function is sampled at an integer. F:point
; accepts an arbitrary constant expression. F:a:b brackets a real zero.
#include "shared.inc"
#include "numstate.inc"
.org mathSlot
    jp npMain
    jp xpToken
    jp tNo
    jp npLiteral
xpExtended = base+68
npMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,0
    ld (attempt),hl
    ld (firsterr),hl
    ld (nrTask),hl
    ld (nrSlope),hl
    ld (nrKink),hl
    ld (nrSteps),hl
    ld (nrHaveX),hl
    ld hl,endout
    ld (outptr),hl
    ld hl,npParse
    call protect
    jr c,npDiagnostic
    ld a,(nrTask)
    or a
    ld a,nrBank
    jr nz,npNext
    ld a,nrDiffBank
npNext:
    ld (nextBank),a
    jp doneEngine
npDiagnostic:
    ld a,nrInput
    ld (nrStatus),a
    ld a,255
    ld (nrTask),a
    ld a,nrViewBank
    jr npNext
npParse:
    call tInit
    ld a,$c0
    ld (varFlags),a
    xor a
    ld (xpExtended),a
    ld (nrAt),a
    ld (nrHi),a
    call peek
    cp ':'
    jr nz,npFunction
    call npColon
    call npColon
    ld a,2
    ld (nrTask),a
npFunction:
    xor a
    call tExpr
    ld (nrFun),a
    ld (tRoot),a
    call peek
    or a
    jr z,npLast
    call npColon
    xor a
    call tExpr
    ld (nrAt),a
    call peek
    or a
    jr z,npLast
    call npColon
    xor a
    call tExpr
    ld (nrHi),a
    call peek
    or a
    jp nz,syntaxError
    ld a,(nrTask)
    or a
    jr nz,npReady
    inc a
    ld (nrTask),a
    jr npReady
npLast:
    ld a,(nrTask)
    or a
    jp nz,syntaxError
npReady:
    ld a,(varFlags)
    cp $c0
    jp nz,syntaxError
    xor a
    ld (varFlags),a
    ld a,(tCount)
    ld (tMark),a
    ret
npColon:
    call peek
    cp ':'
    jp nz,syntaxError
    jp advance
#include "xnames.inc"
#include "xtoken.inc"
#include "numliteral.inc"

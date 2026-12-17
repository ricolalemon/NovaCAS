; Solve L(D)y=g in the finite exponential-polynomial ring. For a term
; exp(lambda X) P(X), shift D -> D+lambda. L is triangular in the power
; basis. A root of multiplicity r requires r integrations, including the
; double resonance of a repeated characteristic root.
#include "shared.inc"
#include "odstate.inc"
.org fullSlot
osTerms = qFence-(odCap*odTerm)
osBackup = osTerms-288
osInv = lcd+252
osT = lcd+260
osNow = lcd+268
osPart = lcd+276
osJ = lcd+322
osNext = lcd+323
osSet = lcd+325
osPrinted = lcd+326
osK = lcd+328
osP = lcd+329
; Checked signed 128-bit coefficients. All 16-byte operands are little
; endian. No arithmetic wraps into another term, even after a failed fit.
owWidth = 16
owHeads = osBackup-odCap
owArray = owHeads-((odDegree+3)*(2*owWidth))
owUnit = owArray-owWidth
owDen = owUnit-owWidth
owX = owDen-(2*owWidth)
owY = owX+owWidth
owTmp = owX-owWidth
owSource = owTmp-owWidth
owDivBy = lcd+334
owFactor = lcd+337
owDelta = lcd+339
owDest = lcd+341
owScale = lcd+343
owIndex = lcd+345
owInspect = lcd+346
owTerm = lcd+348
owByte = lcd+350
owFlags = lcd+351
owPower = lcd+352
owLimit = lcd+353
owParity = lcd+354
owA = osBackup+16
owB = osBackup+144

osMain:
    ld (oldsp),sp
    ld sp,stacktop
    ; Keep the original DAG so that any failed arithmetic or display
    ; bound can still fall back to the exact local series.
    ld hl,lcd
    ld de,osBackup
    ld bc,288
    ldir
    ld a,(odN)
    or a
    jr z,osCopied
    ld hl,(outptr)
    ld de,osTerms
osTake:
    push af
    ld b,odTerm
osTakeByte:
    ld a,(hl)
    ld (de),a
    ld (hl),' '
    inc hl
    inc de
    djnz osTakeByte
    pop af
    dec a
    jr nz,osTake
osCopied:
    ; Save just the consumed flags (degree bytes). Large coefficients
    ; are recomputed from the pristine forcing, never a wrapped value.
    xor a
    ld (owMode),a
    ld hl,osTerms
    ld de,owHeads
    ld b,odCap
osHeads:
    ld a,(hl)
    ld (de),a
    inc de
    ld a,odTerm
    add a,l
    ld l,a
    jr nc,osNoCarry
    inc h
osNoCarry:
    djnz osHeads
    call owSaveIV
    ld hl,osLinear
    call protect
    jp nc,osReady
    ld de,errRange
    or a
    sbc hl,de
    add hl,de
    jr z,osWide
    ld de,osLong
    or a
    sbc hl,de
    add hl,de
    jr nz,osNoWide
osWide:
    call owStartIV
    ld a,1
osRedo:
    ld (owMode),a
    ld hl,osTerms
    ld de,owHeads
    ld b,odCap
osAgain:
    call checkStop
    ld a,(de)
    ld (hl),a
    inc de
    ld a,odTerm
    add a,l
    ld l,a
    jr nc,osNoCarry2
    inc h
osNoCarry2:
    djnz osAgain
    ld hl,osLinear
    call protect
    jr nc,osReady
    ld a,(oiCaller)
    or a
    jr z,osNoWide
    ld a,(owMode)
    cp 1
    jr nz,osNoWide
    ld de,osLong
    or a
    sbc hl,de
    add hl,de
    ld a,2
    jr z,osRedo
osNoWide:
    ld a,(oiCaller)
    or a
    jr z,osOdeError
    ld hl,osBackup
    ld de,lcd
    ld bc,288
    ldir
    ld a,oiRestoreBank
    jr osRequest
osOdeError:
    ; Reconstruct from the inputs, never from a partially solved table.
    ; Mode 3 stops before inversion. Its single-frequency test is exact.
    ld a,(owMode)
    cp 1
    jr nz,osOdeReport
    ld a,(odN)
    or a
    jr z,osOdeReport
    call owStartIV
    ld a,3
    jp osRedo
osOdeReport:
    ; Keep diagnostics on the ODE result page, never a generic scan.
    ld a,16
    ld (special),a
    call puts
    call newline
    jp doneEngine
osReady:
    ld a,(oiCaller)
    or a
    jr z,osOdeOK
    ld (special),a
    jp doneEngine
osOdeOK:
    xor a
    ld (obSimple),a
    ld a,(owMode)
    cp 3
    ld a,odSumBank
    jr z,osRequest
    ld a,(odStyle)
    or a
    jr z,osOrigin
    call osPolynomial
    ld a,odPointBank
    jr osRequest
osOrigin:
    ld a,odHomBank
osRequest:
    ld (nextBank),a
    jp doneEngine
osLinear:
    xor a
    ld (osPrinted),a
    ld a,(owMode)
    cp 2
    call z,owReflect
    ld a,(owMode)
    cp 3
    jr z,osStart
    ld a,(oiCaller)
    or a
    jr nz,osStart
    ld a,'P'
    call tag
osStart:
    ld a,(odN)
    or a
    jr z,osComplete
    ld b,a
    ld hl,osTerms
osPick:
    ld a,(hl)
    cp $ff
    jr nz,osNew
    ld de,odTerm
    add hl,de
    djnz osPick
osComplete:
    ld a,(osPrinted)
    or a
    jr nz,osReturn
    ld a,'0'
    call put
osReturn:
    ld a,(odIV)
    cp 2
    jp z,owIVReturn
    ld a,(owMode)
    cp 2
    jp z,newline
    ld a,(oiCaller)
    or a
    jp z,newline
    ld a,(lines)
    cp 24
    jp nc,osOverflow
    call plusSign
    ld a,'C'
    call put
    jp newline
osNew:
    inc hl
    ld de,osRoot
    call odEight
    ld hl,(osRoot+4)
    ld a,h
    or l
    ld (osDouble),a
    xor a
    ld (osMax),a
    ld hl,odBlank
    ld de,osTable
    call odEight
    ld hl,osTable
    ld de,osTable+8
    ld bc,(odDegree+2)*8
    ldir
    ld a,(odN)
    ld b,a
    ld hl,osTerms
osCollect:
    push bc
    push hl
    ld a,(hl)
    cp $ff
    jr z,osSkip
    inc hl
    ld de,osRoot
    ld b,8
osCompare:
    ld a,(de)
    cp (hl)
    jr nz,osSkip
    inc hl
    inc de
    djnz osCompare
    pop de
    push de
    ld a,(de)
    ld c,a
    ld a,$ff
    ld (de),a
    ld a,(osMax)
    cp c
    jr nc,osSmaller
    ld a,c
    ld (osMax),a
osSmaller:
    ld a,c
    push hl
    call osAddress
    ex de,hl
    pop hl
    call odEight
osSkip:
    pop hl
    ld de,odTerm
    add hl,de
    pop bc
    djnz osCollect
    call osShift
    ld a,(owMode)
    cp 3
    jp z,osOneBand
    or a
    jr z,osNormal
    call owGroup
    jp osStart
osNormal:
    ld a,(osMax)
    ld (osJ),a
osLower:
    call osAddress
    ld de,osNow
    call odEight
    ld a,(osRes)
    or a
    call z,osFirst
    ld a,(osRes)
    cp 2
    call c,osSecond
    ld hl,osNow
    call odLoadL
    ld hl,osInv
    call odLoadR
    call odProduct
    ld a,(osRes)
    or a
    jr z,osStore
    ld a,(osJ)
    inc a
    call osDivide
    ld a,(osRes)
    cp 2
    jr nz,osClear
    ld a,(osJ)
    add a,2
    call osDivide
osClear:
    ld a,(osJ)
    call osAddress
    ex de,hl
    ld hl,odBlank
    call odEight
osStore:
    ld a,(osJ)
    ld hl,osRes
    add a,(hl)
    call osAddress
    ex de,hl
    call odSave
    ld hl,osJ
    dec (hl)
    ld a,(hl)
    jp p,osLower
    ld a,(osMax)
    ld hl,osRes
    add a,(hl)
    ld (osMax),a
    call osInitial
    call osWriteGroup
    jp osStart
osAddress:
    add a,a
    add a,a
    add a,a
    ld e,a
    ld d,0
    ld hl,osTable
    add hl,de
    ret
osFirst:
    ld a,(osJ)
    inc a
    call osAddress
    call odLoadL
    ld hl,osL1
    call odLoadR
    call odProduct
    jr osSubtract
osSecond:
    ld a,(osJ)
    add a,2
    call osAddress
    call odLoadL
    ld hl,osL2
    call odLoadR
    call odProduct
    ld a,(osJ)
    add a,2
    call osScale
osSubtract:
    ld a,(osJ)
    inc a
    call osScale
    ld hl,odZ
    call odNegate
    ld hl,odZ
    call odLoadR
    ld hl,osNow
    call odLoadL
    call odSum
    ld de,osNow
    jp odSave
osDivide:
    ld e,a
    ld d,0
    ld hl,1
    jr osRatio
osScale:
    ld l,a
    ld h,0
    ld de,1
osRatio:
    ld (odR),hl
    ld (odR+2),de
    ld hl,odBlank
    ld de,odR+4
    call odFour
    ld hl,odZ
    call odLoadL
    jp odProduct
osScalar:
    ld de,odR
    call odFour
    ld de,odR+4
    ld hl,odBlank
    jp odFour
osShift:
    ld hl,odA
    call osScalar
    ld hl,odR
    ld de,osL2
    call odEight
    ld hl,osRoot
    call odLoadL
    call odProduct
    ld de,osT
    call odSave
    ld hl,odZ
    call odLoadL
    ld hl,odB
    call osScalar
    call odSum
    ld hl,odZ
    call odLoadL
    ld hl,osT
    call odLoadR
    call odSum
    ld de,osL1
    call odSave
    ; L still contains A*lambda+B.
    ld hl,osRoot
    call odLoadR
    call odProduct
    ld hl,odZ
    call odLoadL
    ld hl,odC
    call osScalar
    call odSum
    ld de,osL0
    call odSave
    ld hl,osL0
    call odZero
    ld a,0
    jr nz,osOrder
    ld hl,osL1
    call odZero
    ld a,1
    jr nz,osOrder
    inc a
osOrder:
    ld (osRes),a
    ld a,(owMode)
    cp 3
    ret z
    ld a,(osRes)
    add a,a
    add a,a
    add a,a
    ld e,a
    ld d,0
    ld hl,osL0
    add hl,de
    call odLoadL
    ld hl,(odL+4)
    ld a,h
    or l
    jr nz,osComplex
    ld hl,(odL+2)
    ld de,(odL)
    call fNormalize
    ld (osInv),hl
    ld (osInv+2),de
    ld hl,odBlank
    ld de,osInv+4
    jp odFour
osComplex:
    ld hl,odL
    call odLoadR
    ld hl,odR+4
    call odOpposite
    call odProduct
    ; Invert the norm once, then multiply the conjugate by it.
    ld hl,(odZ+2)
    ld de,(odZ)
    ld (odL),hl
    ld (odL+2),de
    ld hl,odBlank
    ld de,odL+4
    call odFour
    call odProduct
    ld de,osInv
    jp odSave
; Only the ordinary real monomial solution is in osTable. A wide
; solution or a sum of frequencies is evaluated using P(...) instead.
osPolynomial:
    ld a,(odN)
    or a
    jr z,osHomOnly
    ld b,a
    ld a,(owMode)
    or a
    ret nz
    ld hl,osTerms+1
osIsPoly:
    push hl
    call odZero
    pop hl
    ret nz
    ld de,odTerm
    add hl,de
    djnz osIsPoly
    ld a,1
    ld (obSimple),a
    ret
osHomOnly:
    ld a,2
    ld (obSimple),a
    ret
osOneBand:
    ld a,(odN)
    ld b,a
    ld hl,osTerms
    ld de,odTerm
osOneCheck:
    ld a,(hl)
    cp $ff
    jp nz,osOverflow
    add hl,de
    djnz osOneCheck
    ret
osInitial:
    ld a,(odIV)
    or a
    ret z
    ld hl,osTable
    ld de,odZ
    call odEight
    call osPair
    ld hl,odU
    call osRemove
    ld hl,(odA)
    ld a,h
    or l
    ret z
    ld hl,osRoot
    call odLoadL
    ld hl,osTable
    call odLoadR
    call odProduct
    ld hl,odZ
    call odLoadL
    ld hl,osTable+8
    call odLoadR
    call odSum
    call osPair
    ld hl,odV
osRemove:
    push hl
    call odValue
    call fKeep
    ld hl,(odZ)
    ld de,(odZ+2)
    call fMinus
    pop bc
    jp odWrite
osPair:
    ld a,(osDouble)
    or a
    ret z
    ld a,2
    jp osScale
#include "odrender.inc"
#include "odcx.inc"
#include "odwide.inc"
#include "odreflect.inc"
#include "odoffset.inc"

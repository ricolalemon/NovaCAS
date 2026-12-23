; NovaCAS 9. Private, read-only bytecode compiled with the program.
; There is no machine-code generation from user input. The TI never
; executes a program typed by the user. Only the verified banks run.
#include "shared.inc"
#include "casdef.inc"
.org fullSlot
vmFP = base+22
vmDir = base+24
vmSP = base+26
vmCaller = base+28
vmPage = base+30
vmCount = base+31
vmFuel = base+32
vmCalls = base+33
vmDefs = base+35
vmLast = base+37
vmLH = base+38
vmRH = base+40
vmLD = base+42
vmRD = base+44
vmSwap = base+46
vmResult = base+48
vmIndex = base+50
vmSafe = base+52
vmSavedPC = base+53
vmSavedTop = base+55
vmSavedFP = base+57
vmSavedN = base+59
vmV = vmLimit
vmG = vmV+(224*3)
vmLaunch:
    ld (oldsp),sp
    ld (vmDir),ix
    ld sp,stacktop
    call clearRows
    ld hl,0
    ld (attempt),hl
    ld (firsterr),hl
    ld (vmFP),hl
    ld (vmPage),hl
    ld (vmDefs),hl
    ld (vmLast),hl
    ld (vmSwap),hl
    ld (vmFuel),hl
    ld (vmCalls),hl
    ld (vmSafe),hl
    ld hl,vmRun
vmProtected:
    call protect
    jp nc,doneEngine
    ld a,(vmSafe)
    or a
    jr z,vmUncaught
    ld hl,vmResume
    jr vmProtected
vmUncaught:
    push hl
    call clearRows
    pop hl
    call puts
    call newline
    jp doneEngine
vmRun:
    ld hl,vmV
    ld de,vmV+1
    ld bc,qFence-vmV-1
    ld (hl),0
    ldir
    ld hl,vmSeeds
    ld de,vmV
    ld bc,vmSeedsEnd-vmSeeds
    ldir
    ld a,(vmSeedsEnd-vmSeeds)/3
    ld (vmCount),a
    ld hl,result+256
    ld de,result+257
    ld bc,223
    ld (hl),0
    ldir
    ld hl,result+260
    ld a,1
vmVarBits:
    ld (hl),a
    inc hl
    add a,a
    jr nc,vmVarBits
    ld hl,lcd
    ld de,0
    ld bc,vmMain
    ld a,vmFirst
    jp vmCall
vmSeeds:
    .db 0,0,0,0,0,1,0,0,2,0,0,3
    .db 2,'X',1,2,'Y',2,2,'A',4,2,'B',8
    .db 2,'T',16,2,'Z',32,2,'U',64,2,'N',128
    .db 3,0,0,0,255,255,1,1,2
vmSeedsEnd:
; HL always points past the evaluation stack. DE points at next opcode.
; The largest single expansion is 15 locals + 5 bytes of frame state.
; Check at opcode boundaries, leaving space for a further 300 hardware
; stack bytes including nested formatting, fractions and bank switches.
vmLoop:
    ld a,h
    cp $95
    jp nc,tooDeep
    ld a,(de)
    inc de
    cp 32
    jr c,vmPush
    cp 64
    jr c,vmLocal
    cp 96
    jr c,vmLiteral
    cp 160
    jr nc,vmProc
    sub 96
    add a,a
    ld c,a
    ld b,0
    push hl
    ld hl,vmTable
    add hl,bc
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    ex (sp),hl
    ret
vmLiteral:
    push hl
    add a,(vmPool & 255)-64
    ld l,a
    ld h,vmPool >> 8
    ld a,(hl)
    pop hl
    jr vmPush
vmLocal:
    ld c,a
    and 15
    push hl
    ld hl,(vmFP)
    ld b,0
    bit 4,c
    ld c,a
    add hl,bc
    jr nz,vmWrite
    ld a,(hl)
    pop hl
vmPush:
    ld (hl),a
    inc hl
    jr vmLoop
vmWrite:
    pop bc
    dec bc
    ld a,(bc)
    ld (hl),a
    ld h,b
    ld l,c
    jr vmLoop
vmProc:
    cp vmFarBase
    jr nc,vmFar
    sub 160
    ld c,a
    add a,a
    add a,c
    ld c,a
    ld b,0
    push hl
    ld hl,vmLib
    add hl,bc
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld a,(hl)
    pop hl
    jr vmCall
vmFar:
    sub vmFarBase
    push af
    ld a,(de)
    inc de
    ld c,a
    ld a,(de)
    inc de
    ld b,a
    pop af
vmCall:
    ; A direct tail return does not need to page the discarded code
    ; back in. FF marks a tail call. The callee replaces its arguments
    ; by one value, so a tail caller has its frame directly underneath.
    push bc
    push af
    ld a,d
    or a
    jr z,vmCallSite
    ld a,(de)
    cp 99
    jr nz,vmCallSite
    ld d,$ff
vmCallSite:
    pop af
    push de
    push hl
    ld c,a
    ld a,(vmPage)
    ld b,a
    push bc
    ld a,c
    call vmLoad
    call vmCheck
    pop bc
    ld a,b
    pop hl
    pop de
    pop bc
    push af
    push de
    ld a,(bc)
    and 15
    ld e,a
    ld d,0
    push hl
    or a
    sbc hl,de
    ld de,(vmFP)
    ld (vmFP),hl
    pop hl
    ld a,(bc)
    inc bc
    rrca
    rrca
    rrca
    rrca
    and 15
    jr z,vmNoLocals
vmZeroLocal:
    ld (hl),0
    inc hl
    dec a
    jr nz,vmZeroLocal
vmNoLocals:
    ld (hl),e
    inc hl
    ld (hl),d
    inc hl
    pop de
    ld (hl),e
    inc hl
    ld (hl),d
    inc hl
    pop af
    ld (hl),a
    inc hl
    ld d,b
    ld e,c
    jp vmLoop
vm_ret:
    dec hl
    ld c,(hl)
    push bc
vmReturn:
    ; All return paths leave exactly one result, with the saved
    ; FP, caller PC and page in the five bytes directly below it.
    ld de,(vmFP)
    push de
    ld bc,-5
    add hl,bc
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld (vmFP),bc
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ld a,d
    or e
    jr z,vmEnd
    ld a,d
    cp $ff
    jr z,vmTail
    push de
    ld bc,vmWin
    ld a,(hl)
    ex de,hl
    or a
    sbc hl,bc
    call nc,vmLoad
    pop de
    pop hl
    pop bc
    ld a,c
    jp vmPush
vmTail:
    pop hl
    jr vmReturn
vmEnd:
    pop hl
    pop bc
    ret
; Limit calls and loop branches independently of DAG depth.
vmCheck:
    call checkStop
    ld hl,(vmCalls)
    inc hl
    ld (vmCalls),hl
    ld a,h
    or l
    ret nz
vmExhausted:
    ld hl,vmLimitMsg
    jp problem
vmLimitMsg: .db "WORK LIMIT",0
; Enter TI-OS only on its own stack. Keep the operating system's
; stack footprint exactly the same as for an ordinary bank fetch.
vmLoad:
    or a
    ret z
    ld hl,vmPage
    cp (hl)
    ret z
    cp vmPages+1
    jr nc,vmBad
    ld c,a
    ld b,0
    ld hl,(vmSwap)
    inc hl
    ld (vmSwap),hl
    ld a,h
    cp 4
    jr nc,vmExhausted
    ; Do not mark the requested page resident until its swap is allowed.
    ; A checkpoint can otherwise resume in a previous page at this limit.
    ld a,c
    ld (vmPage),a
    ld h,b
    ld l,c
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,bc
    ld bc,vmDirOffset
    add hl,bc
    ld de,(vmDir)
    add hl,de
    push hl
    pop ix
    ld c,(ix+8)
    ld b,0
    ex de,hl
    add hl,bc
    ld bc,mathSlot
    ld (vmSP),sp
    ld sp,(oldsp)
    pop de
    ld (vmCaller),de
    call fetchSlice
    ld de,(vmCaller)
    push de
    ld sp,(vmSP)
    jr c,vmBad
    ld a,(hl)
    or a
    jr nz,vmBad
    inc hl
    ld de,vmWin
    ld ix,(vmDir)
    jp unpack
vmBad:
    ld hl,msgModule
    ld (firsterr),hl
    jp doneEngine
vmTable:
#include "casop.inc"
vm_lit:
    ld a,(de)
    inc de
    jp vmPush
vm_get:
    ld a,(de)
    inc de
    jr vmGetGlobal
vm_getm:
    dec hl
    ld a,(hl)
vmGetGlobal:
    call vmGlobal
    ld a,(bc)
    jp vmPush
vm_set:
    ld a,(de)
    inc de
    call vmGlobal
    dec hl
    ld a,(hl)
    ld (bc),a
    jp vmLoop
vm_setm:
    dec hl
    dec hl
    ld a,(hl)
    call vmGlobal
    inc hl
    ld a,(hl)
    ld (bc),a
    jp vmLoop
vmGlobal:
    cp qFence-vmG
    jp nc,vmExhausted
    ld bc,vmG
    add a,c
    ld c,a
    ret nc
    inc b
    ret
vm_at:
    dec hl
    ld a,(hl)
    call vmAt
    ld a,(bc)
    jp vmPush
vm_store:
    dec hl
    dec hl
    ld a,(hl)
    call vmAt
    inc hl
    ld a,(hl)
    ld (bc),a
    jp vmLoop
vmAt:
    ld bc,result
    add a,c
    ld c,a
    ret nc
    inc b
    ret
vm_jump:
    ld a,(de)
    inc de
    or a
    jr z,vmExtended
    ld c,a
    rlca
    sbc a,a
    ld b,a
    ex de,hl
    add hl,bc
    ex de,hl
    jr vmChecked
vmExtended:
    ld a,(de)
    inc de
    ld c,a
    ld a,(de)
    ld d,a
    ld e,c
vmChecked:
    push hl
    call vmCheck
    pop hl
    jp vmLoop
vm_jz:
    dec hl
    ld a,(hl)
    or a
    jr z,vm_jump
    jr vmSkip
vm_jnz:
    dec hl
    ld a,(hl)
    or a
    jr nz,vm_jump
vmSkip:
    ld a,(de)
    inc de
    or a
    jp nz,vmLoop
    inc de
    inc de
    jp vmLoop
vm_drop:
    dec hl
    jp vmLoop
vm_inc:
    dec hl
    inc (hl)
    jr vmKeep
vm_dec:
    dec hl
    dec (hl)
    jr vmKeep
vm_add8:
    dec hl
    ld a,(hl)
    dec hl
    add a,(hl)
    jp vmPush
vm_sub8:
    dec hl
    ld a,(hl)
    dec hl
    neg
    add a,(hl)
    jp vmPush
vm_eq8:
    dec hl
    ld a,(hl)
    dec hl
    cp (hl)
    jr z,vmYes
    jr vmZero
vm_ne8:
    dec hl
    ld a,(hl)
    dec hl
    cp (hl)
    jr nz,vmYes
    jr vmZero
vm_le8:
    dec hl
    ld a,(hl)
    dec hl
    cp (hl)
    jr nc,vmYes
    jr vmZero
vm_gt8:
    dec hl
    ld a,(hl)
    dec hl
    cp (hl)
    jr c,vmYes
    jr vmZero
vm_ge8:
    dec hl
    ld a,(hl)
    dec hl
    cp (hl)
    jr z,vmYes
    jr c,vmYes
    jr vmZero
vm_lt8:
    dec hl
    ld a,(hl)
    dec hl
    cp (hl)
    jr z,vmZero
    jr nc,vmYes
    jr vmZero
vm_not8:
    dec hl
    ld a,(hl)
    or a
    jr nz,vmZero
vmYes:
    ld a,1
    jp vmPush
vmZero:
    xor a
    jp vmPush
vmKeep:
    inc hl
    jp vmLoop
vm_and8:
    dec hl
    ld a,(hl)
    dec hl
    and (hl)
    jp vmPush
vm_or8:
    dec hl
    ld a,(hl)
    dec hl
    or (hl)
    jp vmPush
vm_xor8:
    dec hl
    ld a,(hl)
    dec hl
    xor (hl)
    jp vmPush
vm_neg8:
    dec hl
    ld a,(hl)
    neg
    jp vmPush
vm_shl:
    dec hl
    sla (hl)
    jr vmKeep
vm_shr:
    dec hl
    srl (hl)
    jr vmKeep
vm_putc:
    dec hl
    ld a,(hl)
    call put
    jr vmZero
vm_number:
    dec hl
    push hl
    push de
    ld a,(hl)
    call vmInteger
    call signedNum
    pop de
    pop hl
    jr vmZero
vm_text:
    push hl
    ex de,hl
    call puts
    inc hl
    ex de,hl
    pop hl
    jr vmZero
vm_fail:
    ex de,hl
    jp problem
vm_nl:
    ld a,(lines)
    cp 25
    jr c,vmLineOk
    ld hl,vmLong
    jp problem
vmLong: .db "OUTPUT LIMIT - USE ONE",0
vmLineOk:
    call newline
    jr vmZero
vm_size:
    ld a,(vmCount)
    jp vmPush
vm_trim:
    dec hl
    ld a,(hl)
    cp 15
    jp c,vmExhausted
    ld a,(vmCount)
    cp (hl)
    jp c,vmExhausted
    ld a,(hl)
    ld (vmCount),a
    jp vmPush
vm_wipe:
    ld a,1
    ld (vmLast),a
    push hl
    push de
    call clearRows
    pop de
    pop hl
    jp vmZero
vm_column:
    ld a,(col)
    jp vmPush
vm_row:
    ld a,(lines)
    jp vmPush
; DAG entries are interned triples. Immediate signed 16-bit integers
; are stored big-endian. Fractions refer to two integer entries.
vm_kind:
    dec hl
    ld a,(hl)
    call vmPtr
    ld a,(bc)
    jp vmPush
vm_left:
    dec hl
    ld a,(hl)
    call vmPtr
    inc bc
    ld a,(bc)
    jp vmPush
vm_right:
    dec hl
    ld a,(hl)
    call vmPtr
    inc bc
    inc bc
    ld a,(bc)
    jp vmPush
vmPtr:
    ld b,a
    ld a,(vmCount)
    ld c,a
    ld a,b
    cp c
    jp nc,vmExhausted
vmPtrUnchecked:
    ld b,vmV >> 8
    ld c,a
    add a,a
    jr nc,vmPtrLow
    inc b
vmPtrLow:
    add a,c
    ld c,a
    ret nc
    inc b
    ret
vmInteger:
    call vmPtr
    inc bc
    ld a,(bc)
    ld h,a
    inc bc
    ld a,(bc)
    ld l,a
    ret
vm_node:
    dec hl
    ld c,(hl)
    dec hl
    ld b,(hl)
    dec hl
    ld a,(hl)
    jr vmPack
vm_small:
    dec hl
    ld c,(hl)
    ld b,0
    xor a
vmPack:
    push hl
    push de
    call vmIntern
vmAnswer:
    pop de
    pop hl
    jp vmPush
; A:BC -> A, clobbers all other registers.
vmIntern:
    ld d,a
    ld a,(vmCount)
    ld e,a
    ld hl,vmV
vmInternLoop:
    ld a,d
    cp (hl)
    inc hl
    jr nz,vmSkipTwo
    ld a,b
    cp (hl)
    inc hl
    jr nz,vmSkipOne
    ld a,c
    cp (hl)
    jr z,vmExisting
    jr vmSkipOne
vmSkipTwo:
    inc hl
vmSkipOne:
    inc hl
    dec e
    jr nz,vmInternLoop
    ld a,(vmCount)
    cp 224
    jp nc,vmExhausted
    ld (hl),d
    inc hl
    ld (hl),b
    inc hl
    ld (hl),c
    ; Cache variable masks independently of the expression itself.
    ; This scratch space is released when printing begins.
    push af
    ld a,(vmLast)
    or a
    jr nz,vmNoMask
    ld a,(vmCount)
    ld l,a
    ld h,0
    ld de,result+256
    add hl,de
    push hl
    call vmPtrUnchecked
    ld a,(bc)
    cp 4
    ld a,0
    jr c,vmSetBits
    inc bc
    ld a,(bc)
    ld l,a
    ld h,0
    add hl,de
    ld a,(hl)
    push af
    inc bc
    ld a,(bc)
    ld l,a
    ld h,0
    add hl,de
    pop af
    or (hl)
vmSetBits:
    pop hl
    ld (hl),a
vmNoMask:
    pop af
    ld hl,vmCount
    inc (hl)
    ret
vmExisting:
    ld a,(vmCount)
    sub e
    ret
vmMakeInt:
    ld b,h
    ld c,l
    xor a
    jr vmIntern
; Decode rational at A to HL/DE.
vmRational:
    call vmPtr
    ld a,(bc)
    or a
    jr z,vmIntRat
    dec a
    jp nz,syntaxError
    inc bc
    ld a,(bc)
    push bc
    call vmInteger
    pop bc
    push hl
    inc bc
    ld a,(bc)
    call vmInteger
    ex de,hl
    pop hl
    ret
vmIntRat:
    inc bc
    ld a,(bc)
    ld h,a
    inc bc
    ld a,(bc)
    ld l,a
    ld de,1
    ret
vm_qneg:
    dec hl
    ld a,(hl)
    push hl
    push de
    call vmRational
    call negative
    jp vmMakeRat
vm_qadd:
    xor a
    jr vmPair
vm_qmul:
    ld a,1
    jr vmPair
vm_qdiv:
    ld a,2
vmPair:
    ld b,a
    dec hl
    ld a,(hl)
    dec hl
    push hl
    push de
    push bc
    ld c,(hl)
    push bc
    call vmRational
    pop bc
    bit 1,b
    jr z,vmRightReady
    ld a,h
    or l
    jp z,badDiv
    bit 7,h
    jr z,vmInvPos
    call negative
    ex de,hl
    call negative
    ex de,hl
vmInvPos:
    ex de,hl
vmRightReady:
    ld (vmRH),hl
    ld (vmRD),de
    ld a,c
    call vmRational
    ld (vmLH),hl
    ld (vmLD),de
    pop bc
    ld a,b
    or a
    jr nz,vmTimes
    ; Scale by lcm rather than the denominator product.
    ld hl,(vmRD)
    call reduce
    ld b,h
    ld c,l
    ld hl,(vmRH)
    call mul16
    push hl
    ld hl,(vmLH)
    ld d,b
    ld e,c
    call mul16
    pop de
    call add16
    push hl
    ld hl,(vmLD)
    ld d,b
    ld e,c
    call mul16
    ex de,hl
    pop hl
    call reduce
    jr vmMakeRat
vmTimes:
    ld de,(vmRD)
    call reduce
    ld (vmLH),hl
    ld (vmRD),de
    ld hl,(vmRH)
    ld de,(vmLD)
    call reduce
    push de
    ld de,(vmLH)
    call mul16
    pop de
    push hl
    ld hl,(vmRD)
    call mul16
    ex de,hl
    pop hl
vmMakeRat:
    push de
    call vmMakeInt
    pop hl
    ld b,a
    dec hl
    ld a,h
    or l
    ld a,b
    jp z,vmAnswer
    inc hl
    push bc
    call vmMakeInt
    pop bc
    ld c,a
    ld a,1
    call vmIntern
    jp vmAnswer

; Optional, independent source records. No memory allocation or VAT
; manipulation. Before reading or committing a record, verify the real
; RAM variable's name, type, total length, signature and the selected CRC.
vmDefName:
    .db $15,"NVSLOTS",0
vmSignature:
    .db "NF90"
vmStoreError:
    ld hl,vmStoreMsg
    jp problem
vmStoreMsg: .db "CHECK NVSLOTS",0
vmFindDefs:
    ld hl,(vmDefs)
    ld a,h
    or l
    ret nz
    ld hl,vmDefName
    ld (vmSP),sp
    ld sp,(oldsp)
    call locate
    ld sp,(vmSP)
    jr c,vmStoreError
    ld a,d
    or a
    jr nz,vmStoreError
    ld a,e
    cp 220
    jr nz,vmStoreError
    ld de,vmSignature
    ld b,4
vmMagic:
    ld a,(de)
    cp (hl)
    jr nz,vmStoreError
    inc de
    inc hl
    djnz vmMagic
    ld (vmDefs),hl
    ret
; A = function index 1..3
vmSlotAddr:
    dec a
    cp 3
    jr nc,vmStoreError
    ld hl,(vmDefs)
    or a
    ret z
    ld bc,72
    add hl,bc
    dec a
    ret z
    add hl,bc
    ret
vmRecord:
    push af
    call vmFindDefs
    pop af
    call vmSlotAddr
    push hl
    ld a,(hl)
    cp maxlen+1
    jr nc,vmStoreError
    ld bc,70
    call checksum
    ld a,(hl)
    cp e
    jr nz,vmStoreError
    inc hl
    ld a,(hl)
    cp d
    jr nz,vmStoreError
    pop hl
    ret
vm_slot:
    dec hl
    ld a,(hl)
    push hl
    push de
    call vmRecord
    ld a,(hl)
    jp vmAnswer
vm_save:
    dec hl
    ld c,(hl)
    dec hl
    ld b,(hl)
    dec hl
    ld a,(hl)
    push hl
    push de
    push bc
    call vmRecord
    pop bc
    ld a,b
    add a,c
    jp c,vmStoreError
    cp maxlen+1
    jp nc,vmStoreError
    push hl
    ld (hl),c
    inc hl
    ex de,hl
    ld hl,input
    ld a,b
    ld b,0
    add a,l
    ld l,a
    jr nc,vmSaveLow
    inc h
vmSaveLow:
    ld a,c
    or a
    jr z,vmClearRest
    ldir
vmClearRest:
    ld c,a
    ld a,maxlen
    sub c
    jr z,vmAddCRC
    ld b,a
    xor a
vmPad:
    ld (de),a
    inc de
    djnz vmPad
vmAddCRC:
    pop hl
    ld bc,70
    call checksum
    ld (hl),e
    inc hl
    ld (hl),d
    ld a,1
    jp vmAnswer
; Current scanner source: main input or previously verified slot.
vm_source:
    ld a,(vmG+nv_M_SOURCE)
    jp vmPush
vm_inputlen:
    ld a,(length)
    jp vmPush
vm_here:
    ld a,(vmG+nv_M_POS)
    jr vmReadChar
vm_take:
    ld a,(vmG+nv_M_POS)
    ld c,a
    inc a
    ld (vmG+nv_M_POS),a
    ld a,c
    jr vmReadChar
vm_peek:
    dec hl
    ld a,(hl)
vmReadChar:
    push hl
    push de
    call vmChar
    jp vmAnswer
vmChar:
    push af
    ld a,(vmG+nv_M_SOURCE)
    or a
    jr z,vmMainText
    call vmSlotAddr
    ld b,(hl)
    inc hl
    jr vmGotText
vmMainText:
    ld a,(length)
    ld b,a
    ld hl,input
vmGotText:
    pop af
    cp b
    jr nc,vmCharEnd
    ld c,a
    ld b,0
    add hl,bc
    ld a,(hl)
    ret
vmCharEnd:
    xor a
    ret
vm_token:
    push hl
    push de
    ld hl,vmNames
vmFindToken:
    ld a,(hl)
    or a
    jp z,vmAnswer
    inc hl
    push af
    ld a,(vmG+nv_M_POS)
vmMatch:
    push hl
    push af
    call vmChar
    ld c,a
    pop af
    pop hl
    ld b,a
    ld a,(hl)
    inc hl
    or a
    jr z,vmMatched
    cp c
    ld a,b
    jr z,vmCompareLast
vmNextToken:
    ld a,(hl)
    inc hl
    or a
    jr nz,vmNextToken
    pop af
    jr vmFindToken
vmCompareLast:
    inc a
    jr vmMatch
vmMatched:
    ld a,b
    ld (vmG+nv_M_POS),a
    pop af
    jp vmAnswer
vm_name:
    dec hl
    ld b,(hl)
    push hl
    ld hl,vmNames
vmPrintName:
    ld a,(hl)
    inc hl
    or a
    jp z,syntaxError
    cp b
    jr z,vmPrintText
vmSkipChars:
    ld a,(hl)
    inc hl
    or a
    jr nz,vmSkipChars
    jr vmPrintName
vmPrintText:
    call puts
    pop hl
    jp vmZero
vmNames:
#include "casnames.inc"
vm_val:
    dec hl
    ld a,(hl)
    call vmPtr
    ld a,(bc)
    or a
    jr nz,vmNoValue
    inc bc
    ld a,(bc)
    or a
    jr nz,vmNoValue
    inc bc
    ld a,(bc)
    jp vmPush
vmNoValue:
    ld a,255
    jp vmPush
vm_bits:
    dec hl
    ld a,(hl)
    ld bc,result+256
    add a,c
    ld c,a
    jr nc,vmBitsLo
    inc b
vmBitsLo:
    ld a,(bc)
    jp vmPush
; Largest s with s^2 dividing a positive integer. Repeated factors
; are removed without ever reserving trial divisors in the DAG.
vm_square:
    dec hl
    ld a,(hl)
    push hl
    push de
    call vmInteger
    ld (vmLH),hl
    ld hl,1
    ld (vmRH),hl
    inc hl
    ld (vmLD),hl
vmSquareStep:
    ld hl,(vmLD)
    ld a,l
    cp 182
    jr nc,vmSquareEnd
    ld d,h
    ld e,l
    call mul16
    ex de,hl
    ld hl,(vmLH)
    ld a,h
    or l
    jr z,vmSquareEnd
    or a
    sbc hl,de
    jr c,vmSquareEnd
    add hl,de
    call divide
    ld a,b
    or c
    jr nz,vmSquareNext
    ld (vmLH),hl
    ld hl,(vmRH)
    ld de,(vmLD)
    call mul16
    ld (vmRH),hl
    jr vmSquareStep
vmSquareNext:
    ld hl,(vmLD)
    inc hl
    ld (vmLD),hl
    jr vmSquareStep
vmSquareEnd:
    ld hl,(vmRH)
    call vmMakeInt
    jp vmAnswer
; A speculative algebraic transform can fail without losing the
; exact input or the result already obtained. One checkpoint, taken
; outside printing, snapshots the DAG watermark and global state.
vm_begin:
    ld a,(vmSafe)
    or a
    jp nz,vmZero
    ld a,(vmPage)
    ld (vmSafe),a
    ld (vmSavedPC),de
    ld (vmSavedTop),hl
    push de
    push hl
    ld hl,(vmFP)
    ld (vmSavedFP),hl
    ld a,(vmCount)
    ld (vmSavedN),a
    ld hl,vmG
    ld de,result+480
    ld bc,qFence-vmG
    ldir
    ld hl,endout
    ld (catchpc),hl
    pop hl
    pop de
    jp vmYes
vm_commit:
    xor a
    ld (vmSafe),a
    jp vmZero
vmResume:
    ld a,(vmSafe)
    ld b,a
    xor a
    ld (vmSafe),a
    ld a,b
    call vmLoad
    ld hl,result+480
    ld de,vmG
    ld bc,qFence-vmG
    ldir
    ld hl,(vmSavedFP)
    ld (vmFP),hl
    ld a,(vmSavedN)
    ld (vmCount),a
    ld hl,result
    ld (outptr),hl
    ld (catchpc),hl
    ld hl,(vmSavedTop)
    ld de,(vmSavedPC)
    jp vmZero
; Return a request to the checked loader, never an address.
; opStart and opID are owned by operators once the VM returns.
vm_legacy:
    dec hl
    ld a,(hl)
    cp 27
    jr z,vmHandoff
    cp 52
    jr z,vmHandoff
    ld (base+33),a
    cp 16
    ld a,6
    jr z,vmTransfer
    ld a,4
vmTransfer:
    ld (base+38),a
    ld a,70
vmHandoff:
    ld (nextBank),a
    jp doneEngine
vm_jumpIf:
    jp syntaxError
vmNativeEnd:
    .fill mathSlot-$
    .fill 32    ; reserved for fetchSlice, never store code or constants here
vmPool:
#include "pool.inc"
#include "caslib.inc"
vmReady:

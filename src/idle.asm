; Called only at the editor stack depth, never with a bank loaded.
#include "shared.inc"
.org waitScratch
; This code is running in plotSScreen. It has no return address in
; userMem. The OS can take over permanently during GetKey. Only release
; the exact known size at the fixed base, with two independent checks.
    call apdProtect
    ld hl,(entrySize)
    ld de,imageEnd-$9d93
    or a
    sbc hl,de
    jp nz,exitNova
    ld hl,(asmSize)
    sbc hl,de
    jp nz,exitNova
    ld hl,$9d95
    rst $28
    .dw $4357            ; DelMem, updates the positions in the VAT
    ld hl,0
    ld (asmSize),hl
    rst $28
    .dw $4972            ; GetKey, may never return
    push af
    ; Recover the installed source by name on wake, never pin a VAT pointer.
    ld hl,waitName
    rst $28
    .dw $417a            ; Mov9ToOP1
    rst $28
    .dw $42f1            ; ChkFindSym
    jr c,lost
    ld a,b
    or a
    jr nz,lost
    ex de,hl
    ld de,$9d95
    sbc hl,de
    jr c,lost
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    push hl
    ld hl,imageEnd-$9d93
    or a
    sbc hl,de
    pop hl
    jr nz,lost
    ld a,(hl)
    cp $bb
    jr nz,lost
    inc hl
    ld a,(hl)
    cp $6d
    jr nz,lost
    inc hl
    ; HL points at the code in the installed program. Inserting at userMem
    ; shifts this address by the allocation length (DE, marker included).
    add hl,de
    jr c,lost
    push hl
    ld hl,imageEnd-$9d93
    rst $28
    .dw $42fd            ; EnoughMem
    jr c,shortfall
    ld hl,imageEnd-$9d93
    ld de,$9d95
    rst $28
    .dw $42f7            ; InsertMem
    pop hl
    ld de,$9d95
    ld bc,imageEnd-$9d95
    ldir
    ld hl,imageEnd-$9d93
    ld (asmSize),hl
    call apdProtect
    pop af
    ld hl,cooked
    ld b,keysCount
keyLookup:
    cp (hl)
    inc hl
    jr z,keyFound
    inc hl
    djnz keyLookup
    jp waitKey
keyFound:
    ld a,(hl)
    jp dispatch
shortfall:
    pop hl
lost:
    ; GetKey has returned but no image is attached. Leave asmSize zero.
    ; Both register saves live on the original TI-OS stack.
    pop af
    rst $28
    .dw $456d
    pop iy
    pop ix
    ei
    ret
waitName: .db 6,"NOVACAS",0

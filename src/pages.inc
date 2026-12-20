; Data-only screens are addressed only while no bank is loaded.
demoAddress:
    ld a,1
; Unpack only the selected action list into the off-screen buffer.
; Page titles and basic tokens remain in RAM. For bigger sets a checked
; eight-byte descriptor loads just the chosen page, never code, directly
; into the far end of the framebuffer for in-place decompression.
actionAddress:
    call pageAddress
    ret c
    ld e,(hl)
    ld d,0
    inc hl
    add hl,de
    ld a,(hl)
    inc a
    jr nz,unpackAction
    inc hl
    call chooseAction
    jr c,unpackAction
    push hl
    pop ix
    ld bc,lcd
    ld hl,actionFile
    call fetchSlice
    ret c
unpackAction:
    ld de,lcd
    push de
    call unpack
    pop hl
    xor a
    ld d,a              ; 8-bit action-record lengths
    ld (editCache),a
    ret
; A is the bounded page number. All offsets, lengths and CRCs are
; compiled into the resident binary. Never follow pointers from RAM data.
pageAddress:
    push af
    call mathAddress
    pop bc
    ret c
    ld a,b
    add a,a
    add a,b
    add a,a
    ; The first byte of each descriptor is on the same page.
    add a,(pageTable-6)&255
    ld e,a
    ld d,pageTable>>8
checkedRecord:
    push hl              ; NVMATH body
    ex de,hl             ; compile-time descriptor
    nop                  ; preserve table alignment
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ex (sp),hl
    add hl,de
    ex (sp),hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    pop hl
    push hl
    push de
    call checksum
    pop hl
    or a
    sbc hl,de
    pop hl
    ret z
    scf
    ret
pageTable:
#include "cards.inc"
actionFile:
    .db $15,"NVTOOLS",0
    .dw actionBytes
    .db "NT80"

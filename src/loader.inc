; The OS keeps the source .8xp in RAM and executes a separate Asm( copy.
; Save the original address and length on the OS stack. No OS routine is
; called while a math module occupies the temporarily idle display code.
nextBank = base+81
runMath:
    ld sp,(oldsp)
    ld hl,prgName
    call locate
    jp c,modMissing
    ld bc,imageEnd-$9D93
    ; locate returned with carry clear. Compare the full 16-bit length.
    ex de,hl
    sbc hl,bc
    ex de,hl
    jp nz,modMissing
    ld bc,fullSlot-$9D93
    add hl,bc
    push hl
    ; Verify the dormant RAM source before trusting it for restoration.
    ld de,fullSlot
    ld bc,imageEnd-fullSlot
checkSource:
    ld a,(de)
    cp (hl)
    jp nz,modPop
    inc de
    inc hl
    dec bc
    ld a,b
    or c
    jr nz,checkSource
    ; The RAM catalogue and the payloads are checked independently.
    ; Name records, operation-to-bank map, unique entries and dictionary.
    ; Entry: offset, packed count, CRC, load address, one-byte name offset.
    call mathAddress
    jp c,modPop
    push hl
    ld bc,dirBytes
    call checksum
    ld hl,dirCRC
    or a
    sbc hl,de
    pop de
    jp nz,modPop
; Within a calculation the verified source and read-only catalogue
; remain on the OS stack. No key or VAT update occurs between banks.
; Recheck at the next invocation and check every payload on every load.
modLoop:
    xor a
    ld (nextBank),a
    ld a,(special)
    cp numEntries
    jp nc,modPop
    push de
    ; The auxiliary layer is part of the once-verified RAM directory.
    ; Overlays ending at pFence or sFence retain it. Others can use
    ; that whole range for execution or scratch. Restore on any error.
    ld hl,dirBytes-auxBytes-grammarBytes
    add hl,de
    ld de,pFence
    ld bc,grammarBytes
    ldir
    ld de,auxSlot
    ld bc,auxBytes
    ldir
    pop de
    push de
    ld l,a
    ld h,b                 ; previous LDIR consumed BC
    ld bc,routeStart
    add hl,bc
    add hl,de
    ld l,(hl)
    ld h,b                 ; routeStart fits in one byte
    ld c,l
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,bc
    ld bc,bankStart
    add hl,bc
    add hl,de
    push hl
    pop ix
    ld c,(ix+8)
    ld b,0
    ex de,hl
    add hl,bc
    ld bc,mathSlot
    nop                    ; retain following overlay addresses
    call fetchSlice
    jr c,modBad
    ; The CRC-protected prefix selects one of two fixed destinations.
    ; No absolute executable address is read from an archive variable.
    ld a,(hl)
    inc hl
    ld de,mathSlot
    or a
    jr z,modTarget
    dec a
    jr nz,modBad
    ld de,fullSlot
modTarget:
    pop ix
    push ix
    push de
    call unpack
    pop hl
    call invokeHL
    pop bc
    pop hl
    push hl
    push bc
    ld bc,imageEnd-fullSlot
    ld de,fullSlot
    ldir
    pop de
    pop hl
    ld (oldsp),sp
    ld a,(special)
    cp 40                     ; Ans uses GetKey for its own exit
    call nz,checkStop
    ld a,(nextBank)
    or a
    ret z
    push hl
    ld (special),a
    jp modLoop
modBad:
    pop hl
    pop hl
    ld bc,imageEnd-fullSlot
    ld de,fullSlot
    ldir
    jr modMissing
modPop:
    pop hl
modMissing:
    xor a
    ld (errorpos),a
    ld hl,msgModule
    ld (firsterr),hl
    ret
msgModule: .db "CHECK NV MODULES",0
#include "unpack.inc"
checksum:
    ld de,$ffff
; CCITT-FALSE in one byte step. x = data xor high, then x ^= x >> 4.
; new = low << 8 xor x << 12 xor x << 5 xor x. All shifts truncate.
crcNext:
    ld a,(hl)
    inc hl
    xor d
    ld d,a
    rrca
    rrca
    rrca
    rrca
    and $0f
    xor d
    ld d,a
    rrca
    rrca
    rrca
    and $1f
    xor e
    ld e,a
    ld a,d
    rlca
    rlca
    rlca
    rlca
    and $f0
    xor e
    ld e,d
    ld d,a
    ld a,e
    rrca
    rrca
    rrca
    and $e0
    xor e
    ld e,a
    dec bc
    ld a,b
    or c
    jr nz,crcNext
    ret
lookupSymbol:
    rst $28
    .dw $417A
    rst $28
    .dw $42F1
    ret
locate:
    call lookupSymbol
    ret c
    ld a,b
    or a
    scf
    ret nz
    ex de,hl
    ld de,imageEnd
    or a
    sbc hl,de
    ret c
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    or a
    ret

mathAddress:
    ld hl,modName
    call locate
    ret c
    ex de,hl
    ld bc,ramBytes
    sbc hl,bc
    ex de,hl
    ret z
    scf
    ret

; HL points to a checked name, length and magic. BC supplies 32 bytes
; of idle prefix space. IX describes offset, length, CRC and destination.
; Both executable banks and non-executable example records are checked.
fetchSlice:
    push bc
    push hl
    push ix
    call lookupSymbol
    pop ix
    pop hl
    jr c,noSlice
    ld a,b
    or a
    jr z,noSlice
    ; Read a fixed prefix using only the TI-OS address. Archive
    ; records need not have the same VAT name length.
    ld bc,9
    add hl,bc
    ex (sp),hl             ; save prefix, retrieve scratch
    ex de,hl
    push af
    push hl
    push ix
    ld bc,32
    rst $28
    .dw $5017
    pop ix
    ; Preserve the original OS stack bound. IX+7 is the high byte of
    ; a checked destination, in LCD ($93..$96) or the overlay ($A0..$BD).
    ld bc,mathSlot
    bit 5,(ix+7)
    jr nz,gotPrefix
    ld bc,lcd
gotPrefix:
    pop hl
    pop af
    pop de
    push af
    push hl
    push bc
    ld h,b
    ld l,c
    ld c,27
prefixNext:
    push de
    push hl
    ld b,6
prefixMatch:
    ld a,(de)
    cp (hl)
    jr nz,prefixFail
    inc de
    inc hl
    djnz prefixMatch
    pop de
    pop de
    pop de
    or a
    sbc hl,de
    pop de
    add hl,de
    ld c,(ix+0)
    ld b,(ix+1)
    add hl,bc
    pop af
    bit 7,h
    jr z,readSlice
    res 7,h
    set 6,h
    inc a
    jr readSlice
prefixFail:
    pop hl
    pop de
    inc hl
    dec c
    jr nz,prefixNext
    pop de
    pop hl
    pop af
    scf
    ret
noSlice:
    pop hl
    scf
    ret
readSlice:
    ld c,(ix+2)
    ld b,(ix+3)
    ld e,(ix+4)
    ld d,(ix+5)
    push de
    push bc
    ld e,(ix+6)
    ld d,(ix+7)
    push de
    rst $28
    .dw $5017
modSelected:
    pop hl
    pop bc
    push hl
    call checksum
    pop hl
    pop bc
    ex de,hl
    or a
    sbc hl,bc
    ex de,hl
    ret z
    scf
    ret

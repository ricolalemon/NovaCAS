; Command keys only, on the OS stack. Renders once before surrendering
; the framebuffer to the arithmetic engine. No fake progress percentage.
runCommand:
    push hl
    call ordinary
    ld (editCache),a
    ld (editGuide),a
    call fillLCD
    ld hl,titleWorking
    call drawTitle
    call editRows
    ld hl,cancelHint
    call viewEnd
    pop hl
    ei
    call invokeHL
    ld hl,(firsterr)
    ld a,h
    or l
    ret z
    ld de,msgStopped         ; OR L already reset carry
    sbc hl,de
    ret nz
    pop hl                   ; cancel the whole command and all retries
    ; Only checkStop creates msgStopped. Consume the initiating key
    ; once, after restoration on the OS stack. Do not re-enter GetKey.
    rst $28
    .dw $4018                ; _GetCSC
    cp $37
    jp z,exitNova
stopView:
    xor a
    ld (lines),a
    ld (scroll),a
    ld (special),a
    ld (editing),a
    ld (editCache),a
    ld (editGuide),a
    jp refresh
titleWorking: .db "  WORKING...",0
cancelHint:   .db "CLEAR STOP   MODE EXIT",0
msgStopped:   .db "STOPPED    INPUT KEPT",0

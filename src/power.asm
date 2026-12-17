; NVPOWER, separate TI-OS automatic power-down toggle for the monochrome
; TI-84 Plus. No hooks, polling, timers in RAM, or writes to the OS.
; Read back apdAble after the OS call, then report the actual state.
.org $9D93
.db $BB,$6D
    push ix
    push iy
    bit 2,(iy+8)
    jr z,powerSave
    rst $28
    .dw $4C84 ; DisableApd
    jr powerStatus
powerSave:
    rst $28
    .dw $4C87 ; EnableApd
    rst $28
    .dw $4C93 ; ApdSetup
powerStatus:
    rst $28
    .dw $4546 ; ClrScrnFull
    rst $28
    .dw $4558 ; HomeUp
    bit 2,(iy+8)
    ld hl,saveOff
    jr z,powerShow
    ld hl,saveOn
powerShow:
    rst $28
    .dw $450A ; PutS
    rst $28
    .dw $452E ; NewLine
    pop iy
    pop ix
    ret
saveOff: .db "AWAKE ON",0
saveOn:  .db "AWAKE OFF",0

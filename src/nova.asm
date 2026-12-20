; NovaCAS - Z80 standalone TI-84 Plus, monochrome.
#include "memory.inc"
#include "module.inc"
#include "nvconst.inc"
.org $9D93
.db $BB,$6D
    jp start
#include "math.inc"
#include "print.inc"
#include "engine.inc"
#include "loader.inc"
#include "read.inc"
; Standalone numerical overlays also borrow the idle polynomial parser
; and root routines. The loader and output primitives precede this point.
; Only the executing RAM copy is mutable. History cannot be read
; past its fixed length. The installed source remains byte-for-byte
; unchanged. We release this slot for GetKey and TI-OS releases it on MODE.
entryCache:
    .fill 72
fullSlot:
#include "parser.inc"
#include "roots.inc"
#include "functions.inc"
#include "approx.inc"
#include "algebra.inc"
mathSlot:
#include "lcd.inc"
#include "ui.inc"
#include "tasks.inc"
#include "entry.inc"
controlsEnd:
    ; Bound the editor separately from the largest overlay in each slot.
pFence = $B8BF
    .fill $BA18-$
sFence:
#include "tree.inc"
    .fill $BB28-$   ; keep VM globals and the 492-byte auxiliary window intact
; Expression rendering and calculus need neither input commands nor
; feedback UI. The loader restores this exact region before returning.
auxSlot:
#include "probe.inc"
#include "detailkey.inc"
#include "feedback.inc"
#include "pages.inc"
auxEnd:
    .fill 492-($-auxSlot)
qFence:
#include "factorroot.inc"
tNo:
    call tMissing
    jp problem
unknown = strPending+1

prgName: .db 6,"NOVACAS",0
modName: .db $15,"NVMATH",0,0
; A rejected zero set in the fast tree pass requests inversion.
tMissing:
    ld a,(nextBank)
    cp 21
    jr nz,tMissEnd
    ld hl,(catchpc)
    dec hl
    dec hl
    ld a,(hl)
    cp 'X'
    jr nz,tMissEnd
    ld a,19
    ld (nextBank),a
tMissEnd:
    ld hl,unknown
    ret
tPrintExt:
    cp 'a'
    jp c,put
    jp mathSlot+6
#if ($ & 1) == 0
.db 0
#endif
.dw 0
imageEnd:

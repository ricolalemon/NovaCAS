; Wait with TI-OS GetKey: allows screen capture and handles power management.
; TI-OS Asm( allocates the compiled image plus the marker word.
; Check the original allocation before each release and normal OS return.
asmSize = $89EC
entrySize = base+86
; Two free bytes separate the input terminator and the first result.
; Keep the user's APD choice at entry. Never keep a power-saving
; calculator awake merely because Nova is installed.
savedApd = base+158
apdProtect:
    ld a,(savedApd)
    or a
    ret nz
    rst $28
    .dw $4C84           ; DisableApd for GetKey
    res 3,(iy+8)        ; stop apdRunning outside GetKey
    ret
start:
    push ix
    push iy
    rst $28
    .dw $4570           ; _RunIndicOff
    ld hl,base
    call fillPage
    ld a,(iy+8)
    and 4
    ld (savedApd),a
    call apdProtect
    ld hl,(asmSize)
    ld (entrySize),hl
    jp nextExample
exitNova:
    call clearEntry
    ; The old exit cleared the LCD but left the NOVA image in
    ; plotSScreen. Clear the whole buffer, including the parked entry,
    ; and present it once. No wait for a key or for a USB request.
    call fillLCD
    call present
    call apdProtect
    set 0,(iy+3)        ; graphDraw, graphFlags (buffer was repurposed)
    res 2,(iy+2)        ; plotDisp, plotFlags: return to text
    res 4,(iy+9)        ; onInterrupt
    rst $28
    .dw $4558           ; _HomeUp
    rst $28
    .dw $456D           ; _RunIndicOn
    ; Only restore a length originally supplied by Asm( for this
    ; exact build. The wait routine restores it before resuming.
    ld hl,(entrySize)
    ld de,imageEnd-$9D93
    or a
    sbc hl,de
    jr nz,leaveLoader
    ld (asmSize),de
leaveLoader:
    pop iy
    pop ix
    ei
    ret
refresh:
    call view
    xor a
    ld (helpOpen),a
    jp beforeWait
waitKey:
    ei
    ; A MODE arriving during the last draw, menu load or result copy
    ; must not sit behind another GetKey call. Consume it via GetCSC.
    ld a,($843F)
    cp $37
    jr z,rawKey
    ; While composing a formula, give the physical keypad priority over
    ; repeated USB requests. Idle always returns to GetKey (USB and APD).
    ld a,(editCache)
    or a
    jr z,osWait
    ld b,28
keyBurst:
    ld a,($843F)        ; check OS scan mailbox before sleeping
    or a
    jr nz,rawKey
    halt
    djnz keyBurst
; TI-OS can abandon GetKey without returning here. Load a checked
; wait routine into the off-screen rows invalidated by the next edit.
; BC = 0 after a successful checksum. The descriptor is part of the
; resident program, never taken from a pointer in NVMATH.
waitScratch = lcd+204
osWait:
    call mathAddress
    jr c,exitNova
    ld de,waitRecord
    call checkedRecord
    jr c,exitNova
    ld de,waitScratch
    push de
    ld c,waitBytes
    ldir
    ret                 ; jump to waitScratch, no return into movable RAM
waitRecord:
    .dw waitOffset,waitBytes,waitCRC
rawKey:
    cp $36              ; leave modifiers to the cooked input handler
    jr z,osWait
    cp $30
    jr z,osWait
    rst $28
    .dw $4018           ; _GetCSC
    or a
    jr z,osWait
dispatch:
    ; A quit from either keyboard path outranks every menu and viewer.
    cp $37
    jp z,exitNova
    call unpark         ; LDIR preserves A, the key is still live
    ld c,a
    ld a,(helpOpen)
    cp 2
    jp nc,menuKey
    or a
    jp nz,helpKey
    ld a,c
    cp $29
    jp z,reusePage
    cp 5
    jp z,firstPage
    jr c,noMenu
    cp 9
    jp c,openMenu
noMenu:
    cp $39
    jp z,lastEntry
    cp $33
    jp z,helpScreen
    cp $20
    jp z,seriesKey
    cp $34
    jp z,detailsKey
    cp $27
    jr nz,notTools
    ld a,$80
    ld (base+76),a
    jp reusePage
notTools:
    cp $35
    jp z,guideExample
    cp $0f
    jp z,eraseAll
    cp $32
    jp z,probeZero
    cp $31
    jp z,scan
    cp $38
    jp z,backspace
    ld a,(editing)
    or a
    ld a,c
    jr z,editKey
    ; _GetKey BOL/EOL have been remapped to a signed displacement.
    ; -124 and +65 clamp even the longest 49-row numeric result.
    ld b,a
    cp $41
    jr nc,scrollBy
    cp 9
    jp z,backEdit
    cp 1
    ld b,1
    jr z,scrollBy
    cp 4
    ld b,-1
    jr z,scrollBy
    cp 2
    ld b,-7
    jr z,tryPage
    cp 3
    ld b,7
    jr nz,typing
tryPage:
    ; Preserve horizontal probes, series centers and algebra tabs.
    ; Only a long primary result assigns left/right to paging.
    ld a,(editing)
    dec a
    jr nz,probeSide
    ld a,(lines)
    cp 9
    jr nc,scrollBy
probeSide:
    ld a,c
    cp 2
    jp z,probeLess
    jp probeMore
scrollBy:
    ld a,(lines)
    sub 8
    jp c,beforeWait
    ld c,a
    ld hl,scroll
    ld a,(hl)
    add a,b
    jp p,scrollPositive
    xor a
scrollPositive:
    cp c
    jr c,scrollValid
    ld a,c
scrollValid:
    cp (hl)
    jp z,beforeWait
    ld (hl),a
    jp refresh
editKey:
    ; Restore the existing Home/End keys ($04 / $01) when editing.
    and $3f
    cp 9
    jp z,scan
    cp 2
    jp z,goLeft
    cp 3
    jp z,goRight
    cp 1
    jp z,goEnd
    cp 4
    jp z,goHome
typing:
    ld a,c              ; never use a masked unknown code as an index
    cp $30
    jp nc,beforeWait
    ld hl,keyChars
    ld b,0
    add hl,bc
    ld a,(hl)
    or a
    jp z,beforeWait
    push af
    call beginInput
    call ordinary
    pop af
    cp 16
    jr c,insertToken
    call insertChar
    jp refresh
insertToken:
    call tToken
insertWord:
    ld a,(length)
    ld b,a
    push hl
checkToken:
    ld a,(hl)
    or a
    jr z,tokenFits
    inc hl
    inc b
    ld a,b
    cp maxlen+1
    jr c,checkToken
    pop hl
    call fullInput
    jp refresh
tokenFits:
    pop hl
tokenNext:
    ld a,(hl)
    or a
    jp z,refresh
    push hl
    call insertChar
    pop hl
    inc hl
    jr tokenNext
beginInput:
    ld hl,(fresh)
    ld a,h
    or l
    ret z
resetInput:
    call keepEntry
    xor a
    ld (editGuide),a
    ld (editCache),a
    ld (length),a
    ld (input),a
    ld (cursor),a
ordinary:
    xor a
    ld (fresh),a
    ld (editing),a
    ld (firsterr),a
    ld (firsterr+1),a
    ret
eraseAll:
    call resetInput
    jp refresh
backEdit:
    call ordinary
    jp refresh
goLeft:
    ld hl,cursor
    ld a,(hl)
    or a
    jr z,backEdit
    dec (hl)
    jr backEdit
goRight:
    ld hl,cursor
    ld a,(length)
    cp (hl)
    jr z,backEdit
    inc (hl)
    jr backEdit
goEnd:
    ld a,(length)
    jr goAt
goHome:
    xor a
goAt:
    ld (cursor),a
    jr backEdit
backspace:
    ld hl,cursor
    ld a,(hl)
    or a
    jr z,backEdit
    dec (hl)
    ld e,a
    ld d,0
    ld hl,input
    add hl,de
    ld a,(length)
    sub e
    inc a
    ld c,a
    ld b,0
    ld d,h
    ld e,l
    dec de
    ldir
    ld hl,length
    dec (hl)
    jr backEdit
insertChar:
    ld b,a
    ld a,(length)
    cp maxlen
    jp nc,fullInput
    ld e,a
    ld d,0
    ld hl,input
    add hl,de
    ld d,h
    ld e,l
    inc de
    push bc
    ld c,a
    ld a,(cursor)
    ld b,a
    ld a,c
    sub b
    inc a
    ld c,a
    ld b,0
    lddr
    pop bc
    ld a,b
    ld (de),a
    ld hl,cursor
    inc (hl)
    inc hl
    inc (hl)
    ret

; Y= fills the sample visible under a command. The next key
; can be ENTER to evaluate, or an arrow to edit the sample.
guideExample:
    ld a,(editGuide)
    or a
    jr z,nextExample
    cp 255
    jp z,reloadTask
    ; exampleReady resets the editor once, preserving the last entry.
    ld hl,result+24+9
    jr exampleReady
nextExample:
    ld a,(example)
    ld c,a
    inc a
    cp numExamples
    jr nz,keepExample
    xor a
keepExample:
    ld (example),a
    ld hl,e0
    ld a,c
    or a
    jr z,exampleReady
    push af
    call demoAddress
    pop bc
    jr c,demoMissing
    ld d,b
    xor a
    ld bc,demoBytes
skipExample:
    cpir
    dec d
    jr nz,skipExample
exampleReady:
    call resetInput
    call copyExample
    ld a,1
    ld (fresh),a
    jp refresh
copyExample:
    ld de,input
    ld b,0
exampleCopy:
    ld a,(hl)
    ld (de),a
    or a
    jr z,exampleEnd
    inc b
    inc hl
    inc de
    jr exampleCopy
exampleEnd:
    ld c,b
    ld (cursor),bc
    ret

demoMissing:
    xor a
    ld (editing),a
    ld (editCache),a
    call modMissing
    jp refresh
scan:
    call finishGroups
    ld hl,analyze
    call runCommand
    jr z,showResults
    ld a,(errorpos)
    ld (cursor),a
    jp refresh
showResults:
    ld a,1
    ld (editing),a
    ld hl,0
    ld (point),hl
    jp refresh

; GetCSC codes $00..$38
keyChars:
    .db 0,0,0,0,0,0,0,0
    .db 0,0,"+-*/^",0
    .db 9,"-369)",3,"A"
    .db 10,".258(",2,":"
    .db 0,"0147","Y",1,0
    .db "X",0,"!",4,5,8,7,6
e0: .db "(X-1)(X+2)",0
fullInput:
    ld hl,msgFull
    ld (firsterr),hl
    ret
msgFull: .db "69 CHAR LIMIT",0

; GetKey -> physical GetCSC codes used by the editor
cooked:
    .db $01,3,$02,2,$03,4,$04,1,$05,9,$09,$0F,$0A,$38
    .db $2E,$33,$32,$2F,$3F,$37,$40,$37,$44,$31,$45,$37
    .db $48,$34,$49,$35,$5A,$32
    .db $80,$0A,$81,$0B,$82,$0C,$83,$0D,$84,$0E
    .db $85,$1D,$86,$15,$8C,$11,$8D,$19
    .db $8E,$21,$8F,$22,$90,$1A,$91,$12,$92,$23
    .db $93,$1B,$94,$13,$95,$24,$96,$1C,$97,$14
    .db $B1,$28,$B4,$28,$B6,$2E,$B7,$26,$B9,$1E
    .db $BB,$16,$BD,$2D,$BE,$2F,$BF,$2B,$C0,$2C,$C1,$2C
    .db $31,$20,$35,$17,$8B,$25,$9A,$17,$B2,$25
    .db $C6,$1F,$27,$27,$2D,$1F,$2C,$27,$8A,$2A
    .db $b5,$10,$98,$18,$c5,$29,$3e,5,$b8,6,$ba,7,$bc,8
    .db $0D,$39,$0E,$84,$0F,$41
keysCount = ($-cooked)/2

seriesKey:
    ld hl,0
seriesAt:
    ld (point),hl
    ld hl,series
    call runCommand
    jp nz,refresh
    ld a,4
    ld (editing),a
    jp refresh

; Menu and analytic function keys. The loader temporarily replaces
; this code and returns here only after restoring its RAM image.
menuPage = base+72
menuPress = base+73
menuOrig = base+74
firstPage:
    ld a,3
    jp showPage
menuKey:
    cp 5
    jp z,refresh
    ld b,a
    ld a,c
    cp $21
    jp z,refresh
    cp $0f
    jp z,refresh
    ld a,b
    cp 2
    jp z,menuRecall
    ld a,c
    cp 5
    ld a,b
    jr nc,menuAction
    ; Index by page and arrow parity. Up/left are even.
    add a,a
    bit 0,c
    jr z,menuFind
    inc a
menuFind:
    ld e,a
    ld d,0
    ld hl,menuArrows-6
    add hl,de
    ld a,(hl)
    jp showPage
menuArrows: .db 8,4,3,6,5,5,4,7,6,8,7,3,0,0,1,11,10,1
; Function shortcuts use exactly the same checked record as page 1.
openMenu:
    ld a,c
    sub 6
    ld c,a
    ld a,3
    jr selectFunction
menuAction:
    push af
    ld a,c
    ld hl,menuDigits
    ld bc,9
    cpir
    ld a,8
    jr z,digitFound
    pop af
    jp refresh
digitFound:
    sub c
    ld c,a
    pop af
selectFunction:
    push bc
    call actionAddress
    pop bc
    jp c,demoMissing
    inc c
selectNext:
    ld e,(hl)
    inc hl
    dec c
    jr z,selectHit
    add hl,de
    jr selectNext
selectHit:
    ld a,e
    or a
    jp z,refresh
    ld a,(helpOpen)
    cp 10
    jp nc,selectTask
    push hl
    call beginInput
    pop hl
    ld a,e
    cp 48
    jr c,selectFit
    sub 48
selectFit:
    dec a
    ld b,a
    ld a,(length)
    add a,b
    cp maxlen+1
    jr c,selectInsert
    ld a,5
    jp showPage
selectInsert:
    call ordinary
    ld a,e
    cp 48
    jp c,insertWord
    ld a,(cursor)
    or a
    jr nz,skipHint
    ld a,b
    ld (editGuide),a
    ld de,result
    ld bc,48
    ldir
    push hl
    ld c,a
    ldir
    pop hl
    jp insertWord
skipHint:
    ld de,48
    add hl,de
    jp insertWord
menuDigits: .db $22,$1a,$12,$23,$1b,$13,$24,$1c,$14
reusePage:
menuRecall:
    ld a,2
    ld (menuPage),a
    ld a,c
    ld (menuPress),a
    ld a,(special)
    ld (menuOrig),a
    xor a
    ld (editCache),a
    ld a,c
    cp $29
    ld a,40
    jr z,menuSlot
    ld hl,base+76
    bit 7,(hl)
    jr z,menuSlot
    ld a,nvId0
    bit 4,(hl)
    jr z,menuSlot
    inc a
menuSlot:
    ld (special),a
    call menuRun
    ld a,(menuOrig)
    ld (special),a
    ld hl,(firsterr)
    ld a,h
    or l
    jr z,menuReturn
    xor a
    ld (editing),a
    jp refresh
menuReturn:
    ld a,(menuPage)
    or a
    jp z,refresh
    cp 2
    jp nz,showPage
    ld (helpOpen),a
    call present
    jr beforeWait
menuRun:
    ld (oldsp),sp
    jp runMath

; On the answer screen, TRACE starts at X=0. Left/right sample any
; neighboring integer. Horner's rule obtains f and f' simultaneously.
probeZero:
    ld hl,0
    jr probeGo
probeLess:
    ld hl,(point)
    ld a,l
    cp $9d
    jp z,beforeWait
    dec hl
    jr probeGo
probeMore:
    ld hl,(point)
    ld a,l
    cp 99
    jp z,beforeWait
    inc hl
probeGo:
    ld a,(editing)
    cp 4
    jp z,seriesAt
    cp 3
    jr nz,probeSample
    ld a,(special)
    cp 61
    jr z,expandAt
probeSample:
    ld (point),hl
    ld hl,probe
    call runCommand
    jp nz,refresh
    ld a,2
    ld (editing),a
    jp refresh
probe:
    ld a,39
probeCommand:
    ld (special),a
    ld (oldsp),sp
    jp runMath

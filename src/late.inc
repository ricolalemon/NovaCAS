; A term exhausted direct rules and changes of variable. Return a
; complete primitive of that term to the same linearity stack.
lateEnter:
    ld a,(uMark)
    ld (tCount),a
    ld a,4
    ld (wRhs),a
    ld a,(uTerm)
    ld (uExpr),a
    xor a
    ld (uVar),a
    ret
lateSuccess:
    ld (pResult),a
    ld a,5
    ld (uState),a
    ld a,23
    jr lateNext
lateSeries:
    ld a,26
lateNext:
    ld (nextBank),a
    jp doneEngine

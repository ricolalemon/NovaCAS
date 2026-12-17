; Exchange the reduced scalar equation between the recognition and
; real-branch overlays. A,B = exponent slope and intercept; C,D = the
; slope and intercept of U. The W argument is Q*T*exp(S*T), with T
; either 1 or log(base). Handle 0 in lwBase denotes the former.
lwC = pSlots+2
lwLambda = pSlots+4
lwFactor = pSlots+5
lwTarget = pSlots+6
lwU = pSlots+7
lwV = pSlots+8
lwArg = pSlots+9
lwSelf = pSlots+10
lwBase = pSlots+11
lwMult = pSlots+12
lwMode = pSlots+13
lwValue = pSlots+14
lwPath = pSlots+15
lwQ = pSlots+16
lwR = pSlots+17
lwS = pSlots+18
lwT = pSlots+19
lwSpecial = pSlots+20
lwNegative = pSlots+21
lwResume:
    call newline
    ld a,(tMark)
    ld (tCount),a
    ld a,'D'
    call tag
    ld hl,tDerivative
    call card
    ld a,4
    ld (base+62),a
    ld a,23
    ld (nextBank),a
    jp doneEngine

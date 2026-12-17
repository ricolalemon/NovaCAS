; Build a triangular system for an exact local primitive. Each DAG node
; gets a sequence of Taylor coefficients at the same regular centre A.
; FN is the coefficient of T^N of the integrand, T = X-A. No derivative
; of the unknown function, limit, quadrature, or unevaluated integral.
#include "shared.inc"
#include "change.inc"
#include "odstate.inc"
.org mathSlot
    jp jMain
    jp tNo
    jp pExtra
jMap = lcd+288
jNext = base+40
jSeq = base+41
jNum = base+45
jArg = base+47
jMain:
    ld (oldsp),sp
    ld sp,stacktop
    call dfRequested
    jp z,dfUnsupported
    ld a,(special)
    cp oiRestoreBank
    jr z,jRestored
    ld a,8
    ld (special),a
    ld a,(uState)
    cp 6
    jp z,pAnswer
    ld a,8
    ld (oiCaller),a
    ld a,oiExpandBank
    ld (nextBank),a
    jp doneEngine
jRestored:
    ld a,(oiCaller)
    ld (special),a
    cp 42
    jr nz,jSeries
    ld hl,unknown
    call puts
    call newline
    jp doneEngine
jSeries:
    ld hl,jProgram
    call card
    jp doneEngine
jProgram:
    ld a,(tMark)
    ld (tCount),a
    call jChain
    xor a
    ld (jNext),a
    ld hl,jMap
    ld de,jMap+1
    ld bc,95
    ld (hl),a
    ldir
    ld a,'X'
    ld (jMap+4),a
    ld hl,jTitle
    call puts
    call newline
    ld hl,jHeader
    call puts
    call newline
    ld hl,jStart
    call puts
    call newline
    ld a,(tRoot)
    call jBuild
    cp 'F'
    jp nz,tNo
    ld a,(lines)
    cp 25
    jp nc,tNo
    ret
jTitle: .db "C+SUM(N=0..INF,FN*T^(N+1)/(N+1))",0
jHeader: .db "LOCAL T=X-A,N>=1,J=N-K",0
jStart: .db "X0=A,X1=1,XN=0(N>1)",0
jArray:
    ld l,a
    ld h,0
    ld de,jMap
    add hl,de
    ret
jName:
    ld hl,jNext
    ld a,(hl)
    inc (hl)
    ld e,a
    ld d,0
    ld hl,jLetters
    add hl,de
    ld a,(hl)
    or a
    jp z,tNo
    ret
jLetters: .db "FGBDEHMPQRUVWZOLS",0

; Expand the elementary operations that are quotients or exponentials.
; Negative integral exponents keep both real sides of zero.
jBuild:
    call tSafe
    push af
    call jArray
    ld a,(hl)
    or a
    jr z,jNew
    pop hl
    ret
jNew:
    pop af
    push af
    call tGet
    cp 3
    ld hl,jTan
    jr z,jExpand
    cp 7
    ld hl,jInv
    jr z,jExpand
    cp '^'
    jr nz,jDirect
    push bc
    ld a,c
    call tGet
    jr z,jInteger
    cp '-'
    jr nz,jVariable
    inc b
    dec b
    jr nz,jVariable
    push bc
    ld a,c
    call tGet
    pop bc
    jr nz,jVariable
    pop de
    ld b,d
    ld hl,jNegative
    jr jExpand
jVariable:
    pop bc
    ld hl,jExponential
jExpand:
    call tRun
    call jBuild
    pop bc
    push af
    ld a,b
    call jArray
    pop af
    ld (hl),a
    ret
jInteger:
    pop bc
    ld a,'^'
jDirect:
    pop de
    push af
    push bc
    push de
    call jName
    pop de
    ld c,a
    ld a,d
    call jArray
    ld (hl),c
    ld d,c
    pop bc
    pop af
    push de
    or a
    jr nz,jOperator
    ld (jNum),bc
    ld hl,jLiteral
    jr jRecord
jOperator:
    push af
    push bc
    ld a,b
    call jBuild
    pop bc
    ld d,a
    ld a,b
    ld (jArg),a
    ld b,d
    pop af
    cp '^'
    jr z,jIndex
    cp 9
    jr c,jUnary
    push af
    push bc
    ld a,c
    call jBuild
    pop bc
    ld c,a
    pop af
    jr jLookup
jIndex:
    push bc
    ld a,c
    call tGet
    ld (jNum),bc
    pop bc
    ld a,'^'
    jr jLookup
jUnary:
    cp 3
    jr nc,jLookup
    ; Both members of the trig pair are computed together.
    push af
    push bc
    xor 3
    ld d,a
    ld a,(jArg)
    ld b,a
    ld c,0
    ld a,d
    call tIntern
    push af
    call jName
    ld (jSeq+3),a
    pop bc
    ld c,a
    ld a,b
    call jArray
    ld (hl),c
    pop bc
    pop af
jLookup:
    ld hl,jRules
    ld d,a
jSearch:
    ld a,(hl)
    inc hl
    or a
    jp z,tNo
    cp d
    jr z,jRecord
    inc hl
    inc hl
    jr jSearch
jRecord:
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    pop de
    ld a,d
    ld (jSeq),a
    ld a,b
    ld (jSeq+1),a
    ld a,c
    ld (jSeq+2),a
    ld a,(lines)
    cp 24
    jp nc,tNo
    ld a,(col)
    or a
    jr z,jPrint
    ld a,';'
    call put
jPrint:
    ld a,(hl)
    inc hl
    or a
    jr z,jReturn
    cp '#'
    jr z,jInt
    cp 'a'
    jr c,jPut
    sub 'a'
    ld e,a
    ld d,0
    push hl
    ld hl,jSeq
    add hl,de
    ld a,(hl)
    pop hl
jPut:
    call put
    jr jPrint
jInt:
    push hl
    ld hl,(jNum)
    call number
    pop hl
    jr jPrint
jReturn:
    ld a,(jSeq)
    ret
jTan: .db "u",1,"u",2,"/",0
jInv: .db "lu/",0
jNegative: .db "luv^/",0
jExponential: .db "vu",4,"*",5,0
jLiteral: .dw jConst
jRules:
    .db '+'
    .dw jAdd
    .db '-'
    .dw jSub
    .db '*'
    .dw jProduct
    .db '/'
    .dw jDivide
    .db '^'
    .dw jPower
    .db 1
    .dw jSin
    .db 2
    .dw jCos
    .db 4
    .dw jLn
    .db 5
    .dw jExp
    .db 6
    .dw jSqrt
    .db 0
; The recurrence for a=b^m follows from b a'=m a b'. All operands
; must be analytic at A, and all divisors in the displayed rules nonzero.
jConst: .db "a0=#,aN=0",0
jAdd: .db "a0=b0+c0,aN=bN+cN",0
jSub: .db "a0=b0-c0,aN=bN-cN",0
jProduct: .db "a0=b0*c0,aN=SUM(K=0..N,bK*cJ)",0
jDivide: .db "a0=b0/c0,aN=(bN-SUM(K=1..N,cK*aJ))/c0",0
jPower: .db "a0=b0^#,aN=SUM(K=1..N,((#+1)*K-N)*bK*aJ)/(N*b0)",0
jSin: .db "a0=SIN(b0),d0=COS(b0),aN=SUM(K=1..N,K*bK*dJ)/N,dN=-SUM(K=1..N,K*bK*aJ)/N",0
jCos: .db "a0=COS(b0),d0=SIN(b0),aN=-SUM(K=1..N,K*bK*dJ)/N,dN=SUM(K=1..N,K*bK*aJ)/N",0
jLn: .db "a0=LN(b0),aN=(N*bN-SUM(K=1..N-1,K*aK*bJ))/(N*b0)",0
jExp: .db "a0=EXP(b0),aN=SUM(K=1..N,K*bK*aJ)/N",0
jSqrt: .db "a0=SQRT(b0),aN=(bN-SUM(K=1..N-1,aK*aJ))/(2*a0)",0

pAnswer:
    ld a,8
    ld (special),a
    ld hl,pShow
    call protect
    jr c,pLong
    call newline
    jp doneEngine
pLong:
    ld a,(uSum)
    call cbCompact
    jp doneEngine
pShow:
    ld a,(uSum)
    or a
    jr z,pConstant
    call tOutput
    call plusSign
pConstant:
    ld a,'C'
    jp put

#include "extrafmt.inc"
jChain:
    ld de,jMap+20
    ld a,(tRoot)
jLink:
    cp 4
    jr z,jChainEnd
    push de
    call tGet
    pop de
    cp 1
    ld c,'S'
    jr z,jLinkOK
    cp 2
    ret nz
    ld c,'C'
jLinkOK:
    dec de
    ld a,c
    ld (de),a
    ld a,b
    jr jLink
jChainEnd:
    ld hl,jMap+20
    ld (hl),0
    or a
    sbc hl,de
    ld a,l
    cp 2
    ret c
    cp 10
    ret nc
    add a,'0'
    ld (jDepth),a
    pop hl
    push de
    ld hl,jChainI
    call jFormatDepth
    ld hl,jChainX
    call puts
    call newline
    ld hl,jChainW
    call puts
    pop hl
    call puts
    ld hl,jChainSetup
    call puts
    call newline
    ld hl,jChainRange
    call jFormatDepth
    call newline
    ld hl,jChainRules
jChainLoop:
    call puts
    inc hl
    ld a,(hl)
    or a
    jr z,jChainDone
    call newline
    jr jChainLoop
jChainDone:
    ld a,(lines)
    cp 25
    jp nc,tNo
    ret
jDepth = base+48
jFormatDepth:
    call puts
    ld a,(jDepth)
    jp put
jChainI: .db "C+SUM(N=0..INF,U[",0
jChainX: .db ",N]*X^(N+1)/(N+1))",0
jChainW: .db "W=",0
jChainSetup: .db " INNER FIRST",0
jChainRange: .db "U[0,1]=1 REST 0 L=1..",0
jChainRules: .db " B=U[L-1],N>=1,J=N-K",0
    .db "S0=SIN(B0),C0=COS(B0)",0
    .db "SN=SUM(K=1..N,K*BK*CJ)/N",0
    .db "CN=-SUM(K=1..N,K*BK*SJ)/N",0
    .db "U[L]=S IF W[L]=S ELSE C",0,0

; L^M, M=aL. Expansion in M log L integrated by parts n times.
#include "definite.inc"
#include "dfrequest.inc"

#define CB_PRIMITIVE 1
#include "shortform.inc"

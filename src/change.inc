; Shared state carried across the checked integration and substitution
; overlays. The original expression DAG and tMark remain immutable.
uVar = base+44
uInner = base+45
uInnerKind = base+46
uNext = base+47
uAttempts = base+48
uCalls = base+49
uNum = base+50
uDen = base+51
uScaleN = base+52
uScaleD = base+53
uExpr = base+54
uIndex = base+55
uSign = base+56
uTerm = base+57
uMark = base+58
uSum = base+59
uStack = base+60
uMinus = base+61
uState = base+62
uMax = base+63
uPending = lcd+384
uFactors = lcd+288
; The extended pass reuses the factor map only between trials.
pMark = base+65
pResult = base+66
pUsed = base+67
uCopies = base+68

uLate = base+75
; After single-variable parsing we can reuse varFlags and precision.
; uExpose must not hide an original trigonometric power from later rules.
uOriginal = base+84
uOrigMark = base+85

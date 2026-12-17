; Constant-coefficient differential operator over Q. Preserve the three
; exact coefficients, optional initial data and the slice of the forcing
; across overlays. The old homogeneous solver receives a cleared multiple.
odReadBank = 105
odAlgebraBank = 106
odSolveBank = 107
odHomBank = 108
odA = base+32
odB = odA+4
odC = odB+4
odU = odC+4
odV = odU+4
odIV = odV+4
; Explicit :: point data. No overlap with the signed arithmetic
; temporaries in bytes 55..58. The end point is stored after parsing
; the last expression, once wRhs and xpExtended have been released.
odPointBank = 113
odStyle = base+53
obSimple = base+54
odStart = base+60
odEnd = base+65
odN = base+64
odTerm = 17
odCap = 34
odDegree = 24
; After the usual primitive rules fail, use L=D and the unmodified
; input DAG. A miss resumes the original local series or diagnostic.
oiExpandBank = 109
oiRestoreBank = 110
oiCaller = base+70
; The reduced polynomial and shifted coefficients survive the bank
; switch. Stack scratch and overlay code are never used for this table.
odSumBank = 111
osTable = lcd
osRoot = lcd+220
osL0 = lcd+228
osL1 = lcd+236
osL2 = lcd+244
osRes = lcd+320
osMax = lcd+321
osDouble = lcd+327
owMode = lcd+336

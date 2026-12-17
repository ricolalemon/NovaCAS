; Dense Q[X], little-endian powers 0..15. A coefficient is one
; signed word over one positive word. A zero coefficient is 0/1.
rpCount = 16
rpSize = 64
#ifdef RI_ENABLED
rpN = rrWork
rpD = rrWork+64
rpQ = rrWork+128
rpR = rrWork+192
rpG = rrWork+256
rpH = rrWork+320
rpM = rrWork+384
rpA = qFence-128
rpB = qFence-64
#else
rpN = result
rpD = result+64
rpA = result+128
rpB = result+192
rpQ = result+256
rpR = result+320
rpG = result+384
rpH = result+448
rpM = result+512
#endif
rpLeft = lcd+300
rpRight = lcd+302
rpOut = lcd+304
rpI = lcd+306
rpJ = lcd+307
rpTop = lcd+308
rpMax = lcd+309
rpShift = lcd+310
rpSign = lcd+311
rpTwice = lcd+312
rpBase = lcd+314
rpValue = lcd+316
rpArg = lcd+320
rpDest = lcd+324
rpArgD = lcd+326
rpQuoD = lcd+328
rpParseBank = 77
rpApartBank = 79
rpDisplayBank = 80
rpCmdPart = 2
rpCmdGcd = 3
rpCmdLcm = 4
rpCmdDiv = 5
rpFlag = base+49
rpMaxDeg = base+50

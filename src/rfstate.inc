; A residue record has a four-byte pole, a one-byte order, and a
; four-byte coefficient. Keep even zero residues for domain checks.
rfEntry = 9
#ifdef RI_ENABLED
rfList = rrWork+448
rfCount = rrWork+610
rfLeading = rfCount+1
rfDenDegree = rfCount+5
rfNumDegree = rfCount+6
rfIncomplete = rfCount+7
rfZero = rfCount+8
#else
rfList = lcd
rfCount = base+45
rfLeading = base+46
rfDenDegree = base+50
rfNumDegree = base+51
rfIncomplete = base+52
rfZero = base+53
#endif
rfRoot = lcd+340
rfDegree = lcd+344
rfMultiplicity = lcd+345
rfSign = lcd+346
rfCurrent = lcd+347
rfTop = lcd+349
rfBottom = lcd+351
rfX = lcd+353
rfY = lcd+355
rfBudget = lcd+357
rfConst = lcd+359
rfLeadingN = lcd+363
rfSave = lcd+367
rfQuot = lcd+371
rfAt = lcd+373
rfI = lcd+375
rfPre = lcd+377
rfLimit = lcd+381
rfSequenceBank = 81

rfQuadratics = base+54
rfSplitBank = 89

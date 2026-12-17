; Binary floating-point arithmetic is local to NovaCAS. A value is
; sign * (mantissa / 2^47) * 2^(biased_exponent-128). The low six
; bytes hold the mantissa in little-endian order. Exponent zero is
; reserved for zero. The last byte is 0 or $80.
fpAG = lcd+290
fpA = fpAG+1
fpAE = fpA+6
fpAS = fpA+7
fpBG = fpA+8
fpB = fpBG+1
fpBE = fpB+6
fpBS = fpB+7
fpR = fpB+8
fpE = fpR+6
fpT = fpE+2
fpScratch = fpT+8
fpStack = result+136

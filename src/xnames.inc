; Tag names shared by the catalogue, tree reader and printer.
; The elementary entries use the same tags as ordinary tOutput.
xTokens:
    .db 'b',"ASIN(",0,$80,"ACOS(",0,'a',"ATAN(",0
    .db $81,"ABS(",0,'x',"W(",0,'l',"ERF(",0
    .db $82,"SINH(",0,$83,"COSH(",0,$84,"TANH(",0
    .db $85,"ASINH(",0,$86,"ACOSH(",0,$87,"ATANH(",0
    .db 'm',"ERFI(",0,'c',"EI(",0,'d',"SI(",0
    .db 'e',"CI(",0,'o',"FRESNELS(",0,'p',"FRESNELC(",0
    .db 'n',"PI",0,'u',"SIGN(",0,'t',"CL2(",0,'w',"LI2(",0
    .db 'i',"I",0,$88,"RE(",0,$89,"IM(",0,$8a,"CONJ(",0
    .db 0
xSkip:
    ld a,(hl)
    inc hl
    or a
    jr nz,xSkip
    ret

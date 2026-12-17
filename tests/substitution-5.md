# Substitution in 4.0 and 5.0

| Input | 4.0 | 5.0 |
| --- | --- | --- |
| `(-SIN(X))*COS(COS(X))` | `SIN(COS(X))+C` | `SIN(COS(X))+C` |
| `(-SIN(X))*EXP(COS(X))` | `EXP(COS(X))+C` | `EXP(COS(X))+C` |
| `(-SIN(X))*LN(COS(X))` | `COS(X)*(LN(COS(X))-1)+C` | `COS(X)*(LN(COS(X))-1)+C` |
| `(-SIN(X))*SIN(COS(X))` | `-COS(COS(X))+C` | `-COS(COS(X))+C` |
| `(-SIN(X))*SQRT(COS(X))` | unsolved | `2*(SQRT(COS(X))^3/3)+C` |
| `(-SIN(X))*TAN(COS(X))` | unsolved | `-LN(ABS(COS(COS(X))))+C` |
| `(1/X)*COS(LN(X))` | `SIN(LN(X))+C` | `SIN(LN(X))+C` |
| `(1/X)*EXP(LN(X))` | `EXP(LN(X))+C` | `EXP(LN(X))+C` |
| `(1/X)*LN(LN(X))` | `LN(X)*(LN(LN(X))-1)+C` | `LN(X)*(LN(LN(X))-1)+C` |
| `(1/X)*SIN(LN(X))` | `-COS(LN(X))+C` | `-COS(LN(X))+C` |
| `(1/X)*SQRT(LN(X))` | unsolved | `2*(SQRT(LN(X))^3/3)+C` |
| `(1/X)*TAN(LN(X))` | unsolved | `-LN(ABS(COS(LN(X))))+C` |
| `(2*X+1)*COS(X^2+X)` | `SIN(X^2+X)+C` | `SIN(X^2+X)+C` |
| `(2*X+1)*EXP(X^2+X)` | `EXP(X^2+X)+C` | `EXP(X^2+X)+C` |
| `(2*X+1)*LN(X^2+X)` | `(X^2+X)*(LN(X^2+X)-1)+C` | `(X^2+X)*(LN(X^2+X)-1)+C` |
| `(2*X+1)*SIN(X^2+X)` | `-COS(X^2+X)+C` | `-COS(X^2+X)+C` |
| `(2*X+1)*SQRT(X^2+X)` | unsolved | `2*(SQRT(X^2+X)^3/3)+C` |
| `(2*X+1)*TAN(X^2+X)` | unsolved | `-LN(ABS(COS(X^2+X)))+C` |
| `(COS(LN(X))/X)*COS(SIN(LN(X)))` | unsolved | `SIN(SIN(LN(X)))+C` |
| `(COS(LN(X))/X)*EXP(SIN(LN(X)))` | unsolved | `EXP(SIN(LN(X)))+C` |
| `(COS(LN(X))/X)*LN(SIN(LN(X)))` | unsolved | `(LN(SIN(LN(X)))-1)*SIN(LN(X))+C` |
| `(COS(LN(X))/X)*SIN(SIN(LN(X)))` | unsolved | `-COS(SIN(LN(X)))+C` |
| `(COS(LN(X))/X)*SQRT(SIN(LN(X)))` | unsolved | `2*(SQRT(SIN(LN(X)))^3/3)+C` |
| `(COS(LN(X))/X)*TAN(SIN(LN(X)))` | unsolved | `-LN(ABS(COS(SIN(LN(X)))))+C` |
| `(COS(X))*COS(SIN(X))` | `SIN(SIN(X))+C` | `SIN(SIN(X))+C` |
| `(COS(X))*EXP(SIN(X))` | unsolved | `EXP(SIN(X))+C` |
| `(COS(X))*LN(SIN(X))` | `SIN(X)*(LN(SIN(X))-1)+C` | `SIN(X)*(LN(SIN(X))-1)+C` |
| `(COS(X))*SIN(SIN(X))` | `-COS(SIN(X))+C` | `-COS(SIN(X))+C` |
| `(COS(X))*SQRT(SIN(X))` | unsolved | `2*(SQRT(SIN(X))^3/3)+C` |
| `(COS(X))*TAN(SIN(X))` | unsolved | `-LN(ABS(COS(SIN(X))))+C` |
| `(EXP(X))*COS(EXP(X))` | unsolved | `SIN(EXP(X))+C` |
| `(EXP(X))*EXP(EXP(X))` | `EXP(EXP(X))+C` | `EXP(EXP(X))+C` |
| `(EXP(X))*LN(EXP(X))` | `(X-1)*EXP(X)+C` | `(X-1)*EXP(X)+C` |
| `(EXP(X))*SIN(EXP(X))` | unsolved | `-COS(EXP(X))+C` |
| `(EXP(X))*SQRT(EXP(X))` | unsolved | `2*(SQRT(EXP(X))^3/3)+C` |
| `(EXP(X))*TAN(EXP(X))` | unsolved | `-LN(ABS(COS(EXP(X))))+C` |
| `1/(X*SQRT(1-LN(X)^2))` | unsolved | `ASIN(LN(X))+C` |
| `2*X/SQRT(1-X^4)` | unsolved | `ASIN(X^2)+C` |
| `COS((1*X+0))/(1+SIN((1*X+0))^2)` | unsolved | `ATAN(SIN(X))+C` |
| `COS((2*X+1))/(1+SIN((2*X+1))^2)` | unsolved | `ATAN(SIN(2*X+1))/2+C` |
| `COS((3*X+2))/(1+SIN((3*X+2))^2)` | unsolved | `ATAN(SIN(3*X+2))/3+C` |
| `COS((4*X+3))/(1+SIN((4*X+3))^2)` | unsolved | `ATAN(SIN(4*X+3))/4+C` |
| `COS(1*LN((1*X+0))+1)` | unsolved | `X*(COS(LN(X)+1)+SIN(LN(X)+1))/2+C` |
| `COS(1*LN((1*X+0))+1)/(1*X+0)` | unsolved | `SIN(LN(X)+1)+C` |
| `COS(1*LN((2*X+1))+1)` | unsolved | `(2*X+1)*(COS(LN(2*X+1)+1)+SIN(LN(2*X+1)+1))/2/2+C` |
| `COS(1*LN((2*X+1))+1)/(2*X+1)` | unsolved | `SIN(LN(2*X+1)+1)/2+C` |
| `COS(1*LN((3*X+2))+1)` | unsolved | `(3*X+2)*(COS(LN(3*X+2)+1)+SIN(LN(3*X+2)+1))/2/3+C` |
| `COS(1*LN((3*X+2))+1)/(3*X+2)` | unsolved | `SIN(LN(3*X+2)+1)/3+C` |
| `COS(1*LN((4*X+3))+1)` | unsolved | `(4*X+3)*(COS(LN(4*X+3)+1)+SIN(LN(4*X+3)+1))/2/4+C` |
| `COS(1*LN((4*X+3))+1)/(4*X+3)` | unsolved | `SIN(LN(4*X+3)+1)/4+C` |
| `COS(1*SQRT((1*X+0))+1)` | unsolved | `2*(SQRT(X)*SIN(SQRT(X)+1)-(-COS(SQRT(X)+1)))+C` |
| `COS(1*SQRT((2*X+1))+1)` | unsolved | `SQRT(2*X+1)*SIN(SQRT(2*X+1)+1)-(-COS(SQRT(2*X+1)+1))+C` |
| `COS(1*SQRT((3*X+2))+1)` | unsolved | `2*(SQRT(3*X+2)*SIN(SQRT(3*X+2)+1)-(-COS(SQRT(3*X+2)+1)))/3+C` |
| `COS(1*SQRT((4*X+3))+1)` | unsolved | `(SQRT(4*X+3)*SIN(SQRT(4*X+3)+1)-(-COS(SQRT(4*X+3)+1)))/2+C` |
| `COS(1*X^2+0)*X^1` | unsolved | `SIN(X^2)/2+C` |
| `COS(1*X^3+0)*X^2` | unsolved | `SIN(X^3)/3+C` |
| `COS(1*X^4+0)*X^3` | unsolved | `SIN(X^4)/4+C` |
| `COS(1*X^5+0)*X^4` | unsolved | `SIN(X^5)/5+C` |
| `COS(2*LN((1*X+0))+1)` | unsolved | `X*(COS(2*LN(X)+1)+2*SIN(2*LN(X)+1))/5+C` |
| `COS(2*LN((1*X+0))+1)/(1*X+0)` | unsolved | `SIN(2*LN(X)+1)/2+C` |
| `COS(2*LN((2*X+1))+1)` | unsolved | `(2*X+1)*(COS(2*LN(2*X+1)+1)+2*SIN(2*LN(2*X+1)+1))/5/2+C` |
| `COS(2*LN((2*X+1))+1)/(2*X+1)` | unsolved | `SIN(2*LN(2*X+1)+1)/2^2+C` |
| `COS(2*LN((3*X+2))+1)` | unsolved | `(3*X+2)*(COS(2*LN(3*X+2)+1)+2*SIN(2*LN(3*X+2)+1))/5/3+C` |
| `COS(2*LN((3*X+2))+1)/(3*X+2)` | unsolved | `SIN(2*LN(3*X+2)+1)/6+C` |
| `COS(2*LN((4*X+3))+1)` | unsolved | `(4*X+3)*(COS(2*LN(4*X+3)+1)+2*SIN(2*LN(4*X+3)+1))/5/4+C` |
| `COS(2*LN((4*X+3))+1)/(4*X+3)` | unsolved | `SIN(2*LN(4*X+3)+1)/8+C` |
| `COS(2*SQRT((1*X+0))+1)` | unsolved | `(2*SQRT(X)*SIN(2*SQRT(X)+1)-(-COS(2*SQRT(X)+1)))/2+C` |
| `COS(2*SQRT((2*X+1))+1)` | unsolved | `(2*SQRT(2*X+1)*SIN(2*SQRT(2*X+1)+1)-(-COS(2*SQRT(2*X+1)+1)))/2^2+C` |
| `COS(2*SQRT((3*X+2))+1)` | unsolved | `(2*SQRT(3*X+2)*SIN(2*SQRT(3*X+2)+1)-(-COS(2*SQRT(3*X+2)+1)))/6+C` |
| `COS(2*SQRT((4*X+3))+1)` | unsolved | `(2*SQRT(4*X+3)*SIN(2*SQRT(4*X+3)+1)-(-COS(2*SQRT(4*X+3)+1)))/8+C` |
| `COS(2*X^2+1)*X^1` | unsolved | `SIN(2*X^2+1)/2^2+C` |
| `COS(2*X^3+1)*X^2` | unsolved | `SIN(2*X^3+1)/6+C` |
| `COS(2*X^4+1)*X^3` | unsolved | `SIN(2*X^4+1)/8+C` |
| `COS(2*X^5+1)*X^4` | unsolved | `SIN(2*X^5+1)/10+C` |
| `COS(3*LN((1*X+0))+1)` | unsolved | `X*(COS(3*LN(X)+1)+3*SIN(3*LN(X)+1))/10+C` |
| `COS(3*LN((1*X+0))+1)/(1*X+0)` | unsolved | `SIN(3*LN(X)+1)/3+C` |
| `COS(3*LN((2*X+1))+1)` | unsolved | `(2*X+1)*(COS(3*LN(2*X+1)+1)+3*SIN(3*LN(2*X+1)+1))/10/2+C` |
| `COS(3*LN((2*X+1))+1)/(2*X+1)` | unsolved | `SIN(3*LN(2*X+1)+1)/6+C` |
| `COS(3*LN((3*X+2))+1)` | unsolved | `(3*X+2)*(COS(3*LN(3*X+2)+1)+3*SIN(3*LN(3*X+2)+1))/10/3+C` |
| `COS(3*LN((3*X+2))+1)/(3*X+2)` | unsolved | `SIN(3*LN(3*X+2)+1)/3^2+C` |
| `COS(3*LN((4*X+3))+1)` | unsolved | `(4*X+3)*(COS(3*LN(4*X+3)+1)+3*SIN(3*LN(4*X+3)+1))/10/4+C` |
| `COS(3*LN((4*X+3))+1)/(4*X+3)` | unsolved | `SIN(3*LN(4*X+3)+1)/12+C` |
| `COS(3*SQRT((1*X+0))+1)` | unsolved | `2*((SQRT(X)*SIN(3*SQRT(X)+1)-(-COS(3*SQRT(X)+1))/3)/3)+C` |
| `COS(3*SQRT((2*X+1))+1)` | unsolved | `(SQRT(2*X+1)*SIN(3*SQRT(2*X+1)+1)-(-COS(3*SQRT(2*X+1)+1))/3)/3+C` |
| `COS(3*SQRT((3*X+2))+1)` | unsolved | `2*((SQRT(3*X+2)*SIN(3*SQRT(3*X+2)+1)-(-COS(3*SQRT(3*X+2)+1))/3)/3)/3+C` |
| `COS(3*SQRT((4*X+3))+1)` | unsolved | `(SQRT(4*X+3)*SIN(3*SQRT(4*X+3)+1)-(-COS(3*SQRT(4*X+3)+1))/3)/3/2+C` |
| `COS(3*X^2+2)*X^1` | unsolved | `SIN(3*X^2+2)/6+C` |
| `COS(3*X^3+2)*X^2` | unsolved | `SIN(3*X^3+2)/3^2+C` |
| `COS(3*X^4+2)*X^3` | unsolved | `SIN(3*X^4+2)/12+C` |
| `COS(3*X^5+2)*X^4` | unsolved | `SIN(3*X^5+2)/15+C` |
| `COS(4*X^2+3)*X^1` | unsolved | `SIN(4*X^2+3)/8+C` |
| `COS(4*X^3+3)*X^2` | unsolved | `SIN(4*X^3+3)/12+C` |
| `COS(4*X^4+3)*X^3` | unsolved | `SIN(4*X^4+3)/4^2+C` |
| `COS(4*X^5+3)*X^4` | unsolved | `SIN(4*X^5+3)/20+C` |
| `COS(COS(X))*(-SIN(X))` | `SIN(COS(X))+C` | `SIN(COS(X))+C` |
| `COS(EXP(X))*(EXP(X))` | unsolved | `SIN(EXP(X))+C` |
| `COS(LN(X))` | unsolved | `X*(COS(LN(X))+SIN(LN(X)))/2+C` |
| `COS(LN(X))*(1/X)` | `SIN(LN(X))+C` | `SIN(LN(X))+C` |
| `COS(SIN(LN(X)))*(COS(LN(X))/X)` | unsolved | `SIN(SIN(LN(X)))+C` |
| `COS(SIN(X))*(COS(X))` | unsolved | `SIN(SIN(X))+C` |
| `COS(X)/SQRT(1-SIN(X)^2)` | unsolved | `ASIN(SIN(X))+C` |
| `COS(X^2+X)*(2*X+1)` | `SIN(X^2+X)+C` | `SIN(X^2+X)+C` |
| `EXP(1*LN(X)+0)` | unsolved | `X*X/2+C` |
| `EXP(1*X^2+0)*X^1` | unsolved | `EXP(X^2)/2+C` |
| `EXP(1*X^3+0)*X^2` | unsolved | `EXP(X^3)/3+C` |
| `EXP(1*X^4+0)*X^3` | unsolved | `EXP(X^4)/4+C` |
| `EXP(1*X^5+0)*X^4` | unsolved | `EXP(X^5)/5+C` |
| `EXP(2*LN(X)+1)` | unsolved | `X*EXP(2*LN(X)+1)/3+C` |
| `EXP(2*X)*EXP(-2*X)` | unsolved | `EXP(2*X)*EXP((-2)*X)*X+C` |
| `EXP(2*X^2+1)*X^1` | unsolved | `EXP(2*X^2+1)/2^2+C` |
| `EXP(2*X^3+1)*X^2` | unsolved | `EXP(2*X^3+1)/6+C` |
| `EXP(2*X^4+1)*X^3` | unsolved | `EXP(2*X^4+1)/8+C` |
| `EXP(2*X^5+1)*X^4` | unsolved | `EXP(2*X^5+1)/10+C` |
| `EXP(3*LN(X)+2)` | unsolved | `X*EXP(3*LN(X)+2)/4+C` |
| `EXP(3*X^2+2)*X^1` | unsolved | `EXP(3*X^2+2)/6+C` |
| `EXP(3*X^3+2)*X^2` | unsolved | `EXP(3*X^3+2)/3^2+C` |
| `EXP(3*X^4+2)*X^3` | unsolved | `EXP(3*X^4+2)/12+C` |
| `EXP(3*X^5+2)*X^4` | unsolved | `EXP(3*X^5+2)/15+C` |
| `EXP(4*LN(X)+3)` | unsolved | `X*EXP(4*LN(X)+3)/5+C` |
| `EXP(4*X^2+3)*X^1` | unsolved | `EXP(4*X^2+3)/8+C` |
| `EXP(4*X^3+3)*X^2` | unsolved | `EXP(4*X^3+3)/12+C` |
| `EXP(4*X^4+3)*X^3` | unsolved | `EXP(4*X^4+3)/4^2+C` |
| `EXP(4*X^5+3)*X^4` | unsolved | `EXP(4*X^5+3)/20+C` |
| `EXP(COS(X))*(-SIN(X))` | `EXP(COS(X))+C` | `EXP(COS(X))+C` |
| `EXP(EXP(X))*(EXP(X))` | unsolved | `EXP(EXP(X))+C` |
| `EXP(LN(X))*(1/X)` | `EXP(LN(X))+C` | `EXP(LN(X))+C` |
| `EXP(LN(X)^2)*LN(X)/X` | unsolved | `EXP(LN(X)^2)/2+C` |
| `EXP(SIN(LN(X)))*(COS(LN(X))/X)` | unsolved | `EXP(SIN(LN(X)))+C` |
| `EXP(SIN(LN(X)))*COS(LN(X))/X` | unsolved | `EXP(SIN(LN(X)))+C` |
| `EXP(SIN(X))*(COS(X))` | unsolved | `EXP(SIN(X))+C` |
| `EXP(SIN(X))*COS(X)+COS(LN(X))` | unsolved | `EXP(SIN(X))+X*(COS(LN(X))+SIN(LN(X)))/2+C` |
| `EXP(X)*EXP(3*X+1)` | unsolved | `EXP(X)*EXP(3*X+1)/4+C` |
| `EXP(X)/(1+EXP(2*X))` | unsolved | `ATAN(EXP(X))+C` |
| `EXP(X^2+X)*(2*X+1)` | `EXP(X^2+X)+C` | `EXP(X^2+X)+C` |
| `LN(1*X)/X` | `LN(X)^2/2+C` | `LN(X)^2/2+C` |
| `LN(2*X)/X` | unsolved | `LN(2*X)^2/2+C` |
| `LN(3*X)/X` | unsolved | `LN(3*X)^2/2+C` |
| `LN(4*X)/X` | unsolved | `LN(4*X)^2/2+C` |
| `LN(COS(X))*(-SIN(X))` | `COS(X)*(LN(COS(X))-1)+C` | `COS(X)*(LN(COS(X))-1)+C` |
| `LN(COS(X))*TAN(X)` | unsolved | `-LN(COS(X))^2/2+C` |
| `LN(EXP(X))*(EXP(X))` | `(X-1)*EXP(X)+C` | `(X-1)*EXP(X)+C` |
| `LN(LN(X))*(1/X)` | `LN(X)*(LN(LN(X))-1)+C` | `LN(X)*(LN(LN(X))-1)+C` |
| `LN(SIN(LN(X)))*(COS(LN(X))/X)` | unsolved | `(LN(SIN(LN(X)))-1)*SIN(LN(X))+C` |
| `LN(SIN(X))*(COS(X))` | `SIN(X)*(LN(SIN(X))-1)+C` | `SIN(X)*(LN(SIN(X))-1)+C` |
| `LN(X^2+X)*(2*X+1)` | `(X^2+X)*(LN(X^2+X)-1)+C` | `(X^2+X)*(LN(X^2+X)-1)+C` |
| `SIN((1*X+0))*EXP(COS((1*X+0)))` | unsolved | `-EXP(COS(X))+C` |
| `SIN((2*X+1))*EXP(COS((2*X+1)))` | unsolved | `-EXP(COS(2*X+1))/2+C` |
| `SIN((3*X+2))*EXP(COS((3*X+2)))` | unsolved | `-EXP(COS(3*X+2))/3+C` |
| `SIN((4*X+3))*EXP(COS((4*X+3)))` | unsolved | `-EXP(COS(4*X+3))/4+C` |
| `SIN(1*LN((1*X+0))+1)` | unsolved | `X*(SIN(LN(X)+1)-COS(LN(X)+1))/2+C` |
| `SIN(1*LN((1*X+0))+1)/(1*X+0)` | unsolved | `-COS(LN(X)+1)+C` |
| `SIN(1*LN((2*X+1))+1)` | unsolved | `(2*X+1)*(SIN(LN(2*X+1)+1)-COS(LN(2*X+1)+1))/2/2+C` |
| `SIN(1*LN((2*X+1))+1)/(2*X+1)` | unsolved | `(-COS(LN(2*X+1)+1))/2+C` |
| `SIN(1*LN((3*X+2))+1)` | unsolved | `(3*X+2)*(SIN(LN(3*X+2)+1)-COS(LN(3*X+2)+1))/2/3+C` |
| `SIN(1*LN((3*X+2))+1)/(3*X+2)` | unsolved | `(-COS(LN(3*X+2)+1))/3+C` |
| `SIN(1*LN((4*X+3))+1)` | unsolved | `(4*X+3)*(SIN(LN(4*X+3)+1)-COS(LN(4*X+3)+1))/2/4+C` |
| `SIN(1*LN((4*X+3))+1)/(4*X+3)` | unsolved | `(-COS(LN(4*X+3)+1))/4+C` |
| `SIN(1*SQRT((1*X+0))+1)` | unsolved | `2*(SIN(SQRT(X)+1)-SQRT(X)*COS(SQRT(X)+1))+C` |
| `SIN(1*SQRT((2*X+1))+1)` | unsolved | `SIN(SQRT(2*X+1)+1)-SQRT(2*X+1)*COS(SQRT(2*X+1)+1)+C` |
| `SIN(1*SQRT((3*X+2))+1)` | unsolved | `2*(SIN(SQRT(3*X+2)+1)-SQRT(3*X+2)*COS(SQRT(3*X+2)+1))/3+C` |
| `SIN(1*SQRT((4*X+3))+1)` | unsolved | `(SIN(SQRT(4*X+3)+1)-SQRT(4*X+3)*COS(SQRT(4*X+3)+1))/2+C` |
| `SIN(1*X^2+0)*X^1` | unsolved | `(-COS(X^2))/2+C` |
| `SIN(1*X^3+0)*X^2` | unsolved | `(-COS(X^3))/3+C` |
| `SIN(1*X^4+0)*X^3` | unsolved | `(-COS(X^4))/4+C` |
| `SIN(1*X^5+0)*X^4` | unsolved | `(-COS(X^5))/5+C` |
| `SIN(2*LN((1*X+0))+1)` | unsolved | `X*(SIN(2*LN(X)+1)-2*COS(2*LN(X)+1))/5+C` |
| `SIN(2*LN((1*X+0))+1)/(1*X+0)` | unsolved | `(-COS(2*LN(X)+1))/2+C` |
| `SIN(2*LN((2*X+1))+1)` | unsolved | `(2*X+1)*(SIN(2*LN(2*X+1)+1)-2*COS(2*LN(2*X+1)+1))/5/2+C` |
| `SIN(2*LN((2*X+1))+1)/(2*X+1)` | unsolved | `(-COS(2*LN(2*X+1)+1))/2^2+C` |
| `SIN(2*LN((3*X+2))+1)` | unsolved | `(3*X+2)*(SIN(2*LN(3*X+2)+1)-2*COS(2*LN(3*X+2)+1))/5/3+C` |
| `SIN(2*LN((3*X+2))+1)/(3*X+2)` | unsolved | `(-COS(2*LN(3*X+2)+1))/6+C` |
| `SIN(2*LN((4*X+3))+1)` | unsolved | `(4*X+3)*(SIN(2*LN(4*X+3)+1)-2*COS(2*LN(4*X+3)+1))/5/4+C` |
| `SIN(2*LN((4*X+3))+1)/(4*X+3)` | unsolved | `(-COS(2*LN(4*X+3)+1))/8+C` |
| `SIN(2*SQRT((1*X+0))+1)` | unsolved | `(SIN(2*SQRT(X)+1)-2*SQRT(X)*COS(2*SQRT(X)+1))/2+C` |
| `SIN(2*SQRT((2*X+1))+1)` | unsolved | `(SIN(2*SQRT(2*X+1)+1)-2*SQRT(2*X+1)*COS(2*SQRT(2*X+1)+1))/2^2+C` |
| `SIN(2*SQRT((3*X+2))+1)` | unsolved | `(SIN(2*SQRT(3*X+2)+1)-2*SQRT(3*X+2)*COS(2*SQRT(3*X+2)+1))/6+C` |
| `SIN(2*SQRT((4*X+3))+1)` | unsolved | `(SIN(2*SQRT(4*X+3)+1)-2*SQRT(4*X+3)*COS(2*SQRT(4*X+3)+1))/8+C` |
| `SIN(2*X^2+1)*X^1` | unsolved | `(-COS(2*X^2+1))/2^2+C` |
| `SIN(2*X^3+1)*X^2` | unsolved | `(-COS(2*X^3+1))/6+C` |
| `SIN(2*X^4+1)*X^3` | unsolved | `(-COS(2*X^4+1))/8+C` |
| `SIN(2*X^5+1)*X^4` | unsolved | `(-COS(2*X^5+1))/10+C` |
| `SIN(3*LN((1*X+0))+1)` | unsolved | `X*(SIN(3*LN(X)+1)-3*COS(3*LN(X)+1))/10+C` |
| `SIN(3*LN((1*X+0))+1)/(1*X+0)` | unsolved | `(-COS(3*LN(X)+1))/3+C` |
| `SIN(3*LN((2*X+1))+1)` | unsolved | `(2*X+1)*(SIN(3*LN(2*X+1)+1)-3*COS(3*LN(2*X+1)+1))/10/2+C` |
| `SIN(3*LN((2*X+1))+1)/(2*X+1)` | unsolved | `(-COS(3*LN(2*X+1)+1))/6+C` |
| `SIN(3*LN((3*X+2))+1)` | unsolved | `(3*X+2)*(SIN(3*LN(3*X+2)+1)-3*COS(3*LN(3*X+2)+1))/10/3+C` |
| `SIN(3*LN((3*X+2))+1)/(3*X+2)` | unsolved | `(-COS(3*LN(3*X+2)+1))/3^2+C` |
| `SIN(3*LN((4*X+3))+1)` | unsolved | `(4*X+3)*(SIN(3*LN(4*X+3)+1)-3*COS(3*LN(4*X+3)+1))/10/4+C` |
| `SIN(3*LN((4*X+3))+1)/(4*X+3)` | unsolved | `(-COS(3*LN(4*X+3)+1))/12+C` |
| `SIN(3*SQRT((1*X+0))+1)` | unsolved | `2*((SIN(3*SQRT(X)+1)/3-SQRT(X)*COS(3*SQRT(X)+1))/3)+C` |
| `SIN(3*SQRT((2*X+1))+1)` | unsolved | `(SIN(3*SQRT(2*X+1)+1)/3-SQRT(2*X+1)*COS(3*SQRT(2*X+1)+1))/3+C` |
| `SIN(3*SQRT((3*X+2))+1)` | unsolved | `2*((SIN(3*SQRT(3*X+2)+1)/3-SQRT(3*X+2)*COS(3*SQRT(3*X+2)+1))/3)/3+C` |
| `SIN(3*SQRT((4*X+3))+1)` | unsolved | `(SIN(3*SQRT(4*X+3)+1)/3-SQRT(4*X+3)*COS(3*SQRT(4*X+3)+1))/3/2+C` |
| `SIN(3*X^2+2)*X^1` | unsolved | `(-COS(3*X^2+2))/6+C` |
| `SIN(3*X^3+2)*X^2` | unsolved | `(-COS(3*X^3+2))/3^2+C` |
| `SIN(3*X^4+2)*X^3` | unsolved | `(-COS(3*X^4+2))/12+C` |
| `SIN(3*X^5+2)*X^4` | unsolved | `(-COS(3*X^5+2))/15+C` |
| `SIN(4*X^2+3)*X^1` | unsolved | `(-COS(4*X^2+3))/8+C` |
| `SIN(4*X^3+3)*X^2` | unsolved | `(-COS(4*X^3+3))/12+C` |
| `SIN(4*X^4+3)*X^3` | unsolved | `(-COS(4*X^4+3))/4^2+C` |
| `SIN(4*X^5+3)*X^4` | unsolved | `(-COS(4*X^5+3))/20+C` |
| `SIN(COS(X))*(-SIN(X))` | `-COS(COS(X))+C` | `-COS(COS(X))+C` |
| `SIN(EXP(X))*(EXP(X))` | unsolved | `-COS(EXP(X))+C` |
| `SIN(LN(LN(X)))/X` | unsolved | `LN(X)*(SIN(LN(LN(X)))-COS(LN(LN(X))))/2+C` |
| `SIN(LN(X))` | unsolved | `X*(SIN(LN(X))-COS(LN(X)))/2+C` |
| `SIN(LN(X))*(1/X)` | `-COS(LN(X))+C` | `-COS(LN(X))+C` |
| `SIN(LN(X))+X` | unsolved | `X*(SIN(LN(X))-COS(LN(X)))/2+X^2/2+C` |
| `SIN(LN(X))-COS(LN(X))` | unsolved | `X*(SIN(LN(X))-COS(LN(X)))/2-X*(COS(LN(X))+SIN(LN(X)))/2+C` |
| `SIN(LN(X))/X` | unsolved | `-COS(LN(X))+C` |
| `SIN(SIN(LN(X)))*(COS(LN(X))/X)` | unsolved | `-COS(SIN(LN(X)))+C` |
| `SIN(SIN(X))*(COS(X))` | unsolved | `-COS(SIN(X))+C` |
| `SIN(X)^1*COS(X)^3` | unsolved | `-COS(X)^4/4+C` |
| `SIN(X)^2*COS(X)^3` | unsolved | `SIN(X)^3/3-SIN(X)^5/5+C` |
| `SIN(X)^3*COS(X)^1` | unsolved | `-(COS(X)^2/2-COS(X)^4/4)+C` |
| `SIN(X)^3*COS(X)^2` | unsolved | `-(COS(X)^3/3-COS(X)^5/5)+C` |
| `SIN(X)^3*COS(X)^3` | unsolved | `-(COS(X)^4/4-COS(X)^6/6)+C` |
| `SIN(X)^3*COS(X)^4` | unsolved | `-(COS(X)^5/5-COS(X)^7/7)+C` |
| `SIN(X)^3*COS(X)^5` | unsolved | `-(COS(X)^6/6-COS(X)^8/8)+C` |
| `SIN(X)^3*COS(X)^6` | unsolved | `-(COS(X)^7/7-COS(X)^9/9)+C` |
| `SIN(X)^4*COS(X)^3` | unsolved | `SIN(X)^5/5-SIN(X)^7/7+C` |
| `SIN(X)^5*COS(X)^3` | unsolved | `SIN(X)^6/6-SIN(X)^8/8+C` |
| `SIN(X)^6*COS(X)^3` | unsolved | `SIN(X)^7/7-SIN(X)^9/9+C` |
| `SIN(X^2+X)*(2*X+1)` | `-COS(X^2+X)+C` | `-COS(X^2+X)+C` |
| `SQRT(COS(X))*(-SIN(X))` | unsolved | `2*(SQRT(COS(X))^3/3)+C` |
| `SQRT(EXP(X))*(EXP(X))` | unsolved | `2*(SQRT(EXP(X))^3/3)+C` |
| `SQRT(LN(X))*(1/X)` | unsolved | `2*(SQRT(LN(X))^3/3)+C` |
| `SQRT(SIN(LN(X)))*(COS(LN(X))/X)` | unsolved | `2*(SQRT(SIN(LN(X)))^3/3)+C` |
| `SQRT(SIN(X))*(COS(X))` | unsolved | `2*(SQRT(SIN(X))^3/3)+C` |
| `SQRT(X)*EXP(SQRT(X))` | unsolved | `2*(SQRT(X)^2*EXP(SQRT(X))-(2*SQRT(X)*EXP(SQRT(X))-2*EXP(SQRT(X))))+C` |
| `SQRT(X^2+X)*(2*X+1)` | unsolved | `2*(SQRT(X^2+X)^3/3)+C` |
| `TAN(COS(X))*(-SIN(X))` | unsolved | `-LN(ABS(COS(COS(X))))+C` |
| `TAN(EXP(X))*(EXP(X))` | unsolved | `-LN(ABS(COS(EXP(X))))+C` |
| `TAN(LN(X))*(1/X)` | unsolved | `-LN(ABS(COS(LN(X))))+C` |
| `TAN(SIN(LN(X)))*(COS(LN(X))/X)` | unsolved | `-LN(ABS(COS(SIN(LN(X)))))+C` |
| `TAN(SIN(X))*(COS(X))` | unsolved | `-LN(ABS(COS(SIN(X))))+C` |
| `TAN(X^2+X)*(2*X+1)` | unsolved | `-LN(ABS(COS(X^2+X)))+C` |
| `X*COS(X^2+1)` | unsolved | `SIN(X^2+1)/2+C` |
| `X^1*COS(1*X^2+0)` | unsolved | `SIN(X^2)/2+C` |
| `X^1*COS(2*X^2+1)` | unsolved | `SIN(2*X^2+1)/2^2+C` |
| `X^1*COS(3*X^2+2)` | unsolved | `SIN(3*X^2+2)/6+C` |
| `X^1*COS(4*X^2+3)` | unsolved | `SIN(4*X^2+3)/8+C` |
| `X^1*COS(LN(X))` | unsolved | `EXP(2*LN(X))*(2*COS(LN(X))+SIN(LN(X)))/5+C` |
| `X^1*EXP(1*X^2+0)` | unsolved | `EXP(X^2)/2+C` |
| `X^1*EXP(2*X^2+1)` | unsolved | `EXP(2*X^2+1)/2^2+C` |
| `X^1*EXP(3*X^2+2)` | unsolved | `EXP(3*X^2+2)/6+C` |
| `X^1*EXP(4*X^2+3)` | unsolved | `EXP(4*X^2+3)/8+C` |
| `X^1*SIN(1*X^2+0)` | unsolved | `(-COS(X^2))/2+C` |
| `X^1*SIN(2*X^2+1)` | unsolved | `(-COS(2*X^2+1))/2^2+C` |
| `X^1*SIN(3*X^2+2)` | unsolved | `(-COS(3*X^2+2))/6+C` |
| `X^1*SIN(4*X^2+3)` | unsolved | `(-COS(4*X^2+3))/8+C` |
| `X^1*SIN(LN(X))` | unsolved | `EXP(2*LN(X))*(2*SIN(LN(X))-COS(LN(X)))/5+C` |
| `X^2*COS(1*X^3+0)` | unsolved | `SIN(X^3)/3+C` |
| `X^2*COS(2*X^3+1)` | unsolved | `SIN(2*X^3+1)/6+C` |
| `X^2*COS(3*X^3+2)` | unsolved | `SIN(3*X^3+2)/3^2+C` |
| `X^2*COS(4*X^3+3)` | unsolved | `SIN(4*X^3+3)/12+C` |
| `X^2*COS(LN(X))` | unsolved | `EXP(3*LN(X))*(3*COS(LN(X))+SIN(LN(X)))/10+C` |
| `X^2*EXP(1*X^3+0)` | unsolved | `EXP(X^3)/3+C` |
| `X^2*EXP(2*X^3+1)` | unsolved | `EXP(2*X^3+1)/6+C` |
| `X^2*EXP(3*X^3+2)` | unsolved | `EXP(3*X^3+2)/3^2+C` |
| `X^2*EXP(4*X^3+3)` | unsolved | `EXP(4*X^3+3)/12+C` |
| `X^2*SIN(1*X^3+0)` | unsolved | `(-COS(X^3))/3+C` |
| `X^2*SIN(2*X^3+1)` | unsolved | `(-COS(2*X^3+1))/6+C` |
| `X^2*SIN(3*X^3+2)` | unsolved | `(-COS(3*X^3+2))/3^2+C` |
| `X^2*SIN(4*X^3+3)` | unsolved | `(-COS(4*X^3+3))/12+C` |
| `X^2*SIN(LN(X))` | unsolved | `EXP(3*LN(X))*(3*SIN(LN(X))-COS(LN(X)))/10+C` |
| `X^3*COS(1*X^4+0)` | unsolved | `SIN(X^4)/4+C` |
| `X^3*COS(2*X^4+1)` | unsolved | `SIN(2*X^4+1)/8+C` |
| `X^3*COS(3*X^4+2)` | unsolved | `SIN(3*X^4+2)/12+C` |
| `X^3*COS(4*X^4+3)` | unsolved | `SIN(4*X^4+3)/4^2+C` |
| `X^3*COS(LN(X))` | unsolved | `EXP(4*LN(X))*(4*COS(LN(X))+SIN(LN(X)))/17+C` |
| `X^3*EXP(1*X^4+0)` | unsolved | `EXP(X^4)/4+C` |
| `X^3*EXP(2*X^4+1)` | unsolved | `EXP(2*X^4+1)/8+C` |
| `X^3*EXP(3*X^4+2)` | unsolved | `EXP(3*X^4+2)/12+C` |
| `X^3*EXP(4*X^4+3)` | unsolved | `EXP(4*X^4+3)/4^2+C` |
| `X^3*SIN(1*X^4+0)` | unsolved | `(-COS(X^4))/4+C` |
| `X^3*SIN(2*X^4+1)` | unsolved | `(-COS(2*X^4+1))/8+C` |
| `X^3*SIN(3*X^4+2)` | unsolved | `(-COS(3*X^4+2))/12+C` |
| `X^3*SIN(4*X^4+3)` | unsolved | `(-COS(4*X^4+3))/4^2+C` |
| `X^3*SIN(LN(X))` | unsolved | `EXP(4*LN(X))*(4*SIN(LN(X))-COS(LN(X)))/17+C` |
| `X^4*COS(1*X^5+0)` | unsolved | `SIN(X^5)/5+C` |
| `X^4*COS(2*X^5+1)` | unsolved | `SIN(2*X^5+1)/10+C` |
| `X^4*COS(3*X^5+2)` | unsolved | `SIN(3*X^5+2)/15+C` |
| `X^4*COS(4*X^5+3)` | unsolved | `SIN(4*X^5+3)/20+C` |
| `X^4*COS(LN(X))` | unsolved | `EXP(5*LN(X))*(5*COS(LN(X))+SIN(LN(X)))/26+C` |
| `X^4*EXP(1*X^5+0)` | unsolved | `EXP(X^5)/5+C` |
| `X^4*EXP(2*X^5+1)` | unsolved | `EXP(2*X^5+1)/10+C` |
| `X^4*EXP(3*X^5+2)` | unsolved | `EXP(3*X^5+2)/15+C` |
| `X^4*EXP(4*X^5+3)` | unsolved | `EXP(4*X^5+3)/20+C` |
| `X^4*SIN(1*X^5+0)` | unsolved | `(-COS(X^5))/5+C` |
| `X^4*SIN(2*X^5+1)` | unsolved | `(-COS(2*X^5+1))/10+C` |
| `X^4*SIN(3*X^5+2)` | unsolved | `(-COS(3*X^5+2))/15+C` |
| `X^4*SIN(4*X^5+3)` | unsolved | `(-COS(4*X^5+3))/20+C` |
| `X^4*SIN(LN(X))` | unsolved | `EXP(5*LN(X))*(5*SIN(LN(X))-COS(LN(X)))/26+C` |
| `X^5*COS(LN(X))` | unsolved | `EXP(6*LN(X))*(6*COS(LN(X))+SIN(LN(X)))/37+C` |
| `X^5*SIN(LN(X))` | unsolved | `EXP(6*LN(X))*(6*SIN(LN(X))-COS(LN(X)))/37+C` |
| `X^6*COS(LN(X))` | unsolved | `EXP(7*LN(X))*(7*COS(LN(X))+SIN(LN(X)))/50+C` |
| `X^6*SIN(LN(X))` | unsolved | `EXP(7*LN(X))*(7*SIN(LN(X))-COS(LN(X)))/50+C` |

## Nested inverse functions

| Input | 4.0 | 5.0 |
| --- | --- | --- |
| `2^SIN(X)-1` | unsolved | `K*PI` |
| `3-SQRT(X)` | unsolved | `9` |
| `COS((1*X+1)/(X+4))` | unsolved | `(4*((2*K+1)*PI/2)-1)/(1-(2*K+1)*PI/2) IF 1-(2*K+1)*PI/2!=0` |
| `COS((2*X+1)/(X+4))` | unsolved | `(4*((2*K+1)*PI/2)-1)/(2-(2*K+1)*PI/2) IF 2-(2*K+1)*PI/2!=0` |
| `COS((3*X+1)/(X+4))` | unsolved | `(4*((2*K+1)*PI/2)-1)/(3-(2*K+1)*PI/2) IF 3-(2*K+1)*PI/2!=0` |
| `COS((5*X+1)/(X+4))` | unsolved | `(4*((2*K+1)*PI/2)-1)/(5-(2*K+1)*PI/2) IF 5-(2*K+1)*PI/2!=0` |
| `COS(EXP((1*X+0)))` | unsolved | `LN((2*K+1)*PI/2) IF (2*K+1)*PI/2>0` |
| `COS(EXP((1*X+0)))+1/3` | unsolved | `LN(2*K*PI+S*ACOS((-1)/3)) S=±1 IF 2*K*PI+S*ACOS((-1)/3)>0` |
| `COS(EXP((1*X+0)))-1/2` | unsolved | `LN(2*K*PI+S*ACOS(1/2)) S=±1 IF 2*K*PI+S*ACOS(1/2)>0` |
| `COS(EXP((2*X+1)))` | unsolved | `(LN((2*K+1)*PI/2)-1)/2 IF (2*K+1)*PI/2>0` |
| `COS(EXP((2*X+1)))+1/3` | unsolved | `(LN(2*K*PI+S*ACOS((-1)/3))-1)/2 S=±1 IF 2*K*PI+S*ACOS((-1)/3)>0` |
| `COS(EXP((2*X+1)))-1/2` | unsolved | `(LN(2*K*PI+S*ACOS(1/2))-1)/2 S=±1 IF 2*K*PI+S*ACOS(1/2)>0` |
| `COS(EXP((3*X+2)))` | unsolved | `(LN((2*K+1)*PI/2)-2)/3 IF (2*K+1)*PI/2>0` |
| `COS(EXP((3*X+2)))+1/3` | unsolved | `(LN(2*K*PI+S*ACOS((-1)/3))-2)/3 S=±1 IF 2*K*PI+S*ACOS((-1)/3)>0` |
| `COS(EXP((3*X+2)))-1/2` | unsolved | `(LN(2*K*PI+S*ACOS(1/2))-2)/3 S=±1 IF 2*K*PI+S*ACOS(1/2)>0` |
| `COS(EXP((5*X-1)))` | unsolved | `(LN((2*K+1)*PI/2)+1)/5 IF (2*K+1)*PI/2>0` |
| `COS(EXP((5*X-1)))+1/3` | unsolved | `(LN(2*K*PI+S*ACOS((-1)/3))+1)/5 S=±1 IF 2*K*PI+S*ACOS((-1)/3)>0` |
| `COS(EXP((5*X-1)))-1/2` | unsolved | `(LN(2*K*PI+S*ACOS(1/2))+1)/5 S=±1 IF 2*K*PI+S*ACOS(1/2)>0` |
| `COS(LN((1*X+0)))` | unsolved | `EXP((2*K+1)*PI/2)` |
| `COS(LN((1*X+0)))+1/3` | unsolved | `EXP(2*K*PI+S*ACOS((-1)/3)) S=±1` |
| `COS(LN((1*X+0)))-1/2` | unsolved | `EXP(2*K*PI+S*ACOS(1/2)) S=±1` |
| `COS(LN((2*X+1)))` | unsolved | `(EXP((2*K+1)*PI/2)-1)/2` |
| `COS(LN((2*X+1)))+1/3` | unsolved | `(EXP(2*K*PI+S*ACOS((-1)/3))-1)/2 S=±1` |
| `COS(LN((2*X+1)))-1/2` | unsolved | `(EXP(2*K*PI+S*ACOS(1/2))-1)/2 S=±1` |
| `COS(LN((3*X+2)))` | unsolved | `(EXP((2*K+1)*PI/2)-2)/3` |
| `COS(LN((3*X+2)))+1/3` | unsolved | `(EXP(2*K*PI+S*ACOS((-1)/3))-2)/3 S=±1` |
| `COS(LN((3*X+2)))-1/2` | unsolved | `(EXP(2*K*PI+S*ACOS(1/2))-2)/3 S=±1` |
| `COS(LN((5*X-1)))` | unsolved | `(EXP((2*K+1)*PI/2)+1)/5` |
| `COS(LN((5*X-1)))+1/3` | unsolved | `(EXP(2*K*PI+S*ACOS((-1)/3))+1)/5 S=±1` |
| `COS(LN((5*X-1)))-1/2` | unsolved | `(EXP(2*K*PI+S*ACOS(1/2))+1)/5 S=±1` |
| `COS(LN(X))` | unsolved | `EXP((2*K+1)*PI/2)` |
| `COS(SQRT((1*X+0)))` | unsolved | `((2*K+1)*PI/2)^2 IF (2*K+1)*PI/2>=0` |
| `COS(SQRT((1*X+0)))+1/3` | unsolved | `(2*K*PI+S*ACOS((-1)/3))^2 S=±1 IF 2*K*PI+S*ACOS((-1)/3)>=0` |
| `COS(SQRT((1*X+0)))-1/2` | unsolved | `(2*K*PI+S*ACOS(1/2))^2 S=±1 IF 2*K*PI+S*ACOS(1/2)>=0` |
| `COS(SQRT((2*X+1)))` | unsolved | `(((2*K+1)*PI/2)^2-1)/2 IF (2*K+1)*PI/2>=0` |
| `COS(SQRT((2*X+1)))+1/3` | unsolved | `((2*K*PI+S*ACOS((-1)/3))^2-1)/2 S=±1 IF 2*K*PI+S*ACOS((-1)/3)>=0` |
| `COS(SQRT((2*X+1)))-1/2` | unsolved | `((2*K*PI+S*ACOS(1/2))^2-1)/2 S=±1 IF 2*K*PI+S*ACOS(1/2)>=0` |
| `COS(SQRT((3*X+2)))` | unsolved | `(((2*K+1)*PI/2)^2-2)/3 IF (2*K+1)*PI/2>=0` |
| `COS(SQRT((3*X+2)))+1/3` | unsolved | `((2*K*PI+S*ACOS((-1)/3))^2-2)/3 S=±1 IF 2*K*PI+S*ACOS((-1)/3)>=0` |
| `COS(SQRT((3*X+2)))-1/2` | unsolved | `((2*K*PI+S*ACOS(1/2))^2-2)/3 S=±1 IF 2*K*PI+S*ACOS(1/2)>=0` |
| `COS(SQRT((5*X-1)))` | unsolved | `(((2*K+1)*PI/2)^2+1)/5 IF (2*K+1)*PI/2>=0` |
| `COS(SQRT((5*X-1)))+1/3` | unsolved | `((2*K*PI+S*ACOS((-1)/3))^2+1)/5 S=±1 IF 2*K*PI+S*ACOS((-1)/3)>=0` |
| `COS(SQRT((5*X-1)))-1/2` | unsolved | `((2*K*PI+S*ACOS(1/2))^2+1)/5 S=±1 IF 2*K*PI+S*ACOS(1/2)>=0` |
| `EXP((1*X+0))-1/2` | unsolved | `LN(1/2)` |
| `EXP((1*X+0))-2/2` | unsolved | `0` |
| `EXP((1*X+0))-3/2` | unsolved | `LN(3/2)` |
| `EXP((2*X+1))-1/2` | unsolved | `(LN(1/2)-1)/2` |
| `EXP((2*X+1))-2/2` | unsolved | `(-1)/2` |
| `EXP((2*X+1))-3/2` | unsolved | `(LN(3/2)-1)/2` |
| `EXP((3*X+2))-1/2` | unsolved | `(LN(1/2)-2)/3` |
| `EXP((3*X+2))-2/2` | unsolved | `(-2)/3` |
| `EXP((3*X+2))-3/2` | unsolved | `(LN(3/2)-2)/3` |
| `EXP((5*X-1))-1/2` | unsolved | `(LN(1/2)+1)/5` |
| `EXP((5*X-1))-2/2` | unsolved | `1/5` |
| `EXP((5*X-1))-3/2` | unsolved | `(LN(3/2)+1)/5` |
| `EXP(3*X)-EXP(2)` | unsolved | `2/3` |
| `EXP(SIN(X))*COS(X)` | unsolved | `(2*K+1)*PI/2` |
| `LN((1*X+0)^2)-1` | unsolved | `S*SQRT(EXP(1)) S=±1` |
| `LN((1*X+0)^2)-2` | unsolved | `S*SQRT(EXP(2)) S=±1` |
| `LN((1*X+0)^2)-3` | unsolved | `S*SQRT(EXP(3)) S=±1` |
| `LN((2*LN(X)+1)/(LN(X)+3))` | unsolved | `EXP(2)` |
| `LN((2*X+1)^2)-1` | unsolved | `(S*SQRT(EXP(1))-1)/2 S=±1` |
| `LN((2*X+1)^2)-2` | unsolved | `(S*SQRT(EXP(2))-1)/2 S=±1` |
| `LN((2*X+1)^2)-3` | unsolved | `(S*SQRT(EXP(3))-1)/2 S=±1` |
| `LN((3*X+2)^2)-1` | unsolved | `(S*SQRT(EXP(1))-2)/3 S=±1` |
| `LN((3*X+2)^2)-2` | unsolved | `(S*SQRT(EXP(2))-2)/3 S=±1` |
| `LN((3*X+2)^2)-3` | unsolved | `(S*SQRT(EXP(3))-2)/3 S=±1` |
| `LN((5*X-1)^2)-1` | unsolved | `(S*SQRT(EXP(1))+1)/5 S=±1` |
| `LN((5*X-1)^2)-2` | unsolved | `(S*SQRT(EXP(2))+1)/5 S=±1` |
| `LN((5*X-1)^2)-3` | unsolved | `(S*SQRT(EXP(3))+1)/5 S=±1` |
| `LN(LN((1*X+0)))-1` | unsolved | `EXP(EXP(1))` |
| `LN(LN((1*X+0)))-2` | unsolved | `EXP(EXP(2))` |
| `LN(LN((1*X+0)))-3` | unsolved | `EXP(EXP(3))` |
| `LN(LN((2*X+1)))-1` | unsolved | `(EXP(EXP(1))-1)/2` |
| `LN(LN((2*X+1)))-2` | unsolved | `(EXP(EXP(2))-1)/2` |
| `LN(LN((2*X+1)))-3` | unsolved | `(EXP(EXP(3))-1)/2` |
| `LN(LN((3*X+2)))-1` | unsolved | `(EXP(EXP(1))-2)/3` |
| `LN(LN((3*X+2)))-2` | unsolved | `(EXP(EXP(2))-2)/3` |
| `LN(LN((3*X+2)))-3` | unsolved | `(EXP(EXP(3))-2)/3` |
| `LN(LN((5*X-1)))-1` | unsolved | `(EXP(EXP(1))+1)/5` |
| `LN(LN((5*X-1)))-2` | unsolved | `(EXP(EXP(2))+1)/5` |
| `LN(LN((5*X-1)))-3` | unsolved | `(EXP(EXP(3))+1)/5` |
| `LN(X)-LN(3)` | unsolved | `3` |
| `LN(X)/X` | unsolved | `1` |
| `LN(X^3)+3` | unsolved | `ROOT(3,EXP(-3))` |
| `SIN((1*X+1)/(X+4))` | unsolved | `(4*(K*PI)-1)/(1-K*PI) IF 1-K*PI!=0` |
| `SIN((2*X+1)/(X+4))` | unsolved | `(4*(K*PI)-1)/(2-K*PI) IF 2-K*PI!=0` |
| `SIN((3*X+1)/(X+4))` | unsolved | `(4*(K*PI)-1)/(3-K*PI) IF 3-K*PI!=0` |
| `SIN((5*X+1)/(X+4))` | unsolved | `(4*(K*PI)-1)/(5-K*PI) IF 5-K*PI!=0` |
| `SIN(COS(LN(X)))` | unsolved | `EXP(2*J*PI+S*ACOS(K*PI)) S=±1 IF ABS(K*PI)<=1` |
| `SIN(EXP((1*X+0)))` | unsolved | `LN(K*PI) IF K*PI>0` |
| `SIN(EXP((1*X+0)))+1/3` | unsolved | `LN(K*PI+(-1)^K*ASIN((-1)/3)) IF K*PI+(-1)^K*ASIN((-1)/3)>0` |
| `SIN(EXP((1*X+0)))-1/2` | unsolved | `LN(K*PI+(-1)^K*ASIN(1/2)) IF K*PI+(-1)^K*ASIN(1/2)>0` |
| `SIN(EXP((2*X+1)))` | unsolved | `(LN(K*PI)-1)/2 IF K*PI>0` |
| `SIN(EXP((2*X+1)))+1/3` | unsolved | `(LN(K*PI+(-1)^K*ASIN((-1)/3))-1)/2 IF K*PI+(-1)^K*ASIN((-1)/3)>0` |
| `SIN(EXP((2*X+1)))-1/2` | unsolved | `(LN(K*PI+(-1)^K*ASIN(1/2))-1)/2 IF K*PI+(-1)^K*ASIN(1/2)>0` |
| `SIN(EXP((3*X+2)))` | unsolved | `(LN(K*PI)-2)/3 IF K*PI>0` |
| `SIN(EXP((3*X+2)))+1/3` | unsolved | `(LN(K*PI+(-1)^K*ASIN((-1)/3))-2)/3 IF K*PI+(-1)^K*ASIN((-1)/3)>0` |
| `SIN(EXP((3*X+2)))-1/2` | unsolved | `(LN(K*PI+(-1)^K*ASIN(1/2))-2)/3 IF K*PI+(-1)^K*ASIN(1/2)>0` |
| `SIN(EXP((5*X-1)))` | unsolved | `(LN(K*PI)+1)/5 IF K*PI>0` |
| `SIN(EXP((5*X-1)))+1/3` | unsolved | `(LN(K*PI+(-1)^K*ASIN((-1)/3))+1)/5 IF K*PI+(-1)^K*ASIN((-1)/3)>0` |
| `SIN(EXP((5*X-1)))-1/2` | unsolved | `(LN(K*PI+(-1)^K*ASIN(1/2))+1)/5 IF K*PI+(-1)^K*ASIN(1/2)>0` |
| `SIN(LN((1*X+0)))` | unsolved | `EXP(K*PI)` |
| `SIN(LN((1*X+0)))+1/3` | unsolved | `EXP(K*PI+(-1)^K*ASIN((-1)/3))` |
| `SIN(LN((1*X+0)))-1/2` | unsolved | `EXP(K*PI+(-1)^K*ASIN(1/2))` |
| `SIN(LN((2*X+1)))` | unsolved | `(EXP(K*PI)-1)/2` |
| `SIN(LN((2*X+1)))+1/3` | unsolved | `(EXP(K*PI+(-1)^K*ASIN((-1)/3))-1)/2` |
| `SIN(LN((2*X+1)))-1/2` | unsolved | `(EXP(K*PI+(-1)^K*ASIN(1/2))-1)/2` |
| `SIN(LN((3*X+2)))` | unsolved | `(EXP(K*PI)-2)/3` |
| `SIN(LN((3*X+2)))+1/3` | unsolved | `(EXP(K*PI+(-1)^K*ASIN((-1)/3))-2)/3` |
| `SIN(LN((3*X+2)))-1/2` | unsolved | `(EXP(K*PI+(-1)^K*ASIN(1/2))-2)/3` |
| `SIN(LN((5*X-1)))` | unsolved | `(EXP(K*PI)+1)/5` |
| `SIN(LN((5*X-1)))+1/3` | unsolved | `(EXP(K*PI+(-1)^K*ASIN((-1)/3))+1)/5` |
| `SIN(LN((5*X-1)))-1/2` | unsolved | `(EXP(K*PI+(-1)^K*ASIN(1/2))+1)/5` |
| `SIN(LN(X))` | unsolved | `EXP(K*PI)` |
| `SIN(SIN(X))` | unsolved | `J*PI+(-1)^J*ASIN(K*PI) IF ABS(K*PI)<=1` |
| `SIN(SQRT((1*X+0)))` | unsolved | `(K*PI)^2 IF K*PI>=0` |
| `SIN(SQRT((1*X+0)))+1/3` | unsolved | `(K*PI+(-1)^K*ASIN((-1)/3))^2 IF K*PI+(-1)^K*ASIN((-1)/3)>=0` |
| `SIN(SQRT((1*X+0)))-1/2` | unsolved | `(K*PI+(-1)^K*ASIN(1/2))^2 IF K*PI+(-1)^K*ASIN(1/2)>=0` |
| `SIN(SQRT((2*X+1)))` | unsolved | `((K*PI)^2-1)/2 IF K*PI>=0` |
| `SIN(SQRT((2*X+1)))+1/3` | unsolved | `((K*PI+(-1)^K*ASIN((-1)/3))^2-1)/2 IF K*PI+(-1)^K*ASIN((-1)/3)>=0` |
| `SIN(SQRT((2*X+1)))-1/2` | unsolved | `((K*PI+(-1)^K*ASIN(1/2))^2-1)/2 IF K*PI+(-1)^K*ASIN(1/2)>=0` |
| `SIN(SQRT((3*X+2)))` | unsolved | `((K*PI)^2-2)/3 IF K*PI>=0` |
| `SIN(SQRT((3*X+2)))+1/3` | unsolved | `((K*PI+(-1)^K*ASIN((-1)/3))^2-2)/3 IF K*PI+(-1)^K*ASIN((-1)/3)>=0` |
| `SIN(SQRT((3*X+2)))-1/2` | unsolved | `((K*PI+(-1)^K*ASIN(1/2))^2-2)/3 IF K*PI+(-1)^K*ASIN(1/2)>=0` |
| `SIN(SQRT((5*X-1)))` | unsolved | `((K*PI)^2+1)/5 IF K*PI>=0` |
| `SIN(SQRT((5*X-1)))+1/3` | unsolved | `((K*PI+(-1)^K*ASIN((-1)/3))^2+1)/5 IF K*PI+(-1)^K*ASIN((-1)/3)>=0` |
| `SIN(SQRT((5*X-1)))-1/2` | unsolved | `((K*PI+(-1)^K*ASIN(1/2))^2+1)/5 IF K*PI+(-1)^K*ASIN(1/2)>=0` |
| `SIN(X)*COS(X)` | unsolved | `K*PI OR (2*K+1)*PI/2` |
| `SIN(X)*LN(X)` | unsolved | `K*PI IF X>0 OR 1` |
| `SIN(X)/X` | unsolved | `K*PI IF K*PI!=0` |
| `SQRT(EXP((1*X+0))-1)-1` | unsolved | `LN(2)` |
| `SQRT(EXP((1*X+0))-1)-2` | unsolved | `LN(5)` |
| `SQRT(EXP((1*X+0))-1)-3` | unsolved | `LN(10)` |
| `SQRT(EXP((2*X+1))-1)-1` | unsolved | `(LN(2)-1)/2` |
| `SQRT(EXP((2*X+1))-1)-2` | unsolved | `(LN(5)-1)/2` |
| `SQRT(EXP((2*X+1))-1)-3` | unsolved | `(LN(10)-1)/2` |
| `SQRT(EXP((3*X+2))-1)-1` | unsolved | `(LN(2)-2)/3` |
| `SQRT(EXP((3*X+2))-1)-2` | unsolved | `(LN(5)-2)/3` |
| `SQRT(EXP((3*X+2))-1)-3` | unsolved | `(LN(10)-2)/3` |
| `SQRT(EXP((5*X-1))-1)-1` | unsolved | `(LN(2)+1)/5` |
| `SQRT(EXP((5*X-1))-1)-2` | unsolved | `(LN(5)+1)/5` |
| `SQRT(EXP((5*X-1))-1)-3` | unsolved | `(LN(10)+1)/5` |
| `TAN((1*X+1)/(X+4))` | unsolved | `(4*(K*PI)-1)/(1-K*PI) IF 1-K*PI!=0` |
| `TAN((2*X+1)/(X+4))` | unsolved | `(4*(K*PI)-1)/(2-K*PI) IF 2-K*PI!=0` |
| `TAN((3*X+1)/(X+4))` | unsolved | `(4*(K*PI)-1)/(3-K*PI) IF 3-K*PI!=0` |
| `TAN((5*X+1)/(X+4))` | unsolved | `(4*(K*PI)-1)/(5-K*PI) IF 5-K*PI!=0` |
| `TAN(EXP((1*X+0)))` | unsolved | `LN(K*PI) IF K*PI>0` |
| `TAN(EXP((1*X+0)))+1/3` | unsolved | `LN(K*PI+ATAN((-1)/3)) IF K*PI+ATAN((-1)/3)>0` |
| `TAN(EXP((1*X+0)))-1/2` | unsolved | `LN(K*PI+ATAN(1/2)) IF K*PI+ATAN(1/2)>0` |
| `TAN(EXP((2*X+1)))` | unsolved | `(LN(K*PI)-1)/2 IF K*PI>0` |
| `TAN(EXP((2*X+1)))+1/3` | unsolved | `(LN(K*PI+ATAN((-1)/3))-1)/2 IF K*PI+ATAN((-1)/3)>0` |
| `TAN(EXP((2*X+1)))-1/2` | unsolved | `(LN(K*PI+ATAN(1/2))-1)/2 IF K*PI+ATAN(1/2)>0` |
| `TAN(EXP((3*X+2)))` | unsolved | `(LN(K*PI)-2)/3 IF K*PI>0` |
| `TAN(EXP((3*X+2)))+1/3` | unsolved | `(LN(K*PI+ATAN((-1)/3))-2)/3 IF K*PI+ATAN((-1)/3)>0` |
| `TAN(EXP((3*X+2)))-1/2` | unsolved | `(LN(K*PI+ATAN(1/2))-2)/3 IF K*PI+ATAN(1/2)>0` |
| `TAN(EXP((5*X-1)))` | unsolved | `(LN(K*PI)+1)/5 IF K*PI>0` |
| `TAN(EXP((5*X-1)))+1/3` | unsolved | `(LN(K*PI+ATAN((-1)/3))+1)/5 IF K*PI+ATAN((-1)/3)>0` |
| `TAN(EXP((5*X-1)))-1/2` | unsolved | `(LN(K*PI+ATAN(1/2))+1)/5 IF K*PI+ATAN(1/2)>0` |
| `TAN(LN((1*X+0)))` | unsolved | `EXP(K*PI)` |
| `TAN(LN((1*X+0)))+1/3` | unsolved | `EXP(K*PI+ATAN((-1)/3))` |
| `TAN(LN((1*X+0)))-1/2` | unsolved | `EXP(K*PI+ATAN(1/2))` |
| `TAN(LN((2*X+1)))` | unsolved | `(EXP(K*PI)-1)/2` |
| `TAN(LN((2*X+1)))+1/3` | unsolved | `(EXP(K*PI+ATAN((-1)/3))-1)/2` |
| `TAN(LN((2*X+1)))-1/2` | unsolved | `(EXP(K*PI+ATAN(1/2))-1)/2` |
| `TAN(LN((3*X+2)))` | unsolved | `(EXP(K*PI)-2)/3` |
| `TAN(LN((3*X+2)))+1/3` | unsolved | `(EXP(K*PI+ATAN((-1)/3))-2)/3` |
| `TAN(LN((3*X+2)))-1/2` | unsolved | `(EXP(K*PI+ATAN(1/2))-2)/3` |
| `TAN(LN((5*X-1)))` | unsolved | `(EXP(K*PI)+1)/5` |
| `TAN(LN((5*X-1)))+1/3` | unsolved | `(EXP(K*PI+ATAN((-1)/3))+1)/5` |
| `TAN(LN((5*X-1)))-1/2` | unsolved | `(EXP(K*PI+ATAN(1/2))+1)/5` |
| `TAN(SIN(X))-1` | unsolved | `J*PI+(-1)^J*ASIN(K*PI+ATAN(1)) IF ABS(K*PI+ATAN(1))<=1` |
| `TAN(SQRT((1*X+0)))` | unsolved | `(K*PI)^2 IF K*PI>=0` |
| `TAN(SQRT((1*X+0)))+1/3` | unsolved | `(K*PI+ATAN((-1)/3))^2 IF K*PI+ATAN((-1)/3)>=0` |
| `TAN(SQRT((1*X+0)))-1/2` | unsolved | `(K*PI+ATAN(1/2))^2 IF K*PI+ATAN(1/2)>=0` |
| `TAN(SQRT((2*X+1)))` | unsolved | `((K*PI)^2-1)/2 IF K*PI>=0` |
| `TAN(SQRT((2*X+1)))+1/3` | unsolved | `((K*PI+ATAN((-1)/3))^2-1)/2 IF K*PI+ATAN((-1)/3)>=0` |
| `TAN(SQRT((2*X+1)))-1/2` | unsolved | `((K*PI+ATAN(1/2))^2-1)/2 IF K*PI+ATAN(1/2)>=0` |
| `TAN(SQRT((3*X+2)))` | unsolved | `((K*PI)^2-2)/3 IF K*PI>=0` |
| `TAN(SQRT((3*X+2)))+1/3` | unsolved | `((K*PI+ATAN((-1)/3))^2-2)/3 IF K*PI+ATAN((-1)/3)>=0` |
| `TAN(SQRT((3*X+2)))-1/2` | unsolved | `((K*PI+ATAN(1/2))^2-2)/3 IF K*PI+ATAN(1/2)>=0` |
| `TAN(SQRT((5*X-1)))` | unsolved | `((K*PI)^2+1)/5 IF K*PI>=0` |
| `TAN(SQRT((5*X-1)))+1/3` | unsolved | `((K*PI+ATAN((-1)/3))^2+1)/5 IF K*PI+ATAN((-1)/3)>=0` |
| `TAN(SQRT((5*X-1)))-1/2` | unsolved | `((K*PI+ATAN(1/2))^2+1)/5 IF K*PI+ATAN(1/2)>=0` |
| `X*COS(X^2+1)` | unsolved | `0 OR S*SQRT((2*K+1)*PI/2-1) S=±1 IF (2*K+1)*PI/2-1>=0` |

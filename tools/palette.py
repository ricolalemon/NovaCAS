"""Handheld key palette. Layout and guided examples share one source."""
from pathlib import Path
def pages():
    for block in Path('src/commands9.txt').read_text().split('#')[1:]:
        name,*rows=block.splitlines()
        assert len(rows)==9
        yield name,[line.split('|') for line in rows]
def generate(B):
    lists=list(pages())
    out=[]
    def data(s,n=0):
        assert len(s)<=n if n else True
        assert all(32<=ord(t)<96 and t!='"' for t in s)
        out.append(f'    .db "{s.ljust(n)}",0' if s or n else '    .db 0')
    out.append('palCount = '+str(len(lists)))
    out.append('palTables:')
    for index in range(len(lists)):out.append(f'    .dw palP{index+1}')
    for index,(name,rows) in enumerate(lists,1):
        out.append(f'palP{index}:')
        data(' @ '+name.ljust(16)+f' {index}/{len(lists)}',24)
        for j in (6,3,0):
            data(''.join(f'{k+1} {rows[k][0]:<6}' for k in range(j,j+3)),24)
        for k in range(9):out.append(f'    .dw palB{index}_{k}')
        for k,(label,token,action,guide,demo) in enumerate(rows):
            assert 1<=len(token)<12 and action in ('+',':','!','.')
            assert len(guide)<=23
            if demo:
                assert demo.startswith(token) and len(demo)<=14,(demo,len(demo))
            out.append(f'palB{index}_{k}:')
            out.append(f"    .db {'.+:!'.index(action)},{len(token)}")
            data(token)
            if action!='.':
                data(guide)
                data(demo)
    (B/'paldata.inc').write_text('\n'.join(out)+'\n')

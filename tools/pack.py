"""Small LZ codec for the calculator's in-place overlays.

The first control bit selects the normal (0) or VM (1) literal table.
Literal: 00 and a byte or 01 and a five-bit table index.
Match: 1, gamma(distance//128+1), one byte
holding the low seven bits and first bit of gamma(length-base), then the
remaining length bits. Control bits are interlaced with the raw bytes.
The shortest path through possible copies minimizes the total bit cost.
Offsets 2048..3839 address a shared read-only dictionary. The base is 1
for local matches and 2 for dictionary matches. Gamma codes stop after four pairs. Distance class 31 ends a stream.
Long runs split into independently checked copies. The decoder checks in-place loads and dictionary
bounds before assembly. The same directory CRC covers all shared bytes.
"""
from collections import Counter,defaultdict

DICTIONARY_BASE=2048
MAX_SEED=3840-DICTIONARY_BASE

def common_dictionary(data,number=MAX_SEED,k=8):
    """Grow frequent byte substrings in both directions. Count distinct
    modules first so a long run in one bank does not dominate the seed.
    Stable byte-order ties make a build reproducible across processes."""
    assert 0<=number<=MAX_SEED
    data=tuple(data)
    by=defaultdict(list)
    scores=Counter()
    for d in data:
        for i in range(len(d)-k+1):
            key=d[i:i+k]
            by[key].append((d,i))
        scores.update(set(d[i:i+k] for i in range(len(d)-k+1)))
    out=bytearray()
    priority=[x for x,n in scores.most_common() if n>=2]
    priority.sort(key=lambda x:(scores[x],len(by[x]),x),reverse=True)
    for key in priority:
        if key in out:continue
        s=key
        occur=by[key]
        while len(s)<128:
            p=Counter(d[i+len(s)] for d,i in occur if i+len(s)<len(d))
            if not p:break
            c,n=p.most_common(1)[0]
            if n<max(3,len(occur)*.5):break
            if s[-k+1:]+bytes([c]) in out:break
            s+=bytes([c])
            occur=[(d,i) for d,i in occur if d[i:i+len(s)]==s]
        occur=[(d,i) for d,i in by[key] if d[i:i+len(s)]==s]
        while len(s)<128:
            p=Counter(d[i-1] for d,i in occur if i)
            if not p:break
            c,n=p.most_common(1)[0]
            if n<max(3,len(occur)*.5):break
            if bytes([c])+s[:k-1] in out:break
            s=bytes([c])+s
            occur=[(d,i-1) for d,i in occur if i and d[i-1:i+len(s)-1]==s]
        overlap=min(len(s)-1,len(out))
        while overlap and out[-overlap:]!=s[:overlap]:overlap-=1
        out.extend(s[overlap:])
        if len(out)>=number:break
    return bytes(out[:number])

def cost(v):
    assert 1<=v<=31
    return min(8,v.bit_length()*2-1)

def encode(data,seed=b"",alphabet=b"",vm=False):
    assert len(alphabet) in (0,32) and len(set(alphabet))==len(alphabet)
    hot={k:i for i,k in enumerate(alphabet)}
    assert len(seed)<=MAX_SEED
    prefixes=defaultdict(list)
    for j in range(len(seed)-2):
        prefixes[seed[j:j+3]].append(j)
    size=len(data)
    assert 1<=size<8192
    best=[(10**8,0,0)]*(size+1)
    best[0]=(0,0,0)
    seen=defaultdict(list)
    for i in range(size):
        prefix=best[i][0]
        best[i+1]=min(best[i+1],(prefix+(7 if data[i] in hot else 10),0,1))
        sequence=data[i:i+2]
        longest=1
        for prior in reversed(seen[sequence]):
            d=i-prior
            if d>=DICTIONARY_BASE:break  # keep the dictionary namespace disjoint
            if i+longest==size:break
            if data[i+longest]!=data[prior+longest]:continue
            length=2
            while length<32 and i+length<size and data[prior+length]==data[i+length]:length+=1
            # Longer distances can't improve previously covered lengths.
            price=prefix+8+cost((d>>7)+1)
            for k in range(longest+1,length+1):
                cand=(price+cost(k-1),d,k)
                if cand<best[i+k]:best[i+k]=cand
            longest=max(longest,length)
        for j in prefixes.get(data[i:i+3],()):
            if i+longest==size or j+longest>=len(seed):continue
            if data[i+longest]!=seed[j+longest]:continue
            length=3
            while length<33 and i+length<size and j+length<len(seed) and seed[j+length]==data[i+length]:length+=1
            price=prefix+16  # 8 fixed bits + bounded gamma(17..30)
            for k in range(max(3,longest+1),length+1):
                cand=(price+cost(k-2),DICTIONARY_BASE+j,k)
                if cand<best[i+k]:best[i+k]=cand
            longest=max(longest,length)
        seen[sequence].append(i)
    i=size
    tokens=[]
    while i:
        _,d,n=best[i]
        i-=n
        tokens.append((d,n,data[i]))
    out=bytearray()
    left=0
    at=0
    def bit(value):
        nonlocal at,left
        if not left:
            at=len(out)
            out.append(0)
            left=8
        left-=1
        out[at]|=(value&1)<<left
    def gamma(n,skip=False):
        for power in range(n.bit_length()-2,-1,-1):
            if not skip:bit(0)
            skip=False
            bit(n>>power)
        if not skip and n<16:bit(1)
    bit(vm)
    for d,n,v in reversed(tokens):
        bit(bool(d))
        if not d:
            bit(v in hot)
            if v in hot:
                for shift in range(4,-1,-1):bit(hot[v]>>shift)
            else:out.append(v)
        else:
            if d>=DICTIONARY_BASE:n-=1
            gamma((d>>7)+1)
            out.append(((d&127)<<1)|(n==2))
            gamma(n-1,True)
    bit(1)
    gamma(31)
    return bytes(out)

def decode(packed,capacity,seed=b"",alphabet=b"",vm=False):
    """Model forward overwriting exactly as it happens in the Z80 slot."""
    pos=capacity-len(packed)
    assert pos>=0
    data=bytearray(pos)+packed
    count=bits=dst=0
    def raw():
        nonlocal pos
        pos+=1
        return data[pos-1]
    def bit():
        nonlocal count,bits
        if not count:
            bits=raw()
            count=8
        count-=1
        return bits>>count&1
    def gamma(continued=False):
        v=1
        while v<16 and (continued or not bit()):
            continued=False
            v=2*v+bit()
        return v
    def write(v):
        nonlocal dst
        assert dst<pos,('overlap',dst,pos)
        data[dst]=v
        dst+=1
    assert bit()==int(vm)
    while True:
        if not bit():
            if bit():
                idx=0
                for _ in range(5):idx=2*idx+bit()
                write(alphabet[idx])
            else:write(raw())
            continue
        top=gamma()
        if top==31:break
        tail=raw()
        d=(top-1)*128+(tail>>1)
        length=2 if tail&1 else 1+gamma(True)
        assert 0<d<3840
        if d>=DICTIONARY_BASE:
            length+=1
            offset=d-DICTIONARY_BASE
            assert offset+length<=len(seed)
            for byte in seed[offset:offset+length]:write(byte)
        else:
            assert 0<d<=dst and d<DICTIONARY_BASE
            for _ in range(length):write(data[dst-d])
    assert pos==capacity
    return bytes(data[:dst])

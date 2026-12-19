import zlib, struct, sys
def lire(path):
    b=open(path,'rb').read(); return b[:8]+zlib.decompress(b[8:])
def pushes(u):
    # find ActionPush records within data, return list of (offset_of_value, type, value)
    out=[]; i=0
    while True:
        i=u.find(b'\x96',i)
        if i<0: break
        if i+3>len(u): break
        L=struct.unpack('<H',u[i+1:i+3])[0]; j=i+3; end=j+L; vals=[]; ok=end<=len(u)
        while ok and j<end:
            t=u[j]; j+=1
            if t==0: e=u.find(b'\0',j); vals.append((j,'s',u[j:e])); j=e+1
            elif t==7: vals.append((j,'i',struct.unpack('<i',u[j:j+4])[0])); j+=4
            elif t==6: vals.append((j,'d',u[j:j+8])); j+=8
            elif t==1: vals.append((j,'f',struct.unpack('<f',u[j:j+4])[0])); j+=4
            elif t==5: vals.append((j,'b',u[j])); j+=1
            elif t in (8,): vals.append((j,'c8',u[j])); j+=1
            elif t==9: vals.append((j,'c16',struct.unpack('<H',u[j:j+2])[0])); j+=2
            elif t in (2,3): vals.append((j,'nil',None))
            elif t==4: vals.append((j,'reg',u[j])); j+=1
            else: ok=False
        if ok and j==end: out.append((i,vals)); i=end
        else: i+=1
    return out
if __name__=='__main__':
    u=lire(sys.argv[1])
    for i,v in pushes(u): print(i,[(t,(x[:20] if isinstance(x,bytes) else x)) for _,t,x in v])

HASH = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"
def dec(s):
    h=[HASH.index(c) for c in s]
    return dict(active=(h[0]>>5)&1, los=h[0]&1, grot=(h[1]&0x30)>>4, level=h[1]&15, mov=(h[2]&0x38)>>3,
        ground=((h[0]&0x18)<<6)+((h[2]&7)<<6)+h[3], slope=(h[4]&0x3C)>>2, gflip=(h[4]&2)>>1,
        o1=((h[0]&4)<<11)+((h[4]&1)<<12)+(h[5]<<6)+h[6], o1rot=(h[7]&0x30)>>4, o1flip=(h[7]&8)>>3,
        o2flip=(h[7]&4)>>2, o2int=(h[7]&2)>>1, o2=((h[0]&2)<<12)+((h[7]&1)<<12)+(h[8]<<6)+h[9])
def enc(c):
    g,o1,o2=c['ground'],c['o1'],c['o2']
    h=[0]*10
    h[0]=(c['active']<<5)|((g>>6)&0x18)|((o1>>11)&4)|((o2>>12)&2)|c['los']
    h[1]=(c['grot']<<4)|c['level']
    h[2]=(c['mov']<<3)|((g>>6)&7)
    h[3]=g&63
    h[4]=(c['slope']<<2)|(c['gflip']<<1)|((o1>>12)&1)
    h[5]=(o1>>6)&63; h[6]=o1&63
    h[7]=(c['o1rot']<<4)|(c['o1flip']<<3)|(c['o2flip']<<2)|(c['o2int']<<1)|((o2>>12)&1)
    h[8]=(o2>>6)&63; h[9]=o2&63
    return ''.join(HASH[x] for x in h)
def xy(n):  # grid coords for 15-wide map
    line,r=divmod(n,29)
    return (r*2, line*2) if r<15 else ((r-15)*2+1, line*2+1)

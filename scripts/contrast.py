import sys
def lum(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    c=[x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in c]
    return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]
def cr(a,b):
    la,lb=lum(a),lum(b); hi,lo=max(la,lb),min(la,lb); return (hi+0.05)/(lo+0.05)
def mix(a,b,t):
    a=a.lstrip('#'); b=b.lstrip('#')
    return '#'+''.join('%02X'%round(int(a[i:i+2],16)+(int(b[i:i+2],16)-int(a[i:i+2],16))*t) for i in (0,2,4))
if __name__=='__main__':
    for line in sys.stdin:
        line=line.strip()
        if not line or line.startswith('#'): continue
        *name,fg,bg,need=line.split(); name=' '.join(name)
        r=cr(fg,bg); print(f"{'PASS' if r>=float(need) else 'FAIL'} {r:5.2f} (>= {need}) {name}: {fg} on {bg}")

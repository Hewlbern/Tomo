import re, sys, collections, math
def grams(path, dens):
    feat=None; E=collections.defaultdict(float)
    for line in open(path):
        if line.startswith('; FEATURE:'): feat=line.split(':',1)[1].strip()
        elif line[:3] in ('G1 ','G2 ','G3 '):
            m=re.search(r' E(-?[\d.]+)',line)
            if m and float(m.group(1))>0 and (' X' in line or ' Y' in line): E[feat]+=float(m.group(1))
    a=math.pi*(1.75/2)**2/1000*dens
    return {k:round(v*a,1) for k,v in E.items() if v*a>0.05}
if __name__=='__main__':
    g=grams(sys.argv[1], float(sys.argv[2])); sup=sum(v for k,v in g.items() if k and 'upport' in k)
    print(g, 'support', round(sup,1), 'part', round(sum(g.values())-sup-g.get('Brim',0)-g.get('Prime tower',0),1))

"""Anni letti come si dice in inglese (dal repository shorts-engine)."""
U='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(); D='_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()
def due(n): return U[n] if n<20 else D[n//10]+('-'+U[n%10] if n%10 else '')
def anno(n):   # 1860 -> eighteen sixty, 1905 -> nineteen oh five, 1900 -> nineteen hundred, 2008 -> two thousand eight
    s,r=divmod(n,100)
    if 2000<=n<2010: return 'two thousand'+(' '+U[r] if r else '')
    return due(s)+(' hundred' if r==0 else ' oh '+U[r] if r<10 else ' '+due(r))
def dire(t):   # i sottotitoli tengono le cifre, la voce riceve parole; ogni altra cifra va scritta a parole nel copione
    t=re.sub(r"\b(1[0-9]{3}|20[0-9]{2})s\b",lambda m:re.sub(r'y$','ie',anno(int(m[1])))+'s',t); t=re.sub(r'\b(1[0-9]{3}|20[0-9]{2})\b',lambda m:anno(int(m[1])),t)

# Aligne la base sur le client OFFICIEL 1.50 (textes decompiles). Ecrit officiel.sql et annuler.sql, n'applique rien.
# usage : python -I generer.py data.pkl live.pkl
import pickle,sys,re,os,collections
me,_,_,_,_=pickle.load(open(sys.argv[1],'rb'));d=pickle.load(open(sys.argv[2],'rb'))
H=os.path.dirname(os.path.abspath(__file__));C=collections.Counter;U=me['I']['u']
N={t:{r[0]:r for r in d[t][0]} for t in('monsters','item_template','crafts')};O={t:{r[0]:r for r in d[t][1]} for t in N}
q=lambda s:"'"+str(s).replace('\\','\\\\').replace("'","''")+"'"
do=[];un=[];n=C();ex=collections.defaultdict(list)
def maj(t,id_,ch):  # ch {colonne:(ancien,nouveau)}
    do.append(f"UPDATE {t} SET "+', '.join(f'{k}={q(b)}' for k,(a,b) in ch.items())+f" WHERE id={id_};");un.append(f"UPDATE {t} SET "+', '.join(f'{k}={q(a)}' for k,(a,b) in ch.items())+f" WHERE id={id_};")
# 1. monstres : niveau, PV, PA, PM (uniquement ceux de StarLoco, jamais les creations)
for x,r in N['monsters'].items():
    if x not in O['monsters'] or x not in me['M']: continue
    G=r[4].split('|');P=r[9].split('|');T=r[10].split('|');k=C()
    for i in range(len(G)):
        g=me['M'][x].get(f'g{i+1}')
        if not g or 'lp' not in g or i>=len(P) or i>=len(T) or '@' not in G[i] or ';' not in T[i]: continue
        l,res=G[i].split('@',1);pt=T[i].split(';')
        if g.get('l') and str(g['l'])!=l: G[i]=f"{g['l']}@{res}";k['niveau']+=1
        if g['lp']>0 and str(g['lp'])!=P[i]: P[i]=str(g['lp']);k['PV']+=1
        a=[str(g.get('ap',pt[0])),str(g.get('mp',pt[1]))]
        if a!=pt[:2]: T[i]=';'.join(a+pt[2:]);k['PA/PM']+=1
    ch={c:(r[j],'|'.join(v)) for c,j,v in(('grades',4,G),('pdvs',9,P),('points',10,T)) if r[j]!='|'.join(v)}
    if ch: maj('monsters',x,ch);n['monstres']+=1;[n.update({'monstres '+z:1}) for z in k];ex['m'].append((r[1],{c:(a[:40],b[:40]) for c,(a,b) in ch.items()}))
# 2. objets : bonus de combat de l'equipement ; les autres effets (lie, date...) restent tels quels
BON={110,111,112,115,116,117,118,119,121,122,123,124,125,126,127,128,138,145,152,153,154,155,156,157,160,161,168,169,171,174,175,176,177,178,179,182,186,220,225}|set(range(91,102))|set(range(210,220))|set(range(230,250))
EQ={1,2,3,4,5,6,7,8,9,10,11,16,17,19,20,21,22,82}
hx=lambda z:int(z,16) if re.fullmatch('[0-9a-fA-F]+',z or '') else 0
def dec(s): return [e.split('#') for e in s.split(',') if re.match('[0-9a-fA-F]+#',e)]
def cle(L): return C((112 if hx(e[0])==121 else hx(e[0]),hx(e[1]),max(hx(e[1]),hx(e[2]) if len(e)>2 else 0)) for e in L if hx(e[0]) in BON)
def conv(e):
    e=[z or '0' for z in e];dice=e[-1] if re.fullmatch(r'\d+d\d+\+-?\d+',e[-1]) else None;v=(e[1:-1] if dice else e[1:])+['0']*3
    if hx(e[0])==112: e[0]='79'  # le serveur range les dommages sous 121 (forgemagie comprise)
    return '#'.join([e[0],v[0],v[1],v[2]]+([dice or f'0d0+{hx(v[0])}']))
for x,r in N['item_template'].items():
    if x not in O['item_template'] or r!=O['item_template'][x] or int(r[1]) not in EQ or x not in U or x not in me['ISTA']: continue
    a,b=dec(r[4]),dec(str(me['ISTA'][x]));ca,cb=cle(a),cle(b)
    if ca==cb: continue
    if not cb: n['objets laisses (officiel sans aucun bonus)']+=1;ex['v'].append(r[2]);continue
    new=','.join([conv(e) for e in b if hx(e[0]) in BON]+['#'.join(e) for e in a if hx(e[0]) not in BON])
    if len(new)>300: n['objets trop longs']+=1;continue
    assert cle(dec(new))==cb,(x,new)
    maj('item_template',x,{'statsTemplate':(r[4],new)});n['objets']+=1;ex['o'].append((x,r[2],r[4],new))
# 3. drops : absents chez moi, sans condition de quete, taux officiel x3 (comme la table actuelle)
no={(r[1],r[3]) for r in d['drops'][0]};it=N['item_template'];V=[]
for m,v in me['MD'].items():
    for o,w in v.items():
        if (m,o) in no or m not in N['monsters'] or o not in it or 'sc' in w or 'sr' in w: continue
        if it[o][1]=='24': n['drops quete ecartes']+=1;continue
        t=[w['t'].get(str(i),0) for i in range(5)]
        if max(t)<=0: n['drops taux nul']+=1;continue
        V.append(f"({q(N['monsters'][m][1])},{m},{q(it[o][2])},{o},"+','.join(f'{min(100,3*z):.3f}' for z in t)+",0,'-1',-1)");n['drops']+=1;un.append(f'DELETE FROM drops WHERE monsterId={m} AND objectId={o};')
for i in range(0,len(V),200): do.append('INSERT INTO drops (monsterName,monsterId,objectName,objectId,percentGrade1,percentGrade2,percentGrade3,percentGrade4,percentGrade5,ceil,action,level) VALUES\n'+',\n'.join(V[i:i+200])+';')
# 4. recettes
for x,v in me['CR'].items():
    L=[(str(z['0']),z['1']) for z in v.values()]
    if x not in it or not all(i in it for i,_ in L): continue
    s=';'.join(f'{i}*{c}' for i,c in L);r=N['crafts'].get(x)
    if not r: do.append(f'INSERT INTO crafts (id,craft) VALUES ({x},{q(s)});');un.append(f'DELETE FROM crafts WHERE id={x};');n['recettes ajoutees']+=1
    elif r==O['crafts'].get(x) and C(r[1].strip(';').split(';'))!=C(s.split(';')): maj('crafts',x,{'craft':(r[1],s)});n['recettes corrigees']+=1;ex['r'].append((it[x][2],r[1],s))
open(H+'/officiel.sql','w',encoding='utf-8',newline='\n').write('\n'.join(do)+'\n');open(H+'/annuler.sql','w',encoding='utf-8',newline='\n').write('\n'.join(un)+'\n')
print(dict(n));print('requetes',len(do),'annulation',len(un))
print(ex['m'][:6]);print('SANS BONUS',ex['v'][:30])
for e in ex['o']:
    if e[0] in('6988','8272','8411','8415','1144','9198','5640'): print(e)
print(ex['r'][:8]);print('sample',V[::max(1,len(V)//8)])

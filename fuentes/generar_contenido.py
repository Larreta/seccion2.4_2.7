from pathlib import Path
import json,re,html,math,copy,itertools
import sympy as s
from PIL import Image
P=Path(__file__).resolve().parent.parent;ROOT=P.parent
def original(f):
 source=ROOT/'upload'/f
 return source if source.exists() else P/'enunciados'/re.sub(r'[^A-Za-z0-9.-]','_',f)
Q=s.Rational
M=lambda a:s.Matrix(a)
def st(x):return str(x)
def arr(a):return [[str(x) for x in row] for row in M(a).tolist()]
def vec(a):return [str(x) for x in list(M(a))]
def esc(x):return html.escape(str(x))
def mathcell(v):
 v=str(v).replace('sqrt(2)','√2').replace('sqrt(3)','√3')
 if '/' in v:
  a,b=v.split('/',1);return '<span class="fraction"><span>'+esc(a)+'</span><span>'+esc(b)+'</span></span>'
 return esc(v)
def hm(a):return '<figure class="plain-matrix"><div class="plain-brackets"><table>'+''.join('<tr>'+''.join('<td>'+mathcell(x)+'</td>' for x in r)+'</tr>' for r in M(a).tolist())+'</table></div></figure>'
def newstep(t,b='',A=None):return dict(titulo=t,texto=b,html=hm(A) if A is not None else '',matrix=arr(A) if A is not None else None,inciso=(re.search(r'Inciso \(([a-z])\)',t).group(1) if re.search(r'Inciso \(([a-z])\)',t) else None))
def rrefsteps(A,b,title='Resolver el sistema'):
 A=M(A);B=M(b);T=A.row_join(B);out=[newstep(title,'Se escribe la matriz aumentada. Cada operación modifica toda la fila, incluido el término independiente.',T)];pivotrow=0
 for col in range(A.cols):
  piv=next((i for i in range(pivotrow,T.rows) if T[i,col]!=0),None)
  if piv is None:continue
  if piv!=pivotrow:
   T.row_swap(piv,pivotrow);out.append(newstep(f'Intercambiar F{piv+1} y F{pivotrow+1}','Cambiar el orden de las ecuaciones conserva el conjunto de soluciones.',T))
  a=T[pivotrow,col]
  if a!=1:
   T.row_op(pivotrow,lambda v,j:v/a);out.append(newstep(f'F{pivotrow+1} ← F{pivotrow+1} / ({a})','Se divide cada entrada de la fila por el pivote para convertirlo en 1.',T))
  for i in range(T.rows):
   if i==pivotrow or T[i,col]==0:continue
   a=T[i,col];row=list(T.row(pivotrow));T.row_op(i,lambda v,j:v-a*row[j]);out.append(newstep(f'F{i+1} ← F{i+1} − ({a})F{pivotrow+1}','Se resta el múltiplo indicado a cada entrada de la fila. Así se elimina la entrada de esta columna.',T))
  pivotrow+=1
  if pivotrow==T.rows:break
 return out,T
E=[]
sources={'2.4':'image(20261206-034802).webp','2.5':'image(20261206-034936).webp','2.6':'image(20261206-035451).webp','2.7':'image(20261206-035802).webp'}
for f in sources.values():
 name=re.sub(r'[^A-Za-z0-9.-]','_',f);(P/'enunciados'/name).write_bytes(original(f).read_bytes())
def add(sec,n,title,statement,steps,result,kind='Didácticos',lab=None,system='',images=None,code=None):
 id=sec+'-'+str(n);imgs=images or [sources[sec]];paths=[]
 for f in imgs:
  name=re.sub(r'[^A-Za-z0-9.-]','_',f);(P/'enunciados'/name).write_bytes(original(f).read_bytes());paths.append('enunciados/'+name)
 d=dict(clave=id,id=str(n).replace('ML','ML.').replace('T','T.'),seccion=sec,titulo=title,enunciado=statement,pasos=steps,resultado=result,kind=kind,teorico=kind=='Teóricos',sistemahtml=system,sourceImages=paths,kolman=True,source={'lab':'new'},lab=lab)
 if code:
  filename='seccion_'+sec.replace('.','_')+'_'+str(n)+'.m';d.update(codigo_matlab=code,archivo_matlab=filename);(P/'matlab'/filename).write_text('% '+id+' '+title+'\n'+code)
 E.append(d);return d
# Circuit models. Unknown directions are declared explicitly, independent of any implicit arrow convention.
circuits=[
(1,['I1: e→a','I2: a→b','I3: a→c','I4: d→c','I5: c→e'],[[1,-1,-1,0,0],[0,1,1,1,-1],[0,3,0,0,1],[0,0,2,0,1],[0,0,0,4,1]],[0,0,40,30,20],['I1−I2−I3=0 (nodo a)','I2+I3+I4−I5=0 (nodo c)','3I2+I5=40 (Vb=40 V, Ve=0 V)','2I3+I5=30 (Va=30 V)','4I4+I5=20 (Vd=20 V)']),
(2,['I1: b→a','I2: b→c','I3: b→f','I4: d→c','I5: c→f'],[[1,1,1,0,0],[0,-1,0,-1,1],[0,0,5,0,0],[0,2,0,0,6],[0,0,0,1,6]],[0,0,20,20,40],['I1+I2+I3=0 (nodo b)','−I2−I4+I5=0 (nodo c)','5I3=20 (resistor diagonal)','2I2+6I5=20 (malla izquierda)','I4+6I5=40 (malla derecha)']),
(3,['I1: f→c','I2: b→c','I3: c→d','I4: f→d','I5: e→f'],[[1,1,-1,0,0],[0,10,0,0,0],[0,0,20,0,0],[0,0,0,40,0],[0,0,-1,-1,1]],[0,-100,300,200,0],['I1+I2−I3=0','10I2=−100','20I3=100+200','40I4=200','I5−I3−I4=0']),
(4,['I1: b→a','I2: b→e','I3: e→d','I4: b→c','I5: d→b'],[[3,0,0,0,0],[0,5,0,0,0],[0,0,0,4,0],[-1,-1,1,0,0],[0,0,-1,-1,1]],[150,300,300,0,0],['3I1=300−150','5I2=300','4I4=300','I3−I1−I2=0','I5−I3−I4=0']),
(5,['I1: b→a','I2: c→d','E: Vc−Vd'],[[1,1,0],[4,0,0],[0,5,1]],[13,20,80],['I1+I2=13 (corriente central dada)','(3+1)I1=80−60','(2+3)I2+E=80']),
(6,['I1: a→h','I2: c→b','I3: f→c','E2: Vb−Vg','E3: Vc−Vf','R'],[[1,0,0,0,0,0],[-1,1,0,0,0,0],[0,0,1,0,0,0],[-5,0,0,1,0,0],[0,-2,0,-1,1,0],[0,0,0,0,1,-10]],[2,3,15,10,0,0],['I1=5−3 (nodo g)','I2−I1=3 (nodo b)','I3=5+10 (nodo f)','E2−5I1=10','E3−E2−2I2=0','E3−10R=0']),
(7,['I1: f→a','I2: c→b','I3: b→e','I4: d→e','E: Vc−Ve','R'],[[0,1,0,0,0,0],[0,0,1,1,0,0],[0,0,4,-3,0,0],[1,1,-1,0,0,0],[0,-2,-4,0,1,0],[0,-2,0,0,0,28]],[14,42,0,0,0,0],['I2=42−28 (nodo c)','I3+I4=42 (nodo e)','4I3−3I4=0 (ramas entre los mismos nodos)','I1+I2−I3=0','E−2I2−4I3=0','28R−2I2=0']),
(8,['I1: b→a','I2: d→c','I3: f→g','I4: misma rama f→g','E1: Vb−Va','E2: Ve−Vh'],[[-1,1,0,0,0,0],[0,0,1,-1,0,0],[1,0,0,1,0,0],[0,2,-8,0,0,0],[5,0,-10,0,1,0],[0,-2,-10,0,0,1]],[19,0,50,-152,0,0],['I2−I1=19 (nodo b)','I3−I4=0 (misma rama)','I1+I4=50 (nodo g)','2I2=8(I3−19) (ramas superiores)','E1=10I3−5I1','E2=10I3+2I2'])]
img=Image.open(original(sources['2.4']))
boxes={1:(14,65,320,245),2:(14,247,320,424),3:(14,426,320,605),4:(14,609,320,813),5:(327,65,643,245),6:(327,248,643,424),7:(327,426,643,605),8:(327,610,643,813)}
for n,names,A,b,eq in circuits:
 A=M(A);b=M(b);x=A.inv()*b;assert A*x==b
 path=f'enunciados/circuito_{n}.png';img.crop(boxes[n]).save(P/path)
 steps=[newstep('Leer polaridades y fijar sentidos','Las flechas que se indican aquí son la convención elegida para las incógnitas. Un valor negativo significa que la corriente real circula en el sentido contrario. '+ '; '.join(names)),newstep('Aplicar Kirchhoff y Ohm','En un nodo, suma de corrientes entrantes = salientes. En una rama resistiva, V=RI. Para una fuente, la polaridad +/− fija el salto de potencial.'),newstep('Construir cada ecuación','; '.join(eq))]
 rr,red=rrefsteps(A,b);steps+=rr
 result='; '.join(name.split(':')[0]+ ' = '+str(val)+(' Ω' if name=='R' else ' V' if name.startswith('E') else ' A') for name,val in zip(names,x))+'.'
 steps+=[newstep('Interpretar las corrientes y valores',result),newstep('Comprobar todas las ecuaciones','A·x−b = '+str(list(A*x-b))+'. El residuo nulo verifica simultáneamente las ecuaciones del circuito.')]
 add('2.4',n,'Corrientes del circuito' if n<=4 else 'Valores desconocidos del circuito',('Determine las corrientes desconocidas' if n<=4 else 'Determine los valores desconocidos')+f' del circuito {n}. Use las polaridades y datos que aparecen en la figura.',steps,result,lab=dict(type='linear',cases=[dict(label='Circuito '+str(n),A=arr(A),b=arr(b),variables=names,units=['Ω' if name=='R' else 'V' if name.startswith('E') else 'A' for name in names])],image=path),system=f'<img class="circuit-source" src="{path}" alt="Circuito {n} del enunciado">')
# General Markov/economic helpers.
def columnsteps(A,label):
 A=M(A);sums=[sum(A.col(j)) for j in range(A.cols)];nonnegative=all(v>=0 for v in A);valid=A.rows==A.cols and nonnegative and all(v==1 for v in sums)
 return [newstep('Inciso '+label+': datos','',A),newstep('Comprobar signos y columnas','Entradas no negativas: '+str(nonnegative)+'. Sumas de columnas: '+str(sums)+'.'),newstep('Conclusión '+label,'Sí cumple el criterio.' if valid else 'No cumple: '+('hay entradas negativas. ' if not nonnegative else '')+('no todas las columnas suman 1.' if any(v!=1 for v in sums) else 'la matriz no es cuadrada.'))],valid

def stationary(T):
 T=M(T);n=T.rows;A=(s.eye(n)-T).col_join(s.ones(1,n));b=s.zeros(n+1,1);b[n]=1;sol=list(s.linsolve((A,b)));return A,b,M(sol[0])
def positivepower(T,maxk=12):
 T=M(T)
 for k in range(1,maxk+1):
  if all(x>0 for x in T**k):return k
 return None

def markovlab(cases,mode='iterate',k=3):return dict(type='markov',cases=[dict(label=c.get('label','T'),A=arr(c['A']),x=vec(c.get('x',[1]+[0]*(M(c['A']).rows-1))),k=c.get('k',k)) for c in cases],mode=mode)
def msolve(sec,n,title,T,x=None,k=3,statement='',extra=None,kind='Didácticos',images=None,code=None):
 T=M(T);x=M(x or [1]+[0]*(T.rows-1));steps=[newstep('Datos de la transición','tᵢⱼ es la probabilidad de llegar al estado i desde el estado j. Los vectores se multiplican por la derecha.',T),newstep('Estado inicial','Se conserva toda la precisión en los cálculos; los decimales mostrados son aproximaciones.',x)]
 for r in range(1,k+1):
  old=T**(r-1)*x;new=T*old
  steps.append(newstep(f'Periodo {r}: calcular T·x({r-1})','Cada coordenada se obtiene multiplicando una fila de T por la columna del estado anterior.'))
  for i in range(T.rows):steps.append(newstep(f'Coordenada {i+1} del periodo {r}',' + '.join(f'({T[i,j]})({old[j]})' for j in range(T.cols))+f' = {new[i]} ≈ {float(new[i]):.3f}.'))
  steps.append(newstep(f'Vector x({r})','La suma de componentes es '+str(sum(new))+'.',new))
 A,b,u=stationary(T);kp=positivepower(T)
 steps+=[newstep('Regularidad',f'T^{kp} tiene todas sus entradas positivas; por tanto T es regular.' if kp else 'No se afirma regularidad: se analiza por separado la estructura de sus potencias.',T**kp if kp else T)]
 rr,_=rrefsteps(A,b,'Resolver (I−T)u=0 con suma(u)=1');steps+=rr;steps.append(newstep('Estado estacionario','T·u=u y suma(u)=1.',u))
 if extra:steps+=extra
 result='; '.join(f'x({r})={list(T**r*x)} ≈ '+str([round(float(v),3) for v in T**r*x]) for r in range(1,k+1))+f'; u={list(u)}.'
 return add(sec,n,title,statement,steps,result,kind,markovlab([dict(A=T,x=x)],k=k),hm(T),images,code)
T1=[[[Q(3,10),Q(7,10)],[Q(4,10),Q(6,10)]],[[Q(2,10),Q(3,10),Q(1,10)],[Q(8,10),Q(5,10),Q(7,10)],[0,Q(2,10),Q(2,10)]],[[Q(55,100),Q(33,100)],[Q(45,100),Q(67,100)]],[[Q(3,10),Q(4,10),Q(2,10)],[Q(2,10),0,Q(8,10)],[Q(1,10),Q(3,10),Q(6,10)]]]
steps=[];answers=[]
for i,A in enumerate(T1):ss,v=columnsteps(A,'('+chr(97+i)+')');steps+=ss;answers.append(chr(97+i)+': '+('sí' if v else 'no'))
add('2.5',1,'Matrices de transición','Determine cuáles de las matrices (a)–(d) del enunciado pueden ser matrices de transición de un proceso de Markov. Se usa la convención por columnas.',steps,'; '.join(answers)+'.',lab=markovlab([dict(label='('+chr(97+i)+')',A=A) for i,A in enumerate(T1)],'check'))
V2=[[Q(1,2),Q(1,3),Q(2,3)],[0,1,0],[Q(1,4),Q(1,6),Q(1,3),Q(1,4)],[Q(1,5),Q(2,5),Q(1,10),Q(2,10)]]
steps=[];answers=[]
for i,v in enumerate(V2):ok=all(x>=0 for x in v) and sum(v)==1;steps.append(newstep('Inciso ('+chr(97+i)+')',f'Componentes no negativas. Suma = '+ ' + '.join(map(str,v))+' = '+str(sum(v))+'. '+('Sí es vector de probabilidad.' if ok else 'No es vector de probabilidad.'),M(v)));answers.append(chr(97+i)+': '+('sí' if ok else 'no'))
add('2.5',2,'Vectores de probabilidad','Determine cuáles de los vectores (a)–(d) son vectores de probabilidad: entradas no negativas y suma 1.',steps,'; '.join(answers)+'.',lab=dict(type='checkvector',cases=[dict(label='('+chr(97+i)+')',x=vec(v)) for i,v in enumerate(V2)]))
for n,A,family in [(3,[[Q(7,20),Q(4,10),Q(3,10)],[Q(3,10),Q(4,10),Q(5,10)],[Q(7,20),Q(2,10),Q(2,10)]],'Primera columna: a₁₁=α y a₃₁=7/10−α, con 0≤α≤7/10. Además a₂₂=2/5 y a₃₃=1/5.'),(4,[[Q(2,10),Q(1,10),Q(3,10)],[Q(3,10),Q(4,10),Q(5,10)],[Q(5,10),Q(5,10),Q(2,10)]],'a₃₁=1/2, a₃₃=1/5; en la columna 2, a₂₂=β y a₃₂=9/10−β, con 0≤β≤9/10.')]:
 add('2.5',n,'Completar una matriz de Markov','Complete las casillas vacías de la matriz del ejercicio '+str(n)+'. Puede haber más de una solución.',[newstep('Condiciones','Cada columna debe sumar 1 y todas las entradas deben ser no negativas.'),newstep('Familia de soluciones',family),newstep('Una elección válida','La matriz siguiente es una solución; no es la única.',A),newstep('Verificación','Sumas de columnas: '+str([sum(M(A).col(j)) for j in range(3)])+'.')],family,lab=markovlab([dict(A=A)],'check'))
msolve('2.5',5,'Evolución de dos estados',[[Q(7,10),Q(4,10)],[Q(3,10),Q(6,10)]],[1,0],statement='Para T=[[0.7,0.4],[0.3,0.6]] y x(0)=(1,0)ᵀ: (a) calcule x(1), x(2), x(3) con tres decimales; (b) pruebe regularidad y halle el estado estacionario.')
msolve('2.5',6,'Evolución de tres estados',[[0,Q(1,5),0],[0,Q(3,10),Q(3,10)],[1,Q(1,2),Q(7,10)]],[0,1,0],statement='Para la matriz del ejercicio y x(0)=(0,1,0)ᵀ: (a) calcule los tres primeros estados con tres decimales; (b) pruebe regularidad y halle el estado estacionario.')
T7=[[[0,Q(1,2)],[1,Q(1,2)]],[[Q(1,2),0,0],[0,1,Q(1,2)],[Q(1,2),0,Q(1,2)]],[[1,Q(1,3),0],[0,Q(1,3),1],[0,Q(1,3),0]],[[Q(1,4),Q(3,5),Q(1,2)],[Q(1,2),0,0],[Q(1,4),Q(2,5),Q(1,2)]]]
steps=[];ans=[]
for i,T in enumerate(T7):
 k=positivepower(T);steps.append(newstep('Inciso ('+chr(97+i)+')','',T))
 if k:steps.append(newstep('Potencia positiva',f'T^{k} tiene todas las entradas >0: sí es regular.',M(T)**k))
 else:steps.append(newstep('Cero persistente','No es regular. En (b), el estado 2 es absorbente y (Tⁿ)₁₂=0. En (c), el estado 1 es absorbente y (Tⁿ)₂₁=0. Estos ceros permanecen para todo n≥1.'))
 ans.append(chr(97+i)+': '+('regular' if k else 'no regular'))
add('2.5',7,'Regularidad de transiciones','Determine cuáles de las cuatro matrices del ejercicio 7 son regulares.',steps,'; '.join(ans)+'.',lab=markovlab([dict(label='('+chr(97+i)+')',A=T) for i,T in enumerate(T7)],'check'))
T8=[[[Q(1,2),1],[Q(1,2),0]],[[Q(2,5),Q(1,5)],[Q(3,5),Q(4,5)]],[[Q(1,3),1,Q(1,2)],[Q(1,3),0,Q(1,4)],[Q(1,3),0,Q(1,4)]],[[Q(3,10),Q(1,10),Q(4,10)],[Q(2,10),Q(4,10),0],[Q(5,10),Q(5,10),Q(6,10)]]]
steps=[];ans=[]
for i,T in enumerate(T8):
 k=positivepower(T);A,b,u=stationary(T);steps += [newstep('Inciso ('+chr(97+i)+')',f'T^{k}>0; es regular y sus estados convergen al único vector estacionario.',M(T)**k)]+rrefsteps(A,b,'Calcular u en el inciso ('+chr(97+i)+')')[0]+[newstep('Límite','T·u=u; suma(u)=1.',u)];ans.append(chr(97+i)+': u='+str(list(u)))
add('2.5',8,'Existencia de equilibrio','Demuestre que cada matriz de transición del ejercicio 8 alcanza un estado de equilibrio.',steps,'; '.join(ans)+'.',lab=markovlab([dict(label='('+chr(97+i)+')',A=T) for i,T in enumerate(T8)],'stationary'))
T9=M([[Q(1,2),0],[Q(1,2),1]])
add('2.5',9,'Equilibrio sin regularidad','Sea T=[[1/2,0],[1/2,1]]. (a) Demuestre que no es regular. (b) Demuestre que Tⁿx→(0,1)ᵀ para cualquier vector de probabilidad x.',[newstep('Inciso (a): estructura triangular','La entrada (1,2) de toda potencia es cero; ninguna potencia tiene todas sus entradas positivas.'),newstep('Potencia general','Por inducción: Tⁿ=[[2^(−n),0],[1−2^(−n),1]]. Base n=1 inmediata. Multiplicar esta expresión por T produce el mismo patrón con n+1.'),newstep('Inciso (b): aplicar al estado','Para x=(a,b)ᵀ, con a,b≥0 y a+b=1, Tⁿx=(2^(−n)a,(1−2^(−n))a+b)ᵀ. Como 2^(−n)→0, el límite es (0,1)ᵀ.'),newstep('Unicidad','Resolver Tu=u impone u₁=0; al normalizar, u₂=1. Equilibrio único no implica regularidad.')],'No es regular. Para todo estado inicial de probabilidad el límite es (0,1)ᵀ.',lab=markovlab([dict(A=T9,x=[1,0])]))
T10=[[[Q(1,3),Q(1,2)],[Q(2,3),Q(1,2)]],[[Q(3,10),Q(1,10)],[Q(7,10),Q(9,10)]],[[Q(1,4),Q(1,2),Q(1,3)],[0,Q(1,2),Q(2,3)],[Q(3,4),0,0]],[[Q(4,10),0,Q(1,10)],[Q(2,10),Q(5,10),Q(3,10)],[Q(4,10),Q(5,10),Q(6,10)]]]
steps=[];ans=[]
for i,T in enumerate(T10):
 A,b,u=stationary(T);steps+=[newstep('Inciso ('+chr(97+i)+')','Resolver (I−T)u=0 y suma(u)=1.',T)]+rrefsteps(A,b)[0]+[newstep('Verificar u','T·u−u=0 y suma(u)=1.',u)];ans.append(chr(97+i)+': '+str(list(u)))
add('2.5',10,'Vectores estacionarios','Determine el vector de estado estacionario de cada matriz regular del ejercicio 10.',steps,'; '.join(ans)+'.',lab=markovlab([dict(label='('+chr(97+i)+')',A=T) for i,T in enumerate(T10)],'stationary'))
msolve('2.5',11,'Elección entre las puertas A y B',[[Q(3,10),Q(4,10)],[Q(7,10),Q(6,10)]],[Q(1,2),Q(1,2)],statement='Una rata elige A o B. Inicialmente cada puerta tiene probabilidad 1/2. Después de A, repite A con probabilidad 0.3; después de B, repite B con probabilidad 0.6. (a) Construya T. (b) Halle la probabilidad de A el jueves, tres días después del lunes inicial. (c) Halle el estado estacionario.')
T12=M([[Q(3,5),Q(1,4)],[Q(2,5),Q(3,4)]]);x12=M([Q(2,5),Q(3,5)]);y12=T12*x12
add('2.5',12,'Suscripciones a una revista','Se suscribe de nuevo el 60% de quienes ya estaban suscritos y el 25% de quienes no lo estaban. (a) Construya T usando estados suscrito/no suscrito. (b) Si en la carta anterior se suscribió el 40%, ¿qué porcentaje se espera ahora?',[newstep('Inciso (a): interpretar columnas','Columna 1: suscrito→(0.60,0.40). Columna 2: no suscrito→(0.25,0.75).',T12),newstep('Inciso (b): estado anterior','x=(0.40,0.60)ᵀ.',x12),newstep('Multiplicar','Primera componente = 0.60·0.40+0.25·0.60=0.39. Segunda =0.40·0.40+0.75·0.60=0.61.',y12),newstep('Interpretación','Se espera que el 39% de los destinatarios soliciten suscripción en la carta actual.')],'T=[[0.60,0.25],[0.40,0.75]]; nueva proporción suscrita: 39%.',lab=markovlab([dict(A=T12,x=x12,k=1)]),images=['image(20261206-035002).webp'])
add('2.5','T1','¿La transpuesta también es Markov?','¿La transpuesta de una matriz de transición de una cadena de Markov también es matriz de transición? Explique.',[newstep('Criterio por columnas','T tiene entradas no negativas y columnas de suma 1. Al transponer, las columnas de Tᵀ son las filas de T.'),newstep('Contraejemplo','T=[[0.7,0.4],[0.3,0.6]] es Markov. En Tᵀ, las columnas suman 1.1 y 0.9; por tanto Tᵀ no es Markov.',M([[Q(7,10),Q(3,10)],[Q(4,10),Q(6,10)]])),newstep('Condición exacta','Tᵀ es Markov si y sólo si también todas las filas de T suman 1. En ese caso T es doblemente estocástica.')],'No en general. Sí exactamente cuando T es doblemente estocástica.','Teóricos',markovlab([dict(label='T',A=[[Q(7,10),Q(4,10)],[Q(3,10),Q(6,10)]]),dict(label='T transpuesta',A=[[Q(7,10),Q(3,10)],[Q(4,10),Q(6,10)]])],'check'),images=['image(20261206-035047).webp'])
weather=M([[Q(67,100),Q(1,2)],[Q(33,100),Q(1,2)]]);market=M([[Q(1,2),Q(3,5),Q(2,5)],[Q(1,4),Q(3,10),Q(3,10)],[Q(1,4),Q(1,10),Q(3,10)]])
for n,T,x in [(1,weather,[1,0]),(2,market,[Q(1,10),Q(3,10),Q(3,5)])]:
 code='T='+s.octave_code(T)+';\nx='+s.octave_code(M(x))+';\nfor k=1:5\n y=T^k*x; fprintf("k=%d\\n",k); disp(y); assert(abs(sum(y)-1)<1e-12);\nend\n'
 d=msolve('2.5','ML'+str(n),'Estados con MATLAB · ejemplo '+str(n+2),T,x,k=5,statement=('Verifique los estados de los periodos 1 a 5 del ejemplo 3. Se usa la matriz impresa T=[[0.67,0.5],[0.33,0.5]] y x(0)=(1,0)ᵀ.' if n==1 else 'En el ejemplo 4, cambie x(0) a (0.1,0.3,0.6)ᵀ y determine x(5). La matriz del ejemplo se incluye en los datos.'),kind='MATLAB',images=['image(20261206-035117).webp'],code=code)
 if n==1:d['pasos'].append(newstep('Precisión y redondeo del libro','T^k se calcula sin redondear estados intermedios. Con la matriz impresa, x(5)≈(0.602,0.398)ᵀ a tres decimales. Redondear a cada paso puede dar los números aproximados distintos que aparecen en el ejemplo. La matriz original del modelo, antes de aproximar 2/3 y 1/3, produce otra sucesión próxima.'))
ML3=[[[Q(2,3),Q(1,3),Q(1,2)],[Q(1,3),Q(1,3),Q(1,4)],[0,Q(1,3),Q(1,4)]],[[Q(5,10),Q(6,10),Q(7,10)],[Q(3,10),Q(2,10),Q(3,10)],[Q(1,10),Q(2,10),0]],[[Q(66,100),Q(25,100),Q(125,1000)],[Q(33,100),Q(25,100),Q(625,1000)],[0,Q(50,100),Q(250,1000)]]]
steps=[];ans=[]
for i,A in enumerate(ML3):ss,v=columnsteps(A,'('+chr(97+i)+')');steps+=ss;ans.append(chr(97+i)+': '+('sí' if v else 'no'))
code='As={'+', '.join(s.octave_code(M(A)) for A in ML3)+'};\nfor k=1:numel(As)\n T=As{k}; disp(sum(T,1)); disp(all(T(:)>=0) && all(abs(sum(T,1)-1)<1e-12));\nend\n'
add('2.5','ML3','Comprobar columnas con sum','Explique qué hace sum en una matriz m×n y úselo para decidir cuáles de las matrices dadas son Markov.',[newstep('Acción de sum','sum(A), o sum(A,1), devuelve un vector fila con las sumas de las columnas. Además debe comprobarse que la matriz sea cuadrada y no tenga entradas negativas.')]+steps,'; '.join(ans)+'.','MATLAB',markovlab([dict(label='('+chr(97+i)+')',A=A) for i,A in enumerate(ML3)],'check'),images=['image(20261206-035117).webp'],code=code)
# 2.6 closed exchange model versus productive open model.
A61=[[[Q(1,3),0,1],[Q(2,3),1,0],[Q(1,2),-Q(1,2),0]],[[Q(1,2),Q(1,3),Q(3,4)],[Q(1,2),Q(1,3),Q(1,4)],[0,Q(1,3),0]],[[Q(1,3),-Q(2,3),Q(1,2)],[Q(2,3),Q(2,3),Q(1,2)],[0,1,0]],[[1,Q(1,4),Q(5,6)],[0,Q(1,4),Q(1,6)],[0,Q(1,2),0]]]
steps=[];ans=[]
for i,A in enumerate(A61):ss,v=columnsteps(A,'('+chr(97+i)+')');steps+=ss;ans.append(chr(97+i)+': '+('sí' if v else 'no'))
add('2.6',1,'Matrices de intercambio','Determine cuáles de las matrices dadas tienen entradas no negativas y columnas de suma 1.',steps,'; '.join(ans)+'.',lab=markovlab([dict(label='('+chr(97+i)+')',A=A) for i,A in enumerate(A61)],'check'))
exchange=[[[Q(1,3),Q(2,3),0],[Q(1,3),0,Q(1,4)],[Q(1,3),Q(1,3),Q(3,4)]],[[Q(1,2),1,Q(2,3)],[0,0,0],[Q(1,2),0,Q(1,3)]],[[0,Q(1,3),1],[Q(1,6),Q(1,6),0],[Q(5,6),Q(1,2),0]],[[Q(2,5),Q(1,3),Q(1,2)],[Q(2,5),Q(1,3),Q(1,2)],[Q(1,5),Q(1,3),0]],[[Q(1,4),Q(2,5),Q(1,2)],[Q(1,2),Q(1,5),Q(1,2)],[Q(1,4),Q(2,5),0]]]
for n,A in enumerate(exchange,2):
 A=M(A);coef,b,p=stationary(A);basis=(s.eye(3)-A).nullspace()[0];basis=basis if all(v>=0 for v in basis) else -basis;scale=s.ilcm(*[v.q for v in basis]);base=basis*scale
 rr,_=rrefsteps(coef,b);result='p=t·'+str(list(base))+', t>0. Una normalización posible es '+str(list(p))+'.'
 statement='Determine p≥0, no nulo, que satisfaga (I−A)p=0 para la matriz dada.'
 extra=[]
 if n==5:statement='El agricultor consume 2/5 del alimento, 1/3 de la habitación y 1/2 del vestido; el carpintero consume las mismas fracciones; el sastre consume 1/5 del alimento, 1/3 de la habitación y nada de vestido. Construya la matriz de intercambio y determine p≥0 no nulo con Ap=p.';extra=[newstep('Construir A','Aquí las filas son consumidores (agricultor, carpintero, sastre) y las columnas, bienes consumidos (alimento, habitación, vestido).',A)]
 if n==6:statement='Tres países gastan sus ingresos según las fracciones del enunciado. Determine sus ingresos en equilibrio. No se proporciona un ingreso total.';extra=[newstep('Construir A de comercio','La columna j distribuye el ingreso del país j entre los países proveedores i. Por eso A tiene columnas de suma 1.',A),newstep('Escala de los ingresos','Sin fijar el ingreso total sólo se determinan proporciones, no cantidades monetarias absolutas.')]
 steps=extra+[newstep('Ecuación de equilibrio','Ap=p equivale a (I−A)p=0. Se agrega p₁+p₂+p₃=1 sólo para escoger una escala.',A)]+rr+[newstep('Familia e interpretación',result),newstep('Verificar','A·p−p = '+str(list(A*p-p))+'. Las componentes son no negativas y la suma normalizada es 1.')]
 add('2.6',n,'Precios relativos' if n<6 else 'Ingresos de tres países',statement,steps,result,lab=dict(type='linear',cases=[dict(label='Equilibrio normalizado',A=arr(coef),b=arr(b),variables=['p1','p2','p3'],units=['','',''])]),system=hm(A) if n<5 else '',images=['image(20261206-035451).webp','image(20261206-035516).webp'] if n==6 else None)
Cs=[[[Q(1,2),Q(1,3),0],[0,Q(2,3),0],[1,0,2]],[[0,Q(2,3),0],[Q(1,2),0,0],[0,Q(1,4),0]],[[0,Q(1,3),Q(1,2)],[Q(1,2),0,Q(1,4)],[Q(1,4),Q(1,3),0]],[[0,Q(1,3),Q(1,3)],[Q(1,4),0,Q(1,6)],[Q(1,3),Q(2,3),0]]]
for n,C in enumerate(Cs,7):
 C=M(C);B=s.eye(3)-C;inv=B.inv();ok=all(v>=0 for v in inv);steps=[newstep('Criterio de productividad','C es productiva si I−C es invertible y (I−C)⁻¹ tiene todas sus entradas no negativas.',C),newstep('Restar a la identidad','Se calcula I−C entrada por entrada.',B)]+rrefsteps(B,s.eye(3),'Obtener la inversa mediante [I−C | I]')[0]+[newstep('Inspeccionar la inversa','Todas las entradas son no negativas.' if ok else 'La inversa contiene entradas negativas, por lo que no satisface el criterio.',inv),newstep('Conclusión','Sí es productiva.' if ok else 'No es productiva.')]
 add('2.6',n,'Productividad del modelo abierto','Determine si la matriz de consumo C del ejercicio '+str(n)+' es productiva.',steps,'Sí es productiva.' if ok else 'No es productiva.',lab=dict(type='inverse',cases=[dict(label='I−C',A=arr(B),productivity=True)]),system=hm(C),images=['image(20261206-035516).webp'])
add('2.6','T1','Si Ap≤p, entonces Ap=p','En un modelo de intercambio, demuestre que Ap≤p implica Ap=p.',[newstep('Hipótesis','A tiene entradas no negativas y cada columna suma 1. La desigualdad es componente a componente.'),newstep('Conservar la suma','Sea 1ᵀ=(1,…,1). La suma por columnas da 1ᵀA=1ᵀ. Por tanto 1ᵀAp=1ᵀp.'),newstep('Examinar las diferencias','Defina d=p−Ap≥0. Entonces suma(d)=1ᵀp−1ᵀAp=0.'),newstep('Conclusión formal','Una suma finita de números no negativos sólo puede ser cero si cada uno es cero. Por ello d=0 y Ap=p.')],'Ap≤p y columnas de suma 1 implican Ap=p.','Teóricos',lab=dict(type='proof',cases=[dict(label='Ejemplo ilustrativo',A=arr(exchange[0]),x=vec(stationary(exchange[0])[2]))]),images=['image(20261206-035554).webp'])
# 2.7 Haar average/difference transform, not the orthonormal variant.
def haar(n):
 H=s.zeros(n)
 for i in range(n//2):H[i,2*i]=H[i,2*i+1]=Q(1,2);H[n//2+i,2*i]=Q(1,2);H[n//2+i,2*i+1]=-Q(1,2)
 return H
def stages(n):
 out=[];m=n
 while m>=2:out.append(s.diag(haar(m),s.eye(n-m)));m//=2
 return out
signals=[[87,81,62,64],[27,19,5,8],[87,81,62,64,76,78,68,54],[1,-6,-1,5,2,-4,-1,-3]]
for n,v in enumerate(signals,1):
 V=M(v);As=stages(len(v));W=s.eye(len(v));steps=[newstep('Datos originales','La transformación usa promedios (a+b)/2 y detalles (a−b)/2; no usa factores 1/√2.',V)];z=V
 for i,A in enumerate(As,1):
  old=z;z=A*old;W=A*W;steps.append(newstep('Etapa A'+str(i),'Se transforma la parte de promedios y se conservan los detalles ya calculados.',A))
  for j in range(len(v)):steps.append(newstep(f'A{i}: coordenada {j+1}',' + '.join(f'({A[j,k]})({old[k]})' for k in range(len(v)) if A[j,k]!=0)+f' = {z[j]}.'))
  steps.append(newstep('Vector tras A'+str(i),'La primera entrada final es el promedio y las restantes son detalles.',z))
 threshold={2:3,4:2}.get(n);reconstructed=None
 if threshold is not None:
  comp=M([z[0]]+[0 if abs(x)<threshold else x for x in list(z)[1:]]);reconstructed=W.inv()*comp
  steps += [newstep('Aplicar umbral ε='+str(threshold),'Se conserva siempre el promedio. Sólo se anula un detalle si |d|<ε; la igualdad |d|=ε se conserva.',comp),newstep('Reconstruir la wavelet','Se invierte el orden: ṽ=A1⁻¹A2⁻¹…u_comprimido.',reconstructed),newstep('Error de reconstrucción','ṽ−v='+str(list(reconstructed-V))+'. Error máximo absoluto='+str(max(abs(x) for x in reconstructed-V))+'.')]
 result='Promedio final='+str(z[0])+ '; detalles='+str(list(z)[1:])+('. Coeficientes comprimidos='+str(list(comp))+'; wavelet reconstruida='+str(list(reconstructed)) if threshold is not None else '')+'.'
 add('2.7',n,'Transformación promedio–detalle' if threshold is None else 'Compresión y reconstrucción',f'Dado v={v}ᵀ, calcule '+('A2·A1·v' if len(v)==4 else 'A3·A2·A1·v')+' y muestre cada etapa. '+(f'Use ε={threshold} para obtener los datos comprimidos y reconstruir la wavelet.' if threshold is not None else 'Determine el promedio final y los detalles.'),steps,result,lab=dict(type='wavelet',cases=[dict(label='Señal del ejercicio',x=vec(V),epsilon=threshold or 0,compress=threshold is not None)]),system=hm(V))
add('2.7',5,'Seis datos y relleno con ceros','Explique la dificultad al transformar seis datos con matrices del tipo A1 y A2. Proponga una manera de completar el procedimiento.',[newstep('La dificultad','Los promedios por parejas deben poder repetirse hasta obtener un solo promedio. 6→3 deja una cantidad impar en el segundo nivel; 6 no es una potencia de 2.'),newstep('Completar a potencia de 2','Se pueden agregar dos ceros al final para transformar ocho datos, usando A1 de orden 8, A2 y A3.'),newstep('Efecto sobre el promedio','El promedio de los ocho datos rellenados no es el promedio de los seis originales. El relleno conserva la información original, pero cambia el promedio que se representa.'),newstep('Recuperar los seis valores','Sin compresión, invierta las tres etapas y descarte las dos posiciones añadidas. Con compresión se obtiene una aproximación de las primeras seis posiciones.')],'Añadir dos ceros para trabajar con 8 datos. Tras reconstruir, eliminar esas dos posiciones. El promedio se refiere a los 8 datos rellenados.',lab=dict(type='wavelet',cases=[dict(label='Ejemplo ilustrativo de seis datos',x=['1','2','3','4','5','6'],epsilon=0,compress=False,pad=True)]))
As4=stages(4);steps=[]
for i,A in enumerate(As4,1):steps+=[newstep('Matriz A'+str(i),'Se puede probar no singularidad por determinante o exhibiendo la inversa.',A),newstep('Determinante',f'det(A{i})={A.det()} ≠ 0; por tanto A{i} es no singular.'),newstep('Inversa y comprobación','A·A⁻¹=I; cada producto se comprueba con la identidad.',A.inv())]
add('2.7',6,'No singularidad de A1 y A2','Demuestre que las matrices A1 y A2 de orden 4 del enunciado son no singulares.',steps,'det(A1)='+str(As4[0].det())+'; det(A2)='+str(As4[1].det())+'. Ambas tienen inversa.',lab=dict(type='inverse',cases=[dict(label='A'+str(i+1),A=arr(A)) for i,A in enumerate(As4)]))
A3=stages(8)[2];inv=A3.inv()
add('2.7',7,'Inversa por bloques de A3','Construya la inversa de A3=diag(Q,I2,I2,I2), donde Q=[[1/2,1/2],[1/2,−1/2]] y los bloques Z del enunciado son ceros.',[newstep('Invertir el bloque Q','Q⁻¹=[[1,1],[1,−1]], pues Q·Q⁻¹=I2.',M([[1,1],[1,-1]])),newstep('Usar la estructura diagonal','A3⁻¹=diag(Q⁻¹,I2,I2,I2). Los bloques fuera de la diagonal siguen siendo ceros.',inv),newstep('Verificar ambos órdenes','A3·A3⁻¹=diag(QQ⁻¹,I2,I2,I2)=I8. El producto en orden inverso también es I8.')],'A3⁻¹=diag([[1,1],[1,−1]],I2,I2,I2).',lab=dict(type='inverse',cases=[dict(label='A3 de orden 8',A=arr(A3))]))
# Main-page metadata and source visibility.
THEORY={
'2.4':[('Corriente y voltaje','La corriente se mide en A, el voltaje en V y la resistencia en Ω. En una resistencia, V=RI.'),('Kirchhoff en nodos','La suma de corrientes que entran es igual a la suma de las que salen; expresar todas las incógnitas con sentidos definidos evita ambigüedad.'),('Kirchhoff en mallas','La suma algebraica de cambios de potencial en una vuelta cerrada es cero. Cruzar una fuente de − a + suma su voltaje; de + a − lo resta.'),('Solución y comprobación','Traduzca nodos y mallas a un sistema lineal. Resuélvalo y sustituya en todas las ecuaciones. Un signo negativo invierte el sentido de referencia elegido.')],
'2.5':[('Convención por columnas','Tij es la probabilidad de pasar del estado j al i. Una matriz de transición es cuadrada, no negativa y sus columnas suman 1.'),('Evolución de estados','x(k+1)=T x(k), así que x(k)=T^k x(0). Cada estado debe tener componentes no negativas y suma 1.'),('Regularidad','Una transición es regular si alguna potencia tiene todas sus entradas estrictamente positivas. Encontrar ceros en unas pocas potencias no basta para demostrar que no es regular: se necesita un cero persistente u otro argumento.'),('Equilibrio','El estado estacionario satisface Tu=u y suma(u)=1. Una matriz regular tiene un único equilibrio al que convergen todos los estados iniciales. La recíproca no es cierta: el ejercicio 9 es un contraejemplo.')],
'2.6':[('Intercambio cerrado','A tiene columnas de suma 1 y entradas no negativas. El equilibrio de precios o ingresos satisface Ap=p. Sin una escala total, se determinan proporciones.'),('No negatividad','p≥0 no nulo permite componentes cero. No se exige que cada componente sea estrictamente positiva; el ejercicio 3 ilustra esta diferencia.'),('Modelo abierto','Con consumo C y demanda externa d≥0, se resuelve (I−C)x=d. Las columnas de C describen el consumo necesario por unidad del producto correspondiente.'),('Productividad','C es productiva si I−C es invertible y su inversa es no negativa. Esto garantiza una producción x≥0 para cualquier demanda no negativa.')],
'2.7':[('Promedio y detalle','Para una pareja (a,b), el promedio es (a+b)/2 y el detalle es (a−b)/2. Los datos se recuperan como promedio+detalle y promedio−detalle.'),('Etapas Haar del libro','En cada nivel se transforman sólo los promedios y se conservan los detalles anteriores. Esta versión usa 1/2 y no la normalización ortonormal 1/√2.'),('Umbral de compresión','Se conserva el promedio final y se anulan únicamente los detalles con |d|<ε. Un detalle exactamente igual al umbral en valor absoluto se conserva.'),('Reconstrucción','Se aplican las inversas en orden inverso al de transformación. Con ε=0 se recuperan exactamente los datos; con compresión se obtiene una aproximación. Para seis datos se puede rellenar con dos ceros y recortar después.')]
}
for d in E:
 if d['kind']=='MATLAB':d['sistemahtml']+=hm(d['lab']['cases'][0]['A'])
 if not d['sistemahtml'] and d['lab']['type'] in ['markov','checkvector']:
  d['sistemahtml']=''.join('<p><b>'+esc(c['label'])+'</b></p>'+hm(c.get('A',M(c.get('x')))) for c in d['lab']['cases'])
 if d['kind']=='Didácticos' and d['seccion']=='2.6' and not d['sistemahtml'] and d['lab']['type']=='markov':d['sistemahtml']=''.join(hm(c['A']) for c in d['lab']['cases'])
 assert d['pasos'] and d['resultado']
assert len(E)==42
assert len([d for d in E if d['kind']=='MATLAB'])==3
assert not any(d['kind']!='Didácticos' and d['seccion'] in ['2.4','2.7'] for d in E)
for d in E:
 if d['clave']=='2.6-6':d['enunciado']='El país C1 gasta 1/4 de su ingreso en productos de C1, 1/2 en C2 y 1/4 en C3. C2 gasta 2/5 en C1, 1/5 en C2 y 2/5 en C3. C3 gasta 1/2 en C1, 1/2 en C2 y 0 en C3. Determine los ingresos de equilibrio de los tres países. No se fija un ingreso total.'
 if d['clave']=='2.5-3':d['sistemahtml']=hm([[s.Symbol('□'),Q(2,5),Q(3,10)],[Q(3,10),s.Symbol('□'),Q(1,2)],[s.Symbol('□'),Q(1,5),s.Symbol('□')]])
 if d['clave']=='2.5-4':d['sistemahtml']=hm([[Q(1,5),Q(1,10),Q(3,10)],[Q(3,10),s.Symbol('□'),Q(1,2)],[s.Symbol('□'),s.Symbol('□'),s.Symbol('□')]])
 if d['clave']=='2.7-6':d['sistemahtml']=''.join('<p>'+c['label']+'</p>'+hm(c['A']) for c in d['lab']['cases'])
(P/'datos.js').write_text('window.KOLMAN_THEORY='+json.dumps(THEORY,ensure_ascii=False)+';\nwindow.ALGEBRA_DATA='+json.dumps(E,ensure_ascii=False)+';')
(P/'fuentes/contenido.json').write_text(json.dumps(dict(exercises=E,theory=THEORY),ensure_ascii=False,indent=2))
print('Built',len(E),'exercises; circuit answers:')
for d in E[:8]:print(d['clave'],d['resultado'])

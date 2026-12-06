from pathlib import Path
import json,re,html,math,copy
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,KeepTogether,Image,Preformatted
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing,Line,String,Circle
import fitz
P=Path(__file__).resolve().parent.parent
D=json.loads((P/'fuentes/contenido.json').read_text());E=D['exercises']
for n,f in [('DV','DejaVuSans.ttf'),('DVB','DejaVuSans-Bold.ttf'),('DVM','DejaVuSansMono.ttf')]:pdfmetrics.registerFont(TTFont(n,str(P/'fuentes/fonts'/f)))
styles={name:ParagraphStyle(name,fontName=font,fontSize=size,leading=leading,textColor=colors.black,spaceAfter=after) for name,font,size,leading,after in [('body','DV',9.5,15,9),('title','DVB',22,29,18),('h','DVB',13,19,12),('step','DVB',10,16,8),('small','DV',8,12,7),('code','DVM',7,10,10)]}
def p(t,style='body'):return Paragraph(html.escape(str(t)).replace('\n','<br/>'),styles[style])
class BT(Table):
 def draw(self):
  super().draw();self.canv.setLineWidth(.8)
  for x,dx in [(0,5),(self._width,-5)]:self.canv.line(x,0,x+dx,0);self.canv.line(x,self._height,x+dx,self._height)
def matrix(A):
 if not A:return []
 n=len(A[0]);width=min(52,470/n);t=BT([[p(v,'small') for v in row] for row in A],colWidths=[width]*n,hAlign='LEFT');t.setStyle(TableStyle([('LINEBEFORE',(0,0),(0,-1),.8,colors.black),('LINEAFTER',(-1,0),(-1,-1),.8,colors.black),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),2),('BOTTOMPADDING',(0,0),(-1,-1),2)]));return [t,Spacer(1,10)]
def text(t):
 out=[];pos=0
 for m in re.finditer(r'\[\[.*?\]\]',str(t)):
  if t[pos:m.start()].strip():out.append(p(t[pos:m.start()]))
  out+=matrix([r.split(',') for r in re.split(r'\],\s*\[',m.group()[2:-2])]);pos=m.end()
 if t[pos:].strip():out.append(p(t[pos:]))
 return out

def lineplot(values,second=None):
 values=list(map(float,values));second=list(map(float,second)) if second else None
 d=Drawing(450,210);m=max(1,*map(abs,values),*(map(abs,second) if second else [0]));n=len(values);sx=360/max(1,n-1);sy=75/m
 d.add(Line(35,100,430,100,strokeColor=colors.grey,strokeWidth=.6));d.add(Line(45,15,45,195,strokeColor=colors.grey,strokeWidth=.6))
 for k in [-1,0,1]:d.add(String(8,100+k*75,str(round(k*m,3)),fontName='DV',fontSize=7))
 for v,col in [(values,'#237344')]+([(second,'#416da0')] if second else []):
  for i,y in enumerate(v):
   x=50+i*sx;py=100+y*sy
   if i:d.add(Line(50+(i-1)*sx,100+v[i-1]*sy,x,py,strokeColor=colors.HexColor(col),strokeWidth=1.5))
   d.add(Circle(x,py,2.5,fillColor=colors.HexColor(col),strokeColor=None));d.add(String(x-3,84,str(i+1),fontName='DV',fontSize=7));d.add(String(x+3,py+4,str(round(y,3)),fontName='DV',fontSize=7))
 return d

def exercise(d):
 out=[p('SECCIÓN '+d['seccion']+' · '+d['kind'].upper(),'small'),p(d['id']+' · '+d['titulo'],'h'),p('Enunciado completo','step')]+text(d['enunciado'])
 if d['lab'].get('image'):
  from PIL import Image as PI
  path=P/d['lab']['image'];w,h=PI.open(path).size;scale=min(1.25,450/w,260/h);out+=[Image(str(path),width=w*scale,height=h*scale),Spacer(1,12)]
 else:
  for table in re.findall(r'<table[^>]*>(.*?)</table>',d.get('sistemahtml',''),re.S):
   rows=[]
   for row in re.findall(r'<tr>(.*?)</tr>',table,re.S):
    cells=[]
    for cell in re.findall(r'<td[^>]*>(.*?)</td>',row,re.S):
     spans=re.findall(r'<span>([^<]*)</span>',cell)
     cells.append('/'.join(spans) if len(spans)==2 else html.unescape(re.sub('<[^>]+>','',cell)))
    rows.append(cells)
   out+=matrix(rows)
 for i,s in enumerate(d['pasos']):
  out += [p(str(i+1)+'. '+s['titulo'],'step')]+text(s['texto'])+matrix(s.get('matrix'))
 out += [p('Respuesta al ejercicio completo','step')]+text(d['resultado'])
 if d['lab']['type']=='wavelet':
  import sympy as S
  v=S.Matrix(d['lab']['cases'][0]['x']);eps=S.Rational(d['lab']['cases'][0].get('epsilon',0));n=2**math.ceil(math.log2(len(v)));orig=list(v);v=v.col_join(S.zeros(n-len(v),1));W=S.eye(n);m=n
  while m>=2:
   H=S.zeros(m)
   for j in range(m//2):H[j,2*j]=H[j,2*j+1]=S.Rational(1,2);H[m//2+j,2*j]=S.Rational(1,2);H[m//2+j,2*j+1]=-S.Rational(1,2)
   A=S.diag(H,S.eye(n-m));W=A*W;m//=2
  z=W*v;comp=S.Matrix([z[0]]+[0 if abs(x)<eps else x for x in list(z)[1:]]);recon=list(W.inv()*comp)[:len(orig)]
  out+=[KeepTogether([p('Datos originales y reconstrucción','step'),lineplot(recon,orig)]),p('Verde: reconstrucción. Azul: datos originales. Índice de muestra en el eje horizontal.','small')]
 if d.get('codigo_matlab'):
  import textwrap
  code='\n'.join('\n'.join(textwrap.wrap(line,94,replace_whitespace=False,drop_whitespace=False)) or ' ' for line in d['codigo_matlab'].splitlines());out += [p('Código MATLAB · '+d['archivo_matlab'],'step'),Preformatted(code,styles['code'])]
 return out

def header(c,doc):
 c.saveState();c.setFont('DV',7);c.drawString(45,815,'ÁLGEBRA PASO A PASO · KOLMAN Y HILL · OCTAVA EDICIÓN');c.setStrokeColor(colors.HexColor('#c8d9ce'));c.line(45,806,550,806);c.drawString(45,27,'Secciones 2.4–2.7 · Desarrollo propio de los ejercicios aportados');c.drawRightString(550,27,str(doc.page));c.restoreState()
def save(name,story):SimpleDocTemplate(str(P/'pdf'/name),pagesize=(595,842),leftMargin=45,rightMargin=45,topMargin=55,bottomMargin=48,title='Álgebra paso a paso · Secciones 2.4–2.7').build(story,onFirstPage=header,onLaterPages=header)
for d in E:save(d['clave']+'.pdf',exercise(d))
for sec in D['theory']:
 story=[p('Sección '+sec,'title')]
 for title,body in D['theory'][sec]:story += [p(title,'h'),p(body)]
 for d in E:
  if d['seccion']==sec:story += [PageBreak()]+exercise(d)
 save('Seccion_'+sec+'.pdf',story)
save('Portada.pdf',[Spacer(1,60),p('Álgebra paso a paso','title'),p('Secciones 2.4, 2.5, 2.6 y 2.7','h'),p('Teoría · 42 ejercicios · soluciones didácticas · laboratorios iterativos'),Spacer(1,20),p('Distribución: 2.4, ocho didácticos; 2.5, doce didácticos, un teórico y tres MATLAB; 2.6, diez didácticos y un teórico; 2.7, siete didácticos.'),p('Convenciones importantes','h'),p('En circuitos se declaran los sentidos de referencia de las incógnitas. Un valor negativo invierte ese sentido. En Markov se usa la convención por columnas. En intercambio cerrado se determinan precios o ingresos relativos si no se fija una escala. En wavelets se usa el promedio/diferencia con factor 1/2 y el umbral estricto |detalle|<ε.'),p('Precisión','h'),p('Los cálculos se conservan como fracciones exactas. Para el MATLAB del ejemplo 3 de Markov se explica el efecto del redondeo de la matriz impresa y de los estados intermedios. Los gráficos de wavelets se muestran como aproximaciones visuales, sin modificar los resultados exactos.')])
merged=fitz.open();toc=[]
for name in ['Portada.pdf']+['Seccion_'+sec+'.pdf' for sec in D['theory']]:
 part=fitz.open(P/'pdf'/name);offset=len(merged);merged.insert_pdf(part)
 if name!='Portada.pdf':
  sec=name[8:-4];toc.append([1,'Sección '+sec,offset+1]);texts=[' '.join(p.get_text().split()) for p in part]
  for d in E:
   if d['seccion']==sec:
    needle=d['id']+' · '+d['titulo'];found=next((i for i,t in enumerate(texts) if needle in t),None)
    if found is not None:toc.append([2,needle,offset+found+1])
 part.close()
for i,pg in enumerate(merged):
 pg.add_redact_annot(fitz.Rect(522,800,553,829),fill=(1,1,1));pg.apply_redactions();pg.insert_text((530,815),str(i+1),fontsize=7)
merged.set_toc(toc);merged.save(P/'pdf/Solucion_general.pdf');merged.close();(P/'pdf/Portada.pdf').unlink();print('Created',len(list((P/'pdf').glob('*.pdf'))),'PDFs')

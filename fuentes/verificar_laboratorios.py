from pathlib import Path
import json, os, sympy as S
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent.parent;D=json.loads((P/'fuentes/contenido.json').read_text())['exercises'];stats={'exercises':0,'cases':0,'modes':0,'invalid_recovery':0,'navigation':0};errors=[]
def mat(A):return S.Matrix(A)
def flat(A):return [[str(v) for v in row] for row in A.tolist()]
with sync_playwright() as p:
 opts={'headless':True}
 if os.environ.get('CHROMIUM_EXECUTABLE'):opts['executable_path']=os.environ['CHROMIUM_EXECUTABLE']
 b=p.chromium.launch(**opts);page=b.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
 for d in D:
  page.goto((P/'laboratorio.html').as_uri()+'#'+d['clave']);page.reload();page.wait_for_selector('#operation option',state='attached');stats['exercises']+=1
  for ci,c in enumerate(d['lab']['cases']):
   if len(d['lab']['cases'])>1:page.locator('#case').select_option(str(ci))
   stats['cases']+=1
   start=page.locator('#counter').inner_text();page.locator('#next').click();page.locator('#prev').click();assert page.locator('#counter').inner_text()==start
   page.locator('#final').click();last=page.locator('#matrix-view').inner_text();page.locator('#first').click();assert page.locator('#prev').is_disabled();page.locator('#operation').select_option(index=1);page.locator('#restore').click();assert page.locator('#prev').is_disabled();stats['navigation']+=1
   typ=d['lab']['type']
   if typ in ['linear','inverse']:
    got=page.evaluate('timeline.findLast(s=>s.solution)?.solution.map(r=>r.map(String))');A=mat(c['A']);expected=(A.gauss_jordan_solve(mat(c['b']))[0] if typ=='linear' else A.inv());assert got==flat(expected),(d['clave'],got,flat(expected))
   if typ=='markov':
    A=mat(c['A']);valid=all(x>=0 for x in A) and all(sum(A.col(j))==1 for j in range(A.cols))
    for mode in ['iterate','stationary']:
     page.locator('#mode').select_option(mode);stats['modes']+=1
     if valid:
      assert page.locator('#feedback').get_attribute('class')!='error',(d['clave'],mode,page.locator('#feedback').inner_text())
      if mode=='iterate':
       k=page.evaluate('iterations');x=mat(page.evaluate('inputVector.map(String)'));got=page.evaluate('timeline.at(-1).A.map(r=>r.map(String))');assert got==flat(A**k*x)
      else:
       got=page.evaluate('timeline.findLast(s=>s.solution)?.solution.map(r=>r.map(String))')
       if got:
        u=mat(got);assert A*u==u and sum(u)==1
     else:assert page.locator('#feedback').get_attribute('class')=='error'
    page.locator('#restore').click()
   if typ=='wavelet':
    v=mat(c['x']);orig=v;n=2**(len(v)-1).bit_length();v=v.col_join(S.zeros(n-len(v),1));W=S.eye(n);m=n
    while m>=2:
     H=S.zeros(m)
     for i in range(m//2):H[i,2*i]=H[i,2*i+1]=S.Rational(1,2);H[m//2+i,2*i]=S.Rational(1,2);H[m//2+i,2*i+1]=-S.Rational(1,2)
     W=S.diag(H,S.eye(n-m))*W;m//=2
    z=W*v;e=S.Rational(c.get('epsilon',0));z=S.Matrix([z[0]]+[0 if abs(x)<e else x for x in list(z)[1:]]);expected=(W.inv()*z)[:len(orig),:];got=page.evaluate('timeline.at(-1).A.map(r=>r.map(String))');assert got==flat(expected)
    page.locator('#epsilon').fill('0');page.locator('#apply').click();got=page.evaluate('timeline.at(-1).A.map(r=>r.map(String))');assert got==flat(orig);page.locator('#restore').click()
   inputs=page.locator('[data-vector]')
   if inputs.count():
    original=inputs.first.input_value();inputs.first.fill('1/0');page.locator('#apply').click();assert page.locator('#feedback').get_attribute('class')=='error';page.locator('#next').click();page.locator('#restore').click();assert inputs.first.input_value()==original;stats['invalid_recovery']+=1
   page.locator('#final').click();page.locator('#orbit').click();page.locator('#zoom-in').click();page.locator('#zoom-out').click();page.locator('#camera').click();page.locator('#front').click()
  print(d['clave'],'OK',flush=True)
 (P/'fuentes/verificacion.json').write_text(json.dumps(stats,indent=2))
 # Parent shell and all links
 page.goto((P/'index.html').as_uri());assert page.locator('.section-card').count()==4
 for d in D:
  page.goto((P/'index.html').as_uri()+'#'+d['clave']);page.wait_for_selector('.chapter-lab-frame');assert d['enunciado'][:12] in page.locator('#statementtext').inner_text()
  page.locator('#source-statement').click();assert page.locator('img').count()>0
  page.keyboard.press('Escape')
 # responsive and themes
 for width in [390,768,1440]:
  page.set_viewport_size({'width':width,'height':900});page.goto((P/'index.html').as_uri()+'#2.7-2');page.wait_for_selector('.chapter-lab-frame')
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
  for theme in ['verde','azul','violeta','coral','oscuro']:page.locator('#theme').select_option(theme)
 # La revisión de tamaño comprueba ausencia de desbordamiento horizontal.
 assert not errors,errors
 stats['javascript_errors']=errors
 (P/'fuentes/verificacion.json').write_text(json.dumps(stats,indent=2));print(stats);b.close()

'use strict';
const $=id=>document.getElementById(id),esc=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const gcd=(a,b)=>{a=a<0n?-a:a;b=b<0n?-b:b;while(b){let t=a%b;a=b;b=t;}return a||1n;};
class R{
 constructor(n,d=1n){n=BigInt(n);d=BigInt(d);if(!d)throw Error('El denominador no puede ser cero.');if(d<0n){n=-n;d=-d;}let g=gcd(n,d);this.n=n/g;this.d=d/g;}
 static parse(v){if(v instanceof R)return v;let t=String(v).trim().replaceAll('−','-');if(!t)throw Error('Completa todas las entradas.');if(t.includes('/')){let p=t.split('/');if(p.length!==2||!p.every(x=>/^[+-]?\d+$/.test(x.trim())))throw Error('Usa enteros, decimales o fracciones como 1/3.');return new R(p[0].trim(),p[1].trim());}if(!/^[+-]?\d+(\.\d+)?$/.test(t))throw Error('Usa números válidos, por ejemplo 0.25 o 1/4.');let neg=t[0]==='-';t=t.replace(/^[+-]/,'');let p=t.split('.');let den=10n**BigInt(p[1]?.length||0);return new R(BigInt(p.join(''))*(neg?-1n:1n),den);}
 add(v){v=R.parse(v);return new R(this.n*v.d+v.n*this.d,this.d*v.d);}sub(v){return this.add(R.parse(v).neg());}mul(v){v=R.parse(v);return new R(this.n*v.n,this.d*v.d);}div(v){v=R.parse(v);return new R(this.n*v.d,this.d*v.n);}neg(){return new R(-this.n,this.d);}eq(v){v=R.parse(v);return this.n===v.n&&this.d===v.d;}gt(v){v=R.parse(v);return this.n*v.d>v.n*this.d;}abs(){return new R(this.n<0n?-this.n:this.n,this.d);}num(){return Number(this.n)/Number(this.d);}toString(){return this.d===1n?String(this.n):this.n+'/'+this.d;}
}
const zero=()=>new R(0),one=()=>new R(1),rm=A=>A.map(r=>r.map(R.parse)),rv=v=>v.map(R.parse),eye=n=>Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>new R(+(i===j)))),copy=A=>A.map(r=>r.slice());
const product=(A,B)=>A.map(row=>B[0].map((_,j)=>row.reduce((sum,a,k)=>sum.add(a.mul(B[k][j])),zero()))),column=v=>v.map(x=>[x]),flat=A=>A.map(r=>r[0]),sum=v=>v.reduce((a,b)=>a.add(b),zero());
function scalar(x){x=R.parse(x);return x.d===1n?esc(x):'<span class="frac"><span>'+x.n+'</span><span>'+x.d+'</span></span>';}
function matrix(A,pivot){return '<div class="matrix-container"><table class="matrix">'+A.map((r,i)=>'<tr>'+r.map((v,j)=>`<td${pivot&&(i===pivot[0]||j===pivot[1])?' class="pivot"':''}>${scalar(v)}</td>`).join('')+'</tr>').join('')+'</table></div>';}
const data=window.ALGEBRA_DATA.find(d=>d.clave===location.hash.slice(1))||window.ALGEBRA_DATA[0],model=data.lab;
let caseIndex=0,idx=0,timeline=[],clock=null,mode=model.mode||'check',camera={yaw:0,pitch:0,zoom:1},drag=null,svg=[],activeCase=null;
let inputVector=[],iterations=3,epsilon=zero();
const canvas=$('plot'),ctx=canvas.getContext('2d');
function stop(){if(clock!==null)clearInterval(clock);clock=null;$('play').textContent='▶ Reproducir';}
function push(title,text='',A=null,meta={}){timeline.push({title,text,A:A?copy(A):null,...meta});}
function gauss(A,B,options={}){
 const n=A[0].length,m=A.length,k=B[0].length,T=A.map((r,i)=>[...r,...B[i]]);push('Escribir la matriz aumentada','Se opera con todas las entradas de cada fila. Las fracciones se conservan exactamente.',T);let r=0;
 for(let c=0;c<n&&r<m;c++){
  let p=T.findIndex((row,i)=>i>=r&&!row[c].eq(0));if(p<0)continue;
  if(p!==r){[T[p],T[r]]=[T[r],T[p]];push(`Intercambiar F${p+1} y F${r+1}`,'Cambiar el orden de las ecuaciones conserva sus soluciones.',T,{pivot:[r,c]});}
  let a=T[r][c];if(!a.eq(1)){const old=T[r].slice();old.forEach((v,j)=>push(`Dividir F${r+1}, entrada ${j+1}`,`(${v}) / (${a}) = ${v.div(a)}. La fila se reemplaza cuando se terminan todas sus entradas.`,T,{pivot:[r,j]}));T[r]=old.map(x=>x.div(a));push(`F${r+1} ← F${r+1} / (${a})`,'Dividir toda la fila convierte el pivote en 1.',T,{pivot:[r,c]});}
  for(let i=0;i<m;i++){if(i===r||T[i][c].eq(0))continue;let a=T[i][c];const old=T[i].slice(),next=old.map((x,j)=>x.sub(a.mul(T[r][j])));old.forEach((v,j)=>push(`F${i+1}, entrada ${j+1}`,`(${v}) − (${a}) × (${T[r][j]}) = ${next[j]}. Se completa la fila antes de sustituirla.`,T,{pivot:[i,j]}));T[i]=next;push(`F${i+1} ← F${i+1} − (${a})F${r+1}`,'La resta se aplica entrada por entrada, incluyendo el término independiente.',T,{pivot:[i,c]});}
  r++;
 }
 const inconsistent=T.some(row=>row.slice(0,n).every(x=>x.eq(0))&&row.slice(n).some(x=>!x.eq(0)));
 if(inconsistent){push('Sistema incompatible','Aparece una ecuación 0=c con c distinto de cero. No existe solución.',T);return null;}
 if(r<n){push('No hay solución única','Quedan variables libres. Para una inversa esto significa que la matriz no es invertible.',T);return null;}
 const X=T.slice(0,n).map(row=>row.slice(n,n+k));let residual=product(A,X).map((row,i)=>row.map((x,j)=>x.sub(B[i][j])));let ok=residual.every(row=>row.every(x=>x.eq(0)));
 let text=options.variables?options.variables.map((name,i)=>`${name.split(':')[0]} = ${X[i][0]} ${options.units?.[i]||''}`).join('; '):'Se obtuvo la matriz solicitada.';
 push('Solución y verificación',text+' Residuo A·X−B: '+(ok?'todas las entradas son cero.':'hay un residuo no nulo.'),X,{solution:X,plot:flat(X),plotLabel:options.variables?'Valores de las incógnitas (unidades indicadas arriba)':'Primera columna del resultado',check:ok?'Comprobación exacta: A·X=B.':'Revisar el sistema.'});
 if(options.productivity){let nonnegative=X.every(row=>row.every(x=>!zero().gt(x)));push('Productividad',nonnegative?'La inversa es no negativa: la matriz de consumo es productiva.':'La inversa contiene entradas negativas: la matriz de consumo no es productiva.',X,{plot:flat(X),check:nonnegative?'Sí es productiva.':'No es productiva.'});}
 return X;
}
function multiplySteps(A,v,title){
 push(title,'Multiplicación de matriz por vector.',A,{plot:v,plotLabel:'Vector que entra a esta etapa'});let out=[];
 for(let i=0;i<A.length;i++){let acc=zero();for(let j=0;j<v.length;j++){let term=A[i][j].mul(v[j]);let old=acc;acc=acc.add(term);push(`Coordenada ${i+1}, término ${j+1}`,`(${A[i][j]}) × (${v[j]}) = ${term}. Acumulado: ${old} + (${term}) = ${acc}.`,null,{plot:v,plotLabel:'Vector de entrada; la nueva coordenada aún se está calculando'});}out.push(acc);push(`Terminar la coordenada ${i+1}`,`Valor calculado: ${acc}.`,column(out),{plot:v,plotLabel:'Vector de entrada; coordenadas parciales en la tabla'});}
 push('Reunir el nuevo vector','Se completaron todas las coordenadas.',column(out),{plot:out,plotLabel:'Nuevo vector completo'});return out;
}
function haar(n){let H=Array.from({length:n},()=>Array.from({length:n},zero));for(let i=0;i<n/2;i++){H[i][2*i]=H[i][2*i+1]=R.parse('1/2');H[n/2+i][2*i]=R.parse('1/2');H[n/2+i][2*i+1]=R.parse('-1/2');}return H;}
function inverseHaar(v,m){let out=v.slice();for(let i=0;i<m/2;i++){out[2*i]=v[i].add(v[m/2+i]);out[2*i+1]=v[i].sub(v[m/2+i]);}return out;}
function build(){
 stop();timeline=[];idx=0;const c=activeCase;
 if(model.type==='linear'){gauss(rm(c.A),rm(c.b),c);}
 else if(model.type==='inverse'){gauss(rm(c.A),eye(c.A.length),{productivity:c.productivity});}
 else if(model.type==='checkvector'){
  let v=inputVector;push('Leer el vector','Un vector de probabilidad tiene componentes no negativas y suma 1.',column(v),{plot:v});let acc=zero();v.forEach((x,i)=>{let old=acc;acc=acc.add(x);push(`Componente ${i+1}`,`${x} ${zero().gt(x)?'es negativa':'es no negativa'}. Suma parcial: ${old}+(${x})=${acc}.`,null,{plot:v});});let ok=v.every(x=>!zero().gt(x))&&acc.eq(1);push('Conclusión',ok?'Sí es un vector de probabilidad.':'No es un vector de probabilidad.',column(v),{plot:v,check:'Suma exacta = '+acc+'.'});
 }
 else if(model.type==='markov'){
  let A=rm(c.A),n=A.length;let totals=A[0].map((_,j)=>sum(A.map(row=>row[j]))),square=n===A[0].length,nonnegative=A.every(row=>row.every(x=>!zero().gt(x))),valid=square&&nonnegative&&totals.every(x=>x.eq(1));
  if(mode==='check'){
   push('Leer la matriz',data.seccion==='2.6'?'Intercambio: entradas no negativas y columnas de suma 1.':'Markov: matriz cuadrada, no negativa y columnas de suma 1.',A);
   totals.forEach((v,j)=>push('Sumar la columna '+(j+1),A.map(row=>row[j].toString()).join(' + ')+' = '+v+'.',A,{pivot:[-1,j]}));
   push('Comprobar el criterio',valid?'Sí cumple el criterio.':'No cumple el criterio. '+(!nonnegative?'Hay entradas negativas. ':'')+(!totals.every(x=>x.eq(1))?'No todas las columnas suman 1.':''),A,{plot:totals,plotLabel:'Sumas de las columnas',check:'Sumas = ('+totals.join(', ')+').'});
   if(valid){let W=eye(n),found=0;for(let k=1;k<=12;k++){W=product(A,W);if(W.every(row=>row.every(x=>x.gt(0)))){found=k;push('Potencia positiva',`T^${k} tiene todas las entradas positivas: es regular.`,W);break;}}if(!found)push('Regularidad: cuidado con la conclusión','No se encontró una potencia positiva en la exploración. Para demostrar no regularidad, use el cero persistente que se justifica en la solución del ejercicio.');}
  }else{
   if(!valid)throw Error('Esta matriz no cumple el criterio de transición. Use «Comprobar matriz»; no se simularán probabilidades inválidas.');
   if(mode==='stationary'){let B=A.map((row,i)=>row.map((x,j)=>new R(+(i===j)).sub(x)));B.push(Array.from({length:n},one));let b=Array.from({length:n},()=>[zero()]);b.push([one()]);gauss(B,b,{variables:Array.from({length:n},(_,i)=>'u'+(i+1))});}
   else{
    if(inputVector.length!==n||inputVector.some(x=>zero().gt(x))||!sum(inputVector).eq(1))throw Error('El estado inicial debe ser no negativo y sumar exactamente 1. Se admiten fracciones como 1/3.');
    let v=inputVector.slice();push('Estado inicial x(0)','Suma de componentes = 1.',column(v),{plot:v,plotLabel:'Estado x(0)'});
    for(let k=1;k<=iterations;k++){v=multiplySteps(A,v,`Periodo ${k}: T·x(${k-1})`);push(`Estado x(${k})`,`La suma es ${sum(v)}.`,column(v),{plot:v,plotLabel:'Estado de probabilidad x('+k+')',check:sum(v).eq(1)?'Suma exacta: 1.':'Revisar suma.'});}
   }
  }
 }
 else if(model.type==='wavelet'){
  let original=inputVector.slice(),v=original.slice(),size=2**Math.ceil(Math.log2(v.length));while(v.length<size)v.push(zero());
  push('Preparar los datos',size!==original.length?`Se agregan ${size-original.length} ceros para llegar a ${size} datos. El promedio final corresponderá al conjunto rellenado.`:'El tamaño es una potencia de dos.',column(v),{plot:v,original:v,plotLabel:'Datos originales (incluido el relleno cuando existe)'});
  let widths=[];for(let m=size;m>=2;m/=2){let A=eye(size),H=haar(m);for(let i=0;i<m;i++)for(let j=0;j<m;j++)A[i][j]=H[i][j];v=multiplySteps(A,v,'Transformar los '+m+' promedios actuales');widths.push(m);}
  const coefficients=v.slice();push('Promedio y detalles',`Promedio final: ${v[0]}. Los demás valores son coeficientes de detalle.`,column(v),{plot:v,plotLabel:'Promedio final y coeficientes'});
  let compressed=v.map((x,i)=>i>0&&epsilon.gt(x.abs())?zero():x);compressed.forEach((x,i)=>{if(i>0)push('Umbral del detalle '+i,`|${v[i]}| ${epsilon.gt(v[i].abs())?'<':'≥'} ${epsilon}: ${epsilon.gt(v[i].abs())?'se anula':'se conserva'}.`,null);});
  push('Coeficientes después del umbral','El promedio se conserva siempre. El criterio es |detalle|<ε, con desigualdad estricta.',column(compressed),{plot:compressed,plotLabel:'Coeficientes comprimidos'});
  v=compressed.slice();for(const m of widths.slice().reverse()){let old=v.slice();v=inverseHaar(v,m);for(let i=0;i<m/2;i++){push('Recuperar pareja '+(i+1),`a=${old[i]}+(${old[m/2+i]})=${v[2*i]}; b=${old[i]}−(${old[m/2+i]})=${v[2*i+1]}.`,null);}push('Etapa inversa de tamaño '+m,'Se conservan las posiciones que todavía no se reconstruyen.',column(v),{plot:v,plotLabel:'Vector de trabajo en reconstrucción'});}
  const result=v.slice(0,original.length);let error=result.map((x,i)=>x.sub(original[i]).abs()).reduce((a,b)=>b.gt(a)?b:a,zero());push('Wavelet reconstruida',`Se recuperan ${original.length} valores. Error máximo absoluto = ${error}.`,column(result),{plot:result,original,plotLabel:'Azul: datos originales · Verde: reconstrucción',check:epsilon.eq(0)?(error.eq(0)?'Reconstrucción exacta con ε=0.':'Error inesperado: revisar.'): 'La compresión puede modificar los datos. Promedio de la señal original: '+sum(original).div(original.length)+'.'});
 }
 else if(model.type==='proof'){
  let A=rm(c.A),p=inputVector,Ap=flat(product(A,column(p))),gap=p.map((x,i)=>x.sub(Ap[i]));push('Datos ilustrativos de la prueba','A tiene columnas de suma 1.',A);push('Calcular Ap','Cada componente se obtiene por fila por columna.',column(Ap),{plot:Ap});push('Examinar p−Ap','Diferencias: ('+gap.join(', ')+').',column(gap),{plot:gap});push('Usar la conservación de la suma',`Suma(p)=${sum(p)}; suma(Ap)=${sum(Ap)}; suma(p−Ap)=${sum(gap)}.`,null);push('Conclusión del ejemplo',gap.every(x=>!zero().gt(x))?'La hipótesis Ap≤p se cumple y todas las diferencias son cero: Ap=p.':'La hipótesis Ap≤p no se cumple para este p. Una pérdida/ganancia neta debe compensarse en otra componente.',column(gap),{plot:gap,check:'La demostración general está en el desarrollo de la izquierda.'});
 }
 if(!timeline.length)throw Error('No se pudieron construir las operaciones del laboratorio.');
 $('operation').innerHTML=timeline.map((p,i)=>`<option value="${i}">${i+1}. ${esc(p.title)}</option>`).join('');render();
}
function controls(){
 const cases=model.cases;activeCase=cases[caseIndex];$('case-controls').innerHTML=cases.length>1?'<label>Inciso o caso <select id="case">'+cases.map((c,i)=>`<option value="${i}">${esc(c.label)}</option>`).join('')+'</select></label>':'';
 if($('case')){$('case').value=String(caseIndex);$('case').onchange=()=>{caseIndex=Number($('case').value);reset(true);};}
 inputVector=rv(activeCase.x||[]);iterations=activeCase.k||3;epsilon=R.parse(activeCase.epsilon||0);mode=model.mode||'check';
 let ui='';
 if(model.type==='markov')ui+='<label>Operación <select id="mode"><option value="check">Comprobar matriz y regularidad</option><option value="iterate">Evolucionar estados</option><option value="stationary">Resolver equilibrio</option></select></label>';
 if(['markov','checkvector','wavelet','proof'].includes(model.type)){
  ui+='<label>'+(model.type==='wavelet'?'Datos de la señal':'Vector de entrada (admite fracciones)')+'</label><div class="vector-inputs">'+inputVector.map((x,i)=>`<input data-vector="${i}" value="${x}" aria-label="Componente ${i+1}" inputmode="decimal">`).join('')+'</div>';
  if(model.type==='markov')ui+='<label>Periodos a calcular (1–10)<input id="periods" type="number" min="1" max="10" value="'+iterations+'"></label>';
  if(model.type==='wavelet')ui+='<label>Umbral ε (no negativo)<input id="epsilon" value="'+epsilon+'" inputmode="decimal"></label>';
  ui+='<button id="apply">Aplicar datos</button>';
 }
 if(activeCase.A)ui+='<details class="data-card"><summary>Matriz de este caso</summary>'+matrix(rm(activeCase.A))+'</details>';
 $('data-controls').innerHTML=ui;
 if($('mode')){$('mode').value=mode;$('mode').onchange=()=>apply();}
 if($('apply'))$('apply').onclick=apply;
 $('source-circuit').innerHTML=model.image?'<p><b>Sentidos de referencia utilizados:</b> '+activeCase.variables.map(esc).join('; ')+'</p><img class="source-img" src="'+model.image+'" alt="Circuito original">':'';
}
function apply(){
 const saved={timeline,idx,inputVector,iterations,epsilon,mode};
 try{
  const v=Array.from(document.querySelectorAll('[data-vector]')).map(el=>R.parse(el.value));
  const k=$('periods')?Number($('periods').value):iterations;if(!Number.isInteger(k)||k<1||k>10)throw Error('El número de periodos debe ser un entero entre 1 y 10.');
  const e=$('epsilon')?R.parse($('epsilon').value):epsilon;if(zero().gt(e))throw Error('El umbral debe ser no negativo.');
  if(model.type==='proof'&&(v.some(x=>zero().gt(x))||v.every(x=>x.eq(0))))throw Error('Use un vector de precios no negativo y no nulo.');
  if(v.some(x=>Math.abs(x.num())>1000000))throw Error('Usa valores entre −1000000 y 1000000.');
  inputVector=v;iterations=k;epsilon=e;if($('mode'))mode=$('mode').value;build();feedback('Datos aplicados. El recorrido vuelve al primer paso.');
 }catch(e){stop();timeline=saved.timeline;idx=saved.idx;inputVector=saved.inputVector;iterations=saved.iterations;epsilon=saved.epsilon;mode=saved.mode;if(timeline.length)render();feedback(e.message,true);}
}
function feedback(text,error=false){$('feedback').textContent=text;$('feedback').className=error?'error':'';height();}
function reset(changed=false){stop();camera={yaw:0,pitch:0,zoom:1};controls();try{build();feedback(changed?'Caso cargado: se recuperaron sus datos originales.':'Datos originales restaurados. Recorrido reiniciado.');}catch(e){feedback(e.message,true);}}
function render(){idx=Math.max(0,Math.min(timeline.length-1,idx));const s=timeline[idx];$('counter').textContent=`${idx+1} / ${timeline.length}`;$('operation').value=String(idx);$('prev').disabled=idx===0;$('next').disabled=idx===timeline.length-1;$('calculation').innerHTML='<h4>'+esc(s.title)+'</h4><p>'+esc(s.text)+'</p>';$('matrix-view').innerHTML=s.A?matrix(s.A,s.pivot):'';$('check-result').innerHTML=s.check?'<p class="result">'+esc(s.check)+'</p>':'';draw();height();}
function height(){parent.postMessage({type:'kolman-height',height:Math.ceil($('lab').getBoundingClientRect().height)+12},'*');}
function draw(){
 const s=timeline[idx];if(!s)return;const r=canvas.getBoundingClientRect(),w=r.width||450,h=r.height||290,pr=devicePixelRatio||1;canvas.width=w*pr;canvas.height=h*pr;ctx.setTransform(pr,0,0,pr,0,0);ctx.fillStyle='#f8faf9';ctx.fillRect(0,0,w,h);svg=[];
 let values=s.plot?.map(x=>x.num())||[];if(!values.length){const prev=timeline.slice(0,idx+1).findLast(t=>t.plot);values=prev?.plot.map(x=>x.num())||[];}
 if(!values.length){ctx.fillStyle='#405d4c';ctx.font='13px Segoe UI';ctx.fillText('El gráfico aparecerá al completar los valores.',18,55);svg.push('<text x="18" y="55" fill="#405d4c">Valores todavía no calculados</text>');$('plot-label').textContent='Primero se resuelven las operaciones; no se suponen corrientes o valores cero.';return;}
 const original=s.original?.map(x=>x.num());let all=[...values,...(original||[]),0],vmax=Math.max(1,...all.map(Math.abs));let count=Math.max(values.length,original?.length||0);const margin=35,scale=(h-2*margin)/(2*vmax),xscale=(w-2*margin)/Math.max(1,count-1);
 function project(i,y){let x=(i-(count-1)/2)*xscale,z=0;let a=x*Math.cos(camera.yaw)+z*Math.sin(camera.yaw),b=-x*Math.sin(camera.yaw);return [w/2+a*camera.zoom,h/2-(y*scale*Math.cos(camera.pitch)-b*Math.sin(camera.pitch))*camera.zoom];}
 function line(a,b,col,width=1){ctx.strokeStyle=col;ctx.lineWidth=width;ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.stroke();svg.push(`<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="${col}" stroke-width="${width}"/>`);}
 function text(a,t,col='#405d4c'){ctx.fillStyle=col;ctx.font='10px Segoe UI';ctx.fillText(t,a[0]+3,a[1]-4);svg.push(`<text x="${a[0]+3}" y="${a[1]-4}" font-size="10" fill="${col}">${esc(t)}</text>`);}
 for(let j=-2;j<=2;j++){let y=j*vmax/2;line(project(0,y),project(Math.max(1,count-1),y),'#dce7df');text(project(0,y),String(Number(y.toFixed(3))));}
 line(project(0,0),project(Math.max(1,count-1),0),'#738d7d');
 function series(v,col){v.forEach((y,i)=>{let p=project(i,y);if(i)line(project(i-1,v[i-1]),p,col,2);line(project(i,0),p,col,1);ctx.beginPath();ctx.arc(...p,3,0,Math.PI*2);ctx.fillStyle=col;ctx.fill();svg.push(`<circle cx="${p[0]}" cy="${p[1]}" r="3" fill="${col}"/>`);text(p,Number(y.toFixed(4)).toString(),col);text(project(i,0),String(i+1),'#52695b');});}
 if(original)series(original,'#416da0');series(values,'#24764f');$('plot-label').textContent=s.plotLabel||'Valores numéricos del paso; índice de componente en el eje horizontal.';
}
$('prev').onclick=()=>{stop();idx--;render();};$('next').onclick=()=>{stop();idx++;render();};$('operation').onchange=()=>{stop();idx=Number($('operation').value);render();};$('first').onclick=()=>{stop();idx=0;render();feedback('Recorrido reiniciado. Se conservan los datos actuales.');};$('final').onclick=()=>{stop();idx=timeline.length-1;render();};$('restore').onclick=()=>reset();$('play').onclick=()=>{if(clock!==null){stop();return;}if(idx===timeline.length-1)idx=0;$('play').textContent='Ⅱ Pausar';render();clock=setInterval(()=>{if(idx<timeline.length-1){idx++;render();}if(idx===timeline.length-1)stop();},1200);};
$('front').onclick=()=>{camera.yaw=0;camera.pitch=0;draw();};$('orbit').onclick=()=>{camera.yaw=.35;camera.pitch=.5;draw();};$('zoom-in').onclick=()=>{camera.zoom=Math.min(4,camera.zoom*1.2);draw();};$('zoom-out').onclick=()=>{camera.zoom=Math.max(.35,camera.zoom/1.2);draw();};$('camera').onclick=()=>{camera={yaw:0,pitch:0,zoom:1};draw();};
canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId);};canvas.onpointermove=e=>{if(!drag)return;camera.yaw+=(e.clientX-drag[0])*.006;camera.pitch=Math.max(-1.4,Math.min(1.4,camera.pitch+(e.clientY-drag[1])*.006));drag=[e.clientX,e.clientY];draw();};canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
$('export').onclick=()=>{draw();let r=canvas.getBoundingClientRect(),source=`<svg xmlns="http://www.w3.org/2000/svg" width="${r.width}" height="${r.height}"><rect width="100%" height="100%" fill="#f8faf9"/>${svg.join('')}</svg>`,a=document.createElement('a');a.href=URL.createObjectURL(new Blob([source],{type:'image/svg+xml'}));a.download=data.clave+'-grafico.svg';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);};
window.addEventListener('message',event=>{if(event.source!==parent)return;if(event.data?.type==='kolman-reset'){caseIndex=0;reset();}if(event.data?.type==='kolman-pause')stop();if(event.data?.type==='kolman-step'&&event.data.theme)document.body.dataset.theme=event.data.theme;height();});
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});window.addEventListener('pagehide',stop);new ResizeObserver(()=>{draw();height();}).observe($('lab'));
$('lab-title').textContent=data.titulo;$('lab-intro').textContent='Cada avance realiza una operación. «Restaurar datos originales» recupera el caso inicial y confirma el cambio.';reset(true);

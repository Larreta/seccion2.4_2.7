# Álgebra paso a paso · Kolman, octava edición

Sitio estático de las secciones 2.4, 2.5, 2.6 y 2.7. Conserva el formato del trabajo anterior: cinco temas, enunciados originales, teoría, pasos desplegables, solución guiada y laboratorio.

## Empezar

Extraiga todo el ZIP y abra **index.html**. No abra el HTML dentro del ZIP. No se instala nada y no se requiere conexión. HTML, CSS y JavaScript están separados.

## Qué contiene

| Sección | Didácticos | Teóricos | MATLAB |
|---|---:|---:|---:|
| 2.4 | 8 | 0 | 0 |
| 2.5 | 12 | 1 | 3 |
| 2.6 | 10 | 1 | 0 |
| 2.7 | 7 | 0 | 0 |

42 ejercicios. En `pdf/` hay 42 soluciones individuales, cuatro documentos por sección y un PDF general: 47 PDF. Las capturas originales están en `enunciados/`. Las demostraciones numeradas 6 y 7 de 2.7 conservan esa numeración; no se crea una categoría teórica adicional.

## Cómo usar el laboratorio

1. Seleccione ejercicio e inciso. Lea los datos y sentidos de referencia.
2. Pulse **Siguiente**: cada avance realiza una operación; el menú permite saltar a cualquier paso.
3. **Anterior** vuelve a la operación anterior. **Ver final** muestra el resultado calculado y su comprobación.
4. **Reiniciar recorrido** vuelve al primer paso conservando los datos editados.
5. **Restaurar datos originales** recupera los valores del inciso seleccionado y reinicia el recorrido. Aparece una confirmación. Si no había cambios, los números permanecen iguales porque ya eran los originales.
6. Para editar un vector, use enteros, decimales o fracciones como `1/3` y pulse **Aplicar datos**. Markov exige componentes no negativas que sumen exactamente 1. Los datos inválidos muestran un aviso y conservan el recorrido válido anterior.
7. **Reproducir** avanza automáticamente; se puede pausar. Cambiar de ejercicio detiene la reproducción.
8. Arrastre el gráfico para rotarlo; **Vista 2D**, **Vista orbital**, zoom y **Restaurar cámara** controlan la vista. **Descargar gráfico** guarda un SVG.

### Qué hacer en cada sección

- **2.4 Circuitos:** siga la formación del sistema y la eliminación fila por fila. Las corrientes calculadas se grafican al terminar; un signo negativo indica sentido opuesto al declarado. Las direcciones están escritas junto al circuito.
- **2.5 Markov:** elija comprobar columnas, evolucionar estados o resolver equilibrio. Edite el estado inicial y los periodos (1–10). Una matriz que no cumple el criterio no permite simular probabilidades.
- **2.6 Intercambio:** siga el cálculo de precios normalizados, ingresos relativos o la inversa de I−C para productividad. La normalización sólo elige una escala.
- **2.7 Wavelets:** observe promedios, detalles, umbral y reconstrucción. Con ε=0 se recuperan exactamente los datos. Sólo se anulan detalles con valor absoluto estrictamente menor que ε. El promedio final siempre se conserva.

## GitHub Pages

Para conservar el trabajo anterior, suba esta carpeta como `capitulo_2_4_2_7` dentro de su repositorio. Si Pages ya publica desde la raíz, la dirección será `https://SU-USUARIO.github.io/SU-REPOSITORIO/capitulo_2_4_2_7/`. Se puede enlazar desde la portada anterior. Para un repositorio nuevo, suba el contenido de esta carpeta a la raíz y configure Settings → Pages → Deploy from a branch → main → /(root). Espere a que termine la publicación.

GitHub no descomprime el ZIP: primero extráigalo en su computadora. Suba los archivos y las carpetas conservando su estructura. Este paquete contiene menos de 100 archivos, para evitar el error de carga anterior. No cambie mayúsculas/minúsculas de los nombres.

## Fuentes y regeneración

- `index.html`, `style.css`, `capitulo2.css`, `app.js`: página y navegación.
- `datos.js`: contenido legible por el navegador, sin fetch ni dependencias externas.
- `laboratorio.html`, `laboratorio.css`, `laboratorio.js`: laboratorios con aritmética racional exacta mediante BigInt.
- `fuentes/contenido.json`: datos completos de ejercicios y teoría.
- `fuentes/generar_contenido.py`: cálculos y generación del contenido (Python, SymPy, Pillow).
- `fuentes/generar_pdf.py`: PDF con matrices, figuras y códigos (Python, ReportLab, PyMuPDF, SymPy, Pillow).
- `Soluciones.tex`: fuente LaTeX de todas las soluciones (compilar con XeLaTeX).
- `matlab/`: tres scripts de 2.5. Requieren MATLAB para ejecutarse; sus cálculos fueron contrastados con aritmética exacta, sin afirmar ejecución en MATLAB.

Para regenerar: `pip install sympy pillow reportlab pymupdf`; luego `python fuentes/generar_contenido.py` y `python fuentes/generar_pdf.py`. La tipografía DejaVu y su licencia se incluyen para PDF reproducibles.

Para repetir las pruebas del navegador: `pip install playwright`; `playwright install chromium`; `python fuentes/verificar_laboratorios.py`. El informe de la revisión entregada está en `fuentes/VERIFICACION.md`.

## Convenciones y límites

Se usa la convención de Markov por columnas y el Haar del libro con factor 1/2. En ML1 se distingue la matriz decimal impresa del modelo con tercios exactos y se explica el efecto de redondear cada periodo. La búsqueda finita de una potencia positiva nunca se presenta como prueba de no regularidad; las soluciones contienen el argumento estructural. Los gráficos son representaciones de componentes o señales, no simulaciones físicas en tres dimensiones. La vista orbital permite inspeccionarlos desde distintos ángulos.

Enunciados originales: imágenes aportadas por el usuario de Kolman y Hill, octava edición. Desarrollo y programación preparados para este material de estudio. Trabajo de referencia: https://larreta.github.io/Agebra/.

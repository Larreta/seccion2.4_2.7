# Verificación de la entrega

- 42 ejercicios cargados y recorridos en Chromium mediante Playwright.
- 64 casos/incisos: siguiente, anterior, salto por menú, final, reinicio y restauración comprobados.
- 68 cambios de operación de Markov. Resultados de iteración contrastados con potencias exactas de SymPy; estados estacionarios comprobados con Tu=u y suma(u)=1. Matrices inválidas rechazadas al intentar simular.
- 44 pruebas de recuperación tras introducir una fracción con denominador cero. El recorrido anterior se conserva y vuelve a poder navegarse; restaurar recupera los valores originales.
- Sistemas e inversas del laboratorio contrastados con eliminación exacta independiente de SymPy. Residuo A·X−B=0. Se incluyen sistemas rectangulares de equilibrio normalizado.
- Comprobaciones adicionales de voltajes y ley de Ohm: 29 ramas resistivas de los ocho circuitos. Los sentidos de las corrientes se declaran en cada ejercicio.
- Wavelets contrastadas con el producto de matrices Haar y su inversa. ε=0 recupera exactamente los datos. Se probó que un detalle de valor absoluto igual al umbral se conserva.
- Reproducción/pausa, rotación por arrastre, vistas 2D/orbital, zoom, restauración de cámara y exportación SVG comprobados. El reinicio de la página también reinicia el laboratorio.
- Enunciados originales, menús de solución, resultados y navegación entre ejercicios comprobados. Se corrigió la apertura del primer ejercicio desde la portada mediante su enlace directo.
- Cinco temas y anchos 390, 768 y 1440 px comprobados sin desbordamiento horizontal de la página.
- 42 enlaces PDF individuales, cuatro enlaces por sección, PDF general, MATLAB ZIP, LaTeX y guía respondieron 200 al servir la carpeta mediante HTTP estático.
- 47 PDF generados. General: 133 páginas, 46 marcadores (cuatro secciones y 42 ejercicios). Se revisaron figuras y matrices en una muestra renderizada y se comprobó que el texto de todas las páginas permaneciera dentro del papel.
- Cero errores JavaScript observados en el recorrido automatizado.

Durante la revisión se detectó y corrigió la matriz cargada en 2.5-9; se repitió la prueba completa tras la corrección.

Los scripts MATLAB se incluyen con sus cálculos contrastados en aritmética exacta; no se ejecutaron dentro de MATLAB. Los PDF se generaron con ReportLab. La fuente LaTeX es un formato editable adicional y no se utilizó para generar estos PDF.

La búsqueda del laboratorio de una potencia positiva tiene un límite de exploración. No encontrarla no constituye una demostración de no regularidad; los argumentos generales correspondientes se presentan en la solución.

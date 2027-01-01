"""Preprocesa las fuentes LaTeX de la memoria para convertirlas a Word con pandoc.

Uso:
  python -I word_preproc.py prep  RAIZ   # genera build/word-src/tesis-word.tex y figs/*.tex
  python -I word_preproc.py final RAIZ   # sustituye anchos de figuras renderizadas
  python -I word_preproc.py ref   RAIZ   # ajusta el reference.docx
  python -I word_preproc.py post  RAIZ   # ajustes finales al .docx generado

Requiere build/word-pdf/tesis.{aux,lof,lot} de una compilación previa.
"""
import os
import re
import struct
import sys
import zipfile

TEXTO_ANCHO_CM = 16.51
TEXTO_ALTO_CM = 21.5
# Alto de las imágenes de una figura doble, para que quepa en una página con su texto.
PANEL_ALTO_CM = {'apaisada': 6.4, 'vertical': 7.5}
DPI = 200


# ---------------------------------------------------------------- utilidades

def leer(ruta):
    with open(ruta, encoding='utf-8') as f:
        return f.read()


def escribir(ruta, texto):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, 'w', encoding='utf-8', newline='\n') as f:
        f.write(texto)


def grupo(s, i):
    """s[i] == '{'. Devuelve (contenido, índice posterior a la llave de cierre)."""
    if i >= len(s) or s[i] != '{':
        raise ValueError('se esperaba { en %d: %r' % (i, s[i:i + 40]))
    prof = 0
    j = i
    while j < len(s):
        c = s[j]
        if c == '\\':
            j += 2
            continue
        if c == '{':
            prof += 1
        elif c == '}':
            prof -= 1
            if prof == 0:
                return s[i + 1:j], j + 1
        j += 1
    raise ValueError('llave sin cerrar en %d' % i)


def opcional(s, i):
    """Si s[i] == '[' devuelve (contenido, fin); si no, (None, i)."""
    if i < len(s) and s[i] == '[':
        prof = 0
        j = i
        while j < len(s):
            if s[j] == '{':
                prof += 1
            elif s[j] == '}':
                prof -= 1
            elif s[j] == ']' and prof == 0:
                return s[i + 1:j], j + 1
            j += 1
    return None, i


def saltar_espacios(s, i):
    while i < len(s) and s[i] in ' \t\n':
        i += 1
    return i


def reemplazar_cmd(s, nombre, nargs, fn, opt=False, espacios=True):
    """Sustituye \\nombre[opt]{a1}...{an} por fn(args, opt)."""
    patron = re.compile(r'\\' + re.escape(nombre) + r'(?![A-Za-z@])')
    salida = []
    pos = 0
    while True:
        m = patron.search(s, pos)
        if not m:
            break
        i = m.end()
        o = None
        try:
            if opt:
                j = saltar_espacios(s, i) if espacios else i
                o, j2 = opcional(s, j)
                if o is not None:
                    i = j2
            args = []
            for _ in range(nargs):
                j = saltar_espacios(s, i) if espacios else i
                a, i = grupo(s, j)
                args.append(a)
        except ValueError:
            salida.append(s[pos:m.end()])
            pos = m.end()
            continue
        salida.append(s[pos:m.start()])
        salida.append(fn(args, o))
        pos = i
    salida.append(s[pos:])
    return ''.join(salida)


def quitar_comentarios(texto):
    lineas = texto.split('\n')
    salida = []
    literal = False
    for linea in lineas:
        if re.search(r'\\begin\{(lstlisting|verbatim)\}', linea):
            literal = True
        if literal:
            salida.append(linea + '\n')
            if re.search(r'\\end\{(lstlisting|verbatim)\}', linea):
                literal = False
            continue
        corte = None
        k = 0
        while k < len(linea):
            if linea[k] == '\\':
                k += 2
                continue
            if linea[k] == '%':
                corte = k
                break
            k += 1
        if corte is None:
            salida.append(linea + '\n')
        else:
            salida.append(linea[:corte])
    return ''.join(salida)


def aplanar(raiz, ruta, visitados=None):
    visitados = visitados or set()
    if not ruta.endswith('.tex'):
        ruta += '.tex'
    completo = os.path.join(raiz, ruta)
    if completo in visitados or not os.path.exists(completo):
        return ''
    texto = quitar_comentarios(leer(completo))

    def sub(m):
        return aplanar(raiz, m.group(1), visitados | {completo})
    return re.sub(r'\\input\{([^}]*)\}', sub, texto)


def insertar_listados(raiz, texto):
    """Copia el contenido de cada \\lstinputlisting, que pandoc no resuelve."""
    def sub(m):
        contenido = leer(os.path.join(raiz, m.group(2))).lstrip('\ufeff').strip('\n')
        return '\\begin{lstlisting}%s\n%s\n\\end{lstlisting}' % (m.group(1) or '', contenido)
    return re.sub(r'\\lstinputlisting(\[(?:[^\[\]{}]|\{[^{}]*\})*\])?\{([^}]*)\}', sub, texto)


# ------------------------------------------------------- datos de compilación

def leer_aux(ruta):
    etiquetas = {}
    if not os.path.exists(ruta):
        return etiquetas
    for linea in leer(ruta).split('\n'):
        if linea.startswith('\\newlabel{'):
            try:
                clave, i = grupo(linea, len('\\newlabel'))
                datos, _ = grupo(linea, i)
                numero, _ = grupo(datos, 0)
                etiquetas[clave] = numero
            except ValueError:
                pass
    return etiquetas


def leer_lista(ruta, tipo):
    """Entradas (numero, titulo) de un .lof o .lot, en orden."""
    entradas = []
    if not os.path.exists(ruta):
        return entradas
    texto = leer(ruta)
    pat = '\\contentsline {%s}' % tipo
    pos = 0
    while True:
        k = texto.find(pat, pos)
        if k < 0:
            break
        i = k + len(pat)
        try:
            cuerpo, i = grupo(texto, i)
        except ValueError:
            pos = k + 1
            continue
        pos = i
        numero = ''
        m = re.search(r'\\numberline\s*', cuerpo)
        titulo = cuerpo
        if m:
            numero, j = grupo(cuerpo, m.end())
            titulo = cuerpo[j:]
            if titulo.startswith('{'):
                titulo, _ = grupo(titulo, 0)
        titulo = re.sub(r'\\ignorespaces\s*', '', titulo)
        titulo = titulo.replace('\\relax', '').replace('\\nobreakspace {}', '~')
        entradas.append((numero.strip(), titulo.strip()))
    return entradas


# ------------------------------------------------------------ transformaciones

def expandir_macros(texto, preservar=()):
    definiciones = {}
    pat = re.compile(r'\\(?:re)?newcommand\*?\s*(?:\{\\([A-Za-z@]+)\}|\\([A-Za-z@]+))\s*(?:\[(\d)\])?\s*(?:\[([^\]]*)\]\s*)?')
    salida = []
    pos = 0
    while True:
        m = pat.search(texto, pos)
        if not m:
            break
        nombre = m.group(1) or m.group(2)
        nargs = int(m.group(3) or 0)
        defecto = m.group(4)
        try:
            cuerpo, fin = grupo(texto, m.end())
        except ValueError:
            salida.append(texto[pos:m.end()])
            pos = m.end()
            continue
        salida.append(texto[pos:m.start()])
        pos = fin
        if nombre in preservar:
            salida.append(texto[m.start():fin])
        else:
            definiciones[nombre] = (nargs, cuerpo, defecto)
    salida.append(texto[pos:])
    texto = ''.join(salida)
    for _ in range(10):
        anterior = texto
        for nombre, (nargs, cuerpo, defecto) in definiciones.items():
            if defecto is not None:
                # Primer argumento opcional con valor por omisión (\newcommand{\x}[n][def]).
                def fn(args, o, cuerpo=cuerpo, defecto=defecto):
                    r = cuerpo
                    for k, a in enumerate([defecto if o is None else o] + args, 1):
                        r = r.replace('#%d' % k, a)
                    return r
                texto = reemplazar_cmd(texto, nombre, nargs - 1, fn, opt=True)
                continue
            def fn(args, _o, cuerpo=cuerpo):
                r = cuerpo
                for k, a in enumerate(args, 1):
                    r = r.replace('#%d' % k, a)
                return r
            texto = reemplazar_cmd(texto, nombre, nargs, fn)
        if texto == anterior:
            break
    return texto


def extraer_tikzset(texto):
    bloques = []

    def fn(args, _o):
        bloques.append('\\tikzset{' + args[0] + '}')
        return ''
    texto = reemplazar_cmd(texto, 'tikzset', 1, fn)
    return texto, bloques


def ancho_imagen(opciones, por_defecto=None):
    if opciones:
        m = re.search(r'width\s*=\s*([\d.]*)\s*\\(linewidth|textwidth|columnwidth)', opciones)
        if m:
            f = float(m.group(1) or 1)
            return '%.2f\\textwidth' % min(f, 1.0)
        m = re.search(r'width\s*=\s*([\d.]+\s*(cm|mm|in|pt))', opciones)
        if m:
            return m.group(1).replace(' ', '')
    return por_defecto


def normalizar_imagenes(texto, raiz, por_defecto=None):
    def fn(args, o):
        ruta = args[0].strip()
        if not os.path.splitext(ruta)[1]:
            for ext in ('.png', '.jpg', '.jpeg'):
                if os.path.exists(os.path.join(raiz, ruta + ext)):
                    ruta += ext
                    break
        ancho = ancho_imagen(o, por_defecto)
        if ancho:
            return '\\includegraphics[width=%s]{%s}' % (ancho, ruta)
        return '\\includegraphics{%s}' % ruta
    return reemplazar_cmd(texto, 'includegraphics', 1, fn, opt=True)


def extraer_caption(cuerpo):
    m = re.search(r'\\caption(?![A-Za-z*])', cuerpo)
    if not m:
        return None, None, cuerpo
    i = m.end()
    corto, i = opcional(cuerpo, i)
    texto, fin = grupo(cuerpo, i)
    resto = cuerpo[:m.start()] + cuerpo[fin:]
    lab = re.search(r'\\label\{([^}]*)\}', resto)
    etiqueta = lab.group(1) if lab else None
    if lab:
        resto = resto[:lab.start()] + resto[lab.end():]
    return texto, etiqueta, resto


class Renderizador:
    def __init__(self, dir_figs, preambulo_tikz, bloques_tikz):
        self.dir = dir_figs
        self.n = 0
        self.preambulo = preambulo_tikz
        self.bloques = bloques_tikz

    def agregar(self, cuerpo):
        self.n += 1
        nombre = 'fig-%02d' % self.n
        cuerpo = cuerpo.replace('\\textwidth', '\\linewidth')
        doc = (
            '\\documentclass[varwidth=%.2fcm,border=6pt]{standalone}\n'
            '\\usepackage[T1]{fontenc}\n\\usepackage[utf8]{inputenc}\n'
            '\\IfFileExists{lmodern.sty}{\\usepackage{lmodern}}{}\n'
            '\\usepackage[spanish]{babel}\n\\usepackage[table]{xcolor}\n'
            '\\usepackage{amsmath,amssymb,graphicx,setspace,array}\n'
            '\\graphicspath{{../../../}}\n'
            '\\usepackage{tikz}\n%s\n%s\n'
            '\\begin{document}\n%s\n\\end{document}\n'
        ) % (TEXTO_ANCHO_CM, self.preambulo, '\n'.join(self.bloques), cuerpo.strip())
        escribir(os.path.join(self.dir, nombre + '.tex'), doc)
        return '\\includegraphics[width=ZZANCHO-%s]{build/word-src/figs/%s.png}' % (nombre, nombre)


def ajustar_paneles(contenido, raiz):
    """Las imágenes de una figura con varias van apiladas: limita su alto."""
    pat = re.compile(r'\\includegraphics\[width=([\d.]+)\\textwidth\]\{([^}]*\.png)\}')
    if contenido.count('\\includegraphics') < 2:
        return contenido

    def fn(m):
        w, h = tam_png(os.path.join(raiz, m.group(2)))
        ancho = min(float(m.group(1)), 0.86) * TEXTO_ANCHO_CM
        return '\\includegraphics[width=%.2fcm]{%s}' % (min(ancho, PANEL_ALTO_CM['apaisada' if w > h else 'vertical'] * w / h), m.group(2))
    return pat.sub(fn, contenido)


def procesar_figuras(texto, raiz, entradas_lof, rend):
    pat = re.compile(r'\\begin\{figure\*?\}(\[[^\]]*\])?(.*?)\\end\{figure\*?\}', re.S)
    idx = [0]

    def fn(m):
        cuerpo = m.group(2)
        tras = ''
        mc = re.search(r'\\caption(?![A-Za-z*])', cuerpo)
        if mc:
            _, jc = opcional(cuerpo, mc.end())
            try:
                _, jc = grupo(cuerpo, jc)
                cola = cuerpo[jc:]
                ml = re.match(r'\s*\\label\{[^}]*\}', cola)
                if ml:
                    jc += ml.end()
                    cola = cuerpo[jc:]
                limpio = re.sub(r'\\(smallskip|medskip|par|footnotesize|small)\b', ' ', cola).strip()
                if limpio and '\\includegraphics' not in cola and 'tikzpicture' not in cola:
                    tras = limpio
                    cuerpo = cuerpo[:jc]
            except ValueError:
                pass
        cap, etiqueta, resto = extraer_caption(cuerpo)
        numero = ''
        if cap is not None and idx[0] < len(entradas_lof):
            numero = entradas_lof[idx[0]][0]
            idx[0] += 1
        # pandoc ignora trim y clip: las figuras recortadas se renderizan con LaTeX, como los diagramas.
        recortada = re.search(r'\btrim\s*=', resto)
        if '\\includegraphics' in resto and '\\begin{tikzpicture}' not in resto and not recortada:
            resto = resto.replace('\\centering', '')
            pareja = '\\begin{minipage}' in resto
            resto = re.sub(r'\\begin\{minipage\}(\[[^\]]*\])?\{[^}]*\}', '\n\n', resto)
            resto = resto.replace('\\end{minipage}', '\n\n').replace('\\hfill', '')
            resto = re.sub(r'\\par\b', '\n\n', resto)
            contenido = normalizar_imagenes(resto, raiz, '0.80\\textwidth' if pareja else None)
            if pareja:
                contenido = re.sub(r'(\\includegraphics[^\n]*?\})', r'\n\n\1\n\n', contenido)
            contenido = ajustar_paneles(contenido, raiz)
        else:
            contenido = rend.agregar(resto)
        r = '\\begin{figure}[htbp]\n\\centering\n' + contenido.strip() + '\n'
        if cap is not None:
            prefijo = ('Figura %s: ' % numero) if numero else ''
            r += '\\caption{' + prefijo + cap + '}'
            if etiqueta:
                r += '\\label{' + etiqueta + '}'
            r += '\n'
        r += '\\end{figure}'
        if tras:
            r += '\n\nZZLEYENDA ' + tras + '\n\n'
        return r
    texto = pat.sub(fn, texto)
    # TikZ fuera de figuras.
    pat_tikz = re.compile(r'(\\resizebox\{[^}]*\}\{[^}]*\}\{\s*)?\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}(\s*\})?', re.S)
    texto = pat_tikz.sub(lambda m: rend.agregar(m.group(0)), texto)
    return texto


def limpiar_spec(spec):
    salida = []
    i = 0
    while i < len(spec):
        c = spec[i]
        if c in '@!<>' and i + 1 < len(spec) and spec[i + 1] == '{':
            _, i = grupo(spec, i + 1)
            continue
        if c in 'Lpmb' and i + 1 < len(spec) and spec[i + 1] == '{':
            w, i = grupo(spec, i + 1)
            salida.append('p{%s}' % ancho_columna(w))
            continue
        if c == 'X':
            salida.append('p{0.45\\linewidth}')
        elif c in 'lcr|':
            salida.append(c)
        i += 1
    return ''.join(salida)


def ancho_columna(w):
    w = w.strip()
    if '\\dimexpr' in w:
        m = re.search(r'([\d.]+)\\(linewidth|textwidth)', w)
        return '%s\\linewidth' % (m.group(1) if m else '0.25')
    m = re.fullmatch(r'([\d.]*)\s*\\(linewidth|textwidth|columnwidth)', w)
    if m:
        return '%.3f\\linewidth' % float(m.group(1) or 1)
    m = re.fullmatch(r'([\d.]+)\s*(cm|mm|in|pt)', w)
    if m:
        v = float(m.group(1))
        cm = {'cm': v, 'mm': v / 10, 'in': v * 2.54, 'pt': v / 72.27 * 2.54}[m.group(2)]
        return '%.3f\\linewidth' % min(cm / TEXTO_ANCHO_CM, 1)
    return '0.25\\linewidth'


def procesar_tablas(texto, entradas_lot):
    pat = re.compile(r'\\begin\{(table|longtable)\}(.*?)\\end\{\1\}', re.S)
    idx = [0]

    def numero_sig():
        if idx[0] < len(entradas_lot):
            n = entradas_lot[idx[0]][0]
            idx[0] += 1
            return n
        return ''

    def fn(m):
        tipo = m.group(1)
        cuerpo = m.group(2)
        if tipo == 'table':
            cap, etiqueta, resto = extraer_caption(cuerpo)
            resto = re.sub(r'^\s*\[[^\]]*\]', '', resto)
            r = '\\begin{table}\n'
            if cap is not None:
                n = numero_sig()
                r += '\\caption{%s%s}' % (('Tabla %s: ' % n) if n else '', cap)
                if etiqueta:
                    r += '\\label{%s}' % etiqueta
                r += '\n'
            return r + resto + '\n\\end{table}'
        # longtable -> table + tabular
        _, i = opcional(cuerpo, 0)
        spec, i = grupo(cuerpo, i)
        contenido = cuerpo[i:]
        cap = etiqueta = None
        mc = re.search(r'\\caption(?![A-Za-z*])', contenido)
        if mc:
            _, j = opcional(contenido, mc.end())
            cap, j = grupo(contenido, j)
            ml = re.match(r'\s*\\label\{([^}]*)\}', contenido[j:])
            if ml:
                etiqueta = ml.group(1)
                j += ml.end()
            mb = re.match(r'\s*\\\\(\[[^\]]*\])?', contenido[j:])
            if mb:
                j += mb.end()
            contenido = contenido[:mc.start()] + contenido[j:]
        if '\\endfirsthead' in contenido and '\\endhead' in contenido:
            a = contenido.index('\\endfirsthead')
            b = contenido.index('\\endhead', a)
            contenido = contenido[:a] + contenido[b + len('\\endhead'):]
        for marca in ('\\endfirsthead', '\\endhead', '\\endfoot', '\\endlastfoot'):
            contenido = contenido.replace(marca, '')
        r = '\\begin{table}\n'
        if cap is not None:
            n = numero_sig()
            r += '\\caption{%s%s}' % (('Tabla %s: ' % n) if n else '', cap)
            if etiqueta:
                r += '\\label{%s}' % etiqueta
            r += '\n'
        r += '\\begin{tabular}{%s}\n%s\n\\end{tabular}\n\\end{table}' % (limpiar_spec(spec), contenido.strip())
        return r
    texto = pat.sub(fn, texto)

    def tabx(args, _o):
        return '\\begin{tabular}{%s}' % limpiar_spec(args[1])
    texto = re.sub(r'\\begin\{tabularx\}', r'\\TABX', texto)
    texto = reemplazar_cmd(texto, 'TABX', 2, tabx)
    texto = texto.replace('\\end{tabularx}', '\\end{tabular}')

    def tab(args, _o):
        return '\\begin{tabular}{%s}' % limpiar_spec(args[0])
    texto = re.sub(r'\\begin\{tabular\}', r'\\TABU', texto)
    texto = reemplazar_cmd(texto, 'TABU', 1, tab, opt=True)

    def multi(args, _o):
        return '\\multicolumn{%s}{l}{%s}' % (args[0], args[2])
    texto = reemplazar_cmd(texto, 'multicolumn', 3, multi)
    return texto


def procesar_listados(texto, etiquetas, nombre_listado):
    pat = re.compile(r'\\begin\{lstlisting\}(\[[^\]]*(?:\{[^}]*\}[^\]]*)*\])?(.*?)\\end\{lstlisting\}', re.S)
    cont = [0]

    def fn(m):
        opciones = (m.group(1) or '')[1:-1]
        codigo = m.group(2)
        cap = None
        mc = re.search(r'caption\s*=\s*', opciones)
        if mc:
            j = mc.end()
            if j < len(opciones) and opciones[j] == '{':
                cap, _ = grupo(opciones, j)
            else:
                cap = re.split(r',', opciones[j:])[0]
        lab = re.search(r'label\s*=\s*\{?([^,}\]]+)\}?', opciones)
        lang = re.search(r'language\s*=\s*\{?([A-Za-z+]+)', opciones)
        r = '\\begin{lstlisting}' + ('[language=%s]' % lang.group(1) if lang else '') + codigo + '\\end{lstlisting}'
        if cap:
            cont[0] += 1
            numero = etiquetas.get(lab.group(1).strip(), '') if lab else ''
            r += '\n\nZZLEYENDA %s %s: %s\n\n' % (nombre_listado, numero, cap)
        return r
    return pat.sub(fn, texto)


def procesar_pendientes(texto, mostrar):
    def fn(args, _o):
        if not mostrar:
            return ''
        return '\\textbf{[Pendiente: %s]}' % args[0]
    return reemplazar_cmd(texto, 'pendiente', 1, fn)


def numerar_anexos(texto):
    k = texto.find('\\appendix')
    if k < 0:
        return texto
    antes, despues = texto[:k], texto[k + len('\\appendix'):]
    pat = re.compile(r'\\(chapter|section|subsection)(\*?)(?![A-Za-z])')
    salida = []
    pos = 0
    letra = 0
    sec = sub = 0
    for m in pat.finditer(despues):
        if m.start() < pos:
            continue
        i = m.end()
        _, i = opcional(despues, i)
        try:
            titulo, fin = grupo(despues, saltar_espacios(despues, i))
        except ValueError:
            continue
        salida.append(despues[pos:m.start()])
        nivel, estrella = m.group(1), m.group(2)
        if estrella:
            salida.append('\\%s*{%s}' % (nivel, titulo))
        elif nivel == 'chapter':
            letra += 1
            sec = sub = 0
            salida.append('\\chapter*{Anexo %s. %s}' % (chr(64 + letra), titulo))
        elif nivel == 'section':
            sec += 1
            sub = 0
            salida.append('\\section*{%s.%d %s}' % (chr(64 + letra), sec, titulo))
        else:
            sub += 1
            salida.append('\\subsection*{%s.%d.%d %s}' % (chr(64 + letra), sec, sub, titulo))
        pos = fin
    salida.append(despues[pos:])
    return antes + ''.join(salida)


def portada(cuerpo_titulo):
    t = cuerpo_titulo
    t = re.sub(r'\\(LARGE|Large|large|normalsize|small|huge|Huge)\b\s*', '', t)
    t = re.sub(r'\{\s*\\bfseries\s*', r'\\textbf{', t)
    t = t.replace('\\par}', '}\n\n')
    t = re.sub(r'\\par\b', '\n\n', t)
    t = re.sub(r'\\\\\s*\[[^\]]*\]', r'\\\\ ', t)
    t = re.sub(r'\\(vspace|hspace)\*?\{[^}]*\}', '\n\n', t)
    t = re.sub(r'\\(medskip|smallskip|bigskip|centering|vfill)\b', '\n\n', t)
    t = t.replace('\\hfill', ', ')
    t = re.sub(r'\s*\\quad\b\s*', '~~~', t)
    t = normalizar_imagenes(t, '', None)
    return '\nZZPORTADAINIZZ\n\n' + t + '\n\nZZPORTADAFINZZ\n\nZZSALTOZZ\n\n'


def limpieza_general(texto):
    quitar1 = ['hypersetup', 'pagenumbering', 'thispagestyle', 'pagestyle', 'setstretch',
               'vspace', 'vspace*', 'hspace', 'hspace*', 'bibliographystyle']
    for c in quitar1:
        texto = reemplazar_cmd(texto, c, 1, lambda a, o: '')
    texto = reemplazar_cmd(texto, 'setcounter', 2, lambda a, o: '')
    texto = reemplazar_cmd(texto, 'setlength', 2, lambda a, o: '')
    texto = reemplazar_cmd(texto, 'addcontentsline', 3, lambda a, o: '')
    texto = reemplazar_cmd(texto, 'rowcolor', 1, lambda a, o: '', opt=True)
    def celda(a, o):
        if o and o.strip().upper() == 'HTML' and re.fullmatch(r'[0-9A-Fa-f]{6}', a[0].strip()):
            return 'ZZCOLOR%s ' % a[0].strip().upper()
        return ''
    texto = reemplazar_cmd(texto, 'cellcolor', 1, celda, opt=True)
    texto = reemplazar_cmd(texto, 'rule', 2, lambda a, o: '\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_', opt=True)
    texto = reemplazar_cmd(texto, 'say', 1, lambda a, o: '\u201c%s\u201d' % a[0])
    texto = reemplazar_cmd(texto, 'paragraph', 1, lambda a, o: '\\textbf{%s}' % a[0])
    texto = reemplazar_cmd(texto, 'preliminar', 1, lambda a, o: '\\chapter*{%s}' % a[0])
    texto = re.sub(r'\\allowbreak(\{\})?', '', texto)
    texto = re.sub(r'\\\\\*', r'\\\\', texto)
    texto = re.sub(r'\\\\\s*\[[^\]]*\]', r'\\\\', texto)
    for c in ['phantomsection', 'noindent', 'medskip', 'smallskip', 'bigskip', 'clearpage',
              'newpage', 'pagebreak', 'cleardoublepage', 'begingroup', 'endgroup', 'vfill', 'hfill',
              'raggedright', 'arraybackslash', 'small', 'footnotesize', 'scriptsize', 'tiny',
              'normalsize', 'large', 'Large', 'LARGE', 'protect']:
        texto = re.sub(r'\\' + c + r'(?![A-Za-z])\s?', '', texto)
    texto = texto.replace('\\-', '')
    return texto


def resolver_refs(texto, etiquetas):
    def fn(args, _o):
        return etiquetas.get(args[0].strip(), '??')
    for c in ('ref', 'autoref', 'cref'):
        texto = reemplazar_cmd(texto, c, 1, fn, espacios=False)
    texto = reemplazar_cmd(texto, 'pageref', 1, lambda a, o: '', espacios=False)
    return texto


# ---------------------------------------------------------------- autorización

def autorizacion_xml(raiz):
    """Construye en OpenXML la hoja de autorización a partir de sus fuentes LaTeX."""
    from xml.sax.saxutils import escape
    src = quitar_comentarios(leer(os.path.join(raiz, 'capitulos', '_autorizacion.tex')))
    integ = quitar_comentarios(leer(os.path.join(raiz, 'capitulos', '_integrantes.tex')))
    firmas = quitar_comentarios(leer(os.path.join(raiz, 'capitulos', '_firmas.tex')))
    titulo = re.search(r'\\chapter\*\{\\centering\s*([^}]*)\}', src).group(1).strip()
    aprobacion = re.search(r'\\noindent\s+(Memoria realizada.*?)\n\s*\n', src, re.S).group(1)
    grado = re.search(r'\\bfseries\s+([^}]*)\}', src).group(1).strip()
    mencion = re.search(r'\\medskip\s*\n\s*([^\n\\]+)\n\\end\{center\}', src).group(1).strip()
    memoria = re.search(r'\\textbf\{Memoria:\}\s*([^\n]*)', src).group(1).strip()
    lugar = re.search(r'\\noindent\s+(Texcoco[^\n]*)', src).group(1)
    personas = [re.sub(r'\\\\(\[[^\]]*\])?|\\par', '', l).split('\\quad')
                for l in integ.strip().splitlines() if l.strip()]
    bloques = re.findall(r'\\rule\{\\linewidth\}\{0.4pt\}\\\\\[2mm\]\s*(.*?)\\\\\s*(.*?)\s*\\end\{minipage\}', firmas, re.S)

    def limpio(t):
        return re.sub(r'\s+', ' ', t).strip()

    def run(t, extra=''):
        return '<w:r><w:rPr>%s</w:rPr><w:t xml:space="preserve">%s</w:t></w:r>' % (extra, escape(t))

    def par(contenido, jc='both', antes=0, despues=120, extra_ppr=''):
        return ('<w:p><w:pPr><w:spacing w:before="%d" w:after="%d" w:line="276" w:lineRule="auto"/>'
                '<w:ind w:firstLine="0"/><w:jc w:val="%s"/>%s</w:pPr>%s</w:p>') % (antes, despues, jc, extra_ppr, contenido)

    # El nivel de esquema incluye la hoja en el índice general, como en el PDF.
    x = [par(run(titulo, '<w:b/><w:sz w:val="40"/>'), 'center', 1600, 600, '<w:outlineLvl w:val="0"/>')]
    x.append(par(run(limpio(aprobacion)), 'both', 0, 360))
    x.append(par(run(grado, '<w:b/><w:sz w:val="28"/>'), 'center', 120, 60))
    x.append(par(run(mencion), 'center', 0, 360))
    x.append(par(run('Memoria:', '<w:b/>') + run(' ' + limpio(memoria)), 'left', 0, 240))
    for p in personas:
        x.append(par(run(limpio(p[0]) + '     ' + limpio(p[1])), 'center', 0, 80))
    # Fecha en blanco: los espacios subrayados sustituyen a las líneas del PDF.
    partes = re.split(r'\\rule\{[^}]*\}\{[^}]*\}', lugar)
    anchos = [8, 22, 12]
    fecha = ''
    for i, t in enumerate(partes):
        fecha += run(t)
        if i < len(anchos) and i < len(partes) - 1:
            fecha += run('\u00a0' * anchos[i], '<w:u w:val="single"/>')
    x.append(par(fecha, 'left', 360, 1400))
    celdas = ''
    for nombre, cargo in bloques:
        celdas += ('<w:tc><w:tcPr><w:tcW w:w="4500" w:type="dxa"/></w:tcPr>'
                   + par(run(limpio(nombre)), 'center', 120, 0,
                         '<w:pBdr><w:top w:val="single" w:sz="6" w:space="6" w:color="000000"/></w:pBdr>')
                   + par(run(limpio(cargo)), 'center', 0, 0) + '</w:tc>')
        if len(celdas) and celdas.count('<w:tc>') == 1:
            celdas += '<w:tc><w:tcPr><w:tcW w:w="400" w:type="dxa"/></w:tcPr><w:p/></w:tc>'
    x.append('<w:tbl><w:tblPr><w:tblW w:w="9400" w:type="dxa"/><w:jc w:val="center"/>'
             '<w:tblBorders><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/>'
             '<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>'
             '<w:tblLayout w:type="fixed"/><w:tblLook w:val="0000" w:firstRow="0" w:lastRow="0" '
             'w:firstColumn="0" w:lastColumn="0" w:noHBand="1" w:noVBand="1"/></w:tblPr><w:tblGrid><w:gridCol w:w="4500"/>'
             '<w:gridCol w:w="400"/><w:gridCol w:w="4500"/></w:tblGrid><w:tr>' + celdas + '</w:tr></w:tbl>')
    return ''.join(x)


# ---------------------------------------------------------------- etapas

def etapa_prep(raiz):
    tesis = quitar_comentarios(leer(os.path.join(raiz, 'tesis.tex')))
    interruptores = re.findall(r'\\mostrarpendientes(true|false)', tesis)
    mostrar = bool(interruptores) and interruptores[-1] == 'true'
    librerias = '\n'.join(re.findall(r'\\usetikzlibrary\{[^}]*\}', tesis))
    m = re.search(r'\\renewcommand\{\\lstlistingname\}\{([^}]*)\}', tesis)
    nombre_listado = m.group(1) if m else 'Listado'
    cuerpo = tesis.split('\\begin{document}', 1)[1].rsplit('\\end{document}', 1)[0]
    cuerpo = cuerpo.replace('\\let\\clearpage\\relax', '')
    cuerpo = cuerpo.replace('\\pagenumbering{arabic}', '\n\nZZARABIGOSZZ\n\n')
    cuerpo = re.sub(r'\\input\{capitulos/_autorizacion\}', '\n\nZZAUTORIZACIONZZ\n\n', cuerpo)
    cuerpo = re.sub(r'\\input\{([^}]*)\}', lambda mm: aplanar(raiz, mm.group(1)), cuerpo)

    salida_dir = os.path.join(raiz, 'build', 'word-src')
    figs = os.path.join(salida_dir, 'figs')
    os.makedirs(figs, exist_ok=True)
    for f in os.listdir(figs):
        if f.startswith('fig-'):
            os.remove(os.path.join(figs, f))

    pdfdir = os.path.join(raiz, 'build', 'word-pdf')
    etiquetas = leer_aux(os.path.join(pdfdir, 'tesis.aux'))
    lof = leer_lista(os.path.join(pdfdir, 'tesis.lof'), 'figure')
    lot = leer_lista(os.path.join(pdfdir, 'tesis.lot'), 'table')

    cuerpo = procesar_pendientes(cuerpo, mostrar)
    cuerpo = expandir_macros(cuerpo)
    cuerpo, bloques = extraer_tikzset(cuerpo)
    mt = re.search(r'\\begin\{titlepage\}(.*?)\\end\{titlepage\}', cuerpo, re.S)
    if mt:
        cuerpo = cuerpo[:mt.start()] + portada(mt.group(1)) + cuerpo[mt.end():]
    rend = Renderizador(figs, librerias, bloques)
    cuerpo = procesar_figuras(cuerpo, raiz, lof, rend)
    cuerpo = procesar_tablas(cuerpo, lot)
    cuerpo = procesar_listados(insertar_listados(raiz, cuerpo), etiquetas, nombre_listado)
    cuerpo = resolver_refs(cuerpo, etiquetas)
    cuerpo = numerar_anexos(cuerpo)

    def lista(titulo, entradas, prefijo):
        r = '\n\nZZSINTOC %s\n\n' % titulo
        for n, t in entradas:
            r += 'ZZENTRADA %s %s: %s\n\n' % (prefijo, n, resolver_refs(t, etiquetas))
        return r + 'ZZSALTOZZ\n\n'
    cuerpo = cuerpo.replace('\\tableofcontents', '\n\nZZTOCZZ\n\nZZSALTOZZ\n\n')
    cuerpo = cuerpo.replace('\\listoffigures', lista('Índice de figuras', lof, 'Figura'))
    cuerpo = cuerpo.replace('\\listoftables', lista('Índice de tablas', lot, 'Tabla'))
    cuerpo = re.sub(r'\\printbibliography(\[[^\]]*\])?', '\n\n\\\\chapter*{Referencias}\n\nZZREFSZZ\n\n', cuerpo)
    escribir(os.path.join(salida_dir, 'autorizacion.xml'), autorizacion_xml(raiz))
    cuerpo = cuerpo.replace('ZZAUTORIZACIONZZ', 'ZZAUTORIZACIONZZ\n\nZZSALTOZZ')
    cuerpo = limpieza_general(cuerpo)
    cuerpo = re.sub(r'\n{3,}', '\n\n', cuerpo)

    doc = ('\\documentclass{report}\n\\begin{document}\n' + cuerpo + '\n\\end{document}\n')
    escribir(os.path.join(salida_dir, 'tesis-word.tex'), doc)
    print('figuras a renderizar: %d; entradas lof=%d lot=%d etiquetas=%d; pendientes visibles=%s'
          % (rend.n, len(lof), len(lot), len(etiquetas), mostrar))


def tam_png(ruta):
    with open(ruta, 'rb') as f:
        cab = f.read(24)
    return struct.unpack('>II', cab[16:24])


def etapa_final(raiz):
    ruta = os.path.join(raiz, 'build', 'word-src', 'tesis-word.tex')
    texto = leer(ruta)

    def fn(m):
        nombre = m.group(1)
        png = os.path.join(raiz, 'build', 'word-src', 'figs', nombre + '.png')
        if not os.path.exists(png):
            print('AVISO: falta %s.png' % nombre)
            return '10cm'
        w, h = tam_png(png)
        dpi = 150 if nombre == 'autorizacion' else DPI
        wcm, hcm = w / dpi * 2.54, h / dpi * 2.54
        esc = min(1.0, TEXTO_ANCHO_CM / wcm, TEXTO_ALTO_CM / hcm)
        return '%.2fcm' % (wcm * esc)
    texto = re.sub(r'ZZANCHO-([A-Za-z0-9-]+)', fn, texto)
    escribir(ruta, texto)


# ------------------------------------------------------- reference.docx

BORDES = ('<w:tblBorders>' + ''.join(
    '<w:%s w:val="single" w:sz="4" w:space="0" w:color="000000"/>' % b
    for b in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV')) + '</w:tblBorders>')
FUENTE = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>'


def ajustar_estilo(styles, style_id, fn):
    pat = re.compile(r'(<w:style\b[^>]*w:styleId="%s"[^>]*>)(.*?)(</w:style>)' % re.escape(style_id), re.S)
    return pat.sub(lambda m: m.group(1) + fn(m.group(2)) + m.group(3), styles, count=1)


def poner_ppr(cuerpo, fragmento, quitar=()):
    for q in quitar:
        cuerpo = re.sub(r'<w:%s\b[^>]*/>' % q, '', cuerpo)
    if '<w:pPr>' in cuerpo:
        return cuerpo.replace('<w:pPr>', '<w:pPr>' + fragmento, 1)
    if '<w:pPr/>' in cuerpo:
        return cuerpo.replace('<w:pPr/>', '<w:pPr>' + fragmento + '</w:pPr>', 1)
    m = re.search(r'<w:rPr>', cuerpo)
    if m:
        return cuerpo[:m.start()] + '<w:pPr>' + fragmento + '</w:pPr>' + cuerpo[m.start():]
    return cuerpo + '<w:pPr>' + fragmento + '</w:pPr>'


def etapa_ref(raiz):
    base = os.path.join(raiz, 'build', 'word-src', 'ref-base.docx')
    dest = os.path.join(raiz, 'build', 'word-src', 'referencia.docx')
    zin = zipfile.ZipFile(base)
    archivos = {n: zin.read(n) for n in zin.namelist()}
    zin.close()
    st = archivos['word/styles.xml'].decode('utf-8')
    st = re.sub(r'<w:rPrDefault>.*?</w:rPrDefault>',
                '<w:rPrDefault><w:rPr>' + FUENTE + '<w:sz w:val="24"/><w:szCs w:val="24"/>'
                '<w:lang w:val="es-MX" w:eastAsia="en-US" w:bidi="ar-SA"/></w:rPr></w:rPrDefault>', st, flags=re.S)
    st = re.sub(r'<w:pPrDefault>.*?</w:pPrDefault>',
                '<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="360" w:lineRule="auto"/></w:pPr></w:pPrDefault>',
                st, flags=re.S)
    st = re.sub(r'<w:rFonts\b[^>]*Theme[^>]*/>', FUENTE, st)

    def colores(m):
        bloque = m.group(0)
        if 'w:styleId="Hyperlink"' in bloque:
            return bloque
        return re.sub(r'<w:color\b[^>]*/>', '<w:color w:val="000000"/>', bloque)
    st = re.sub(r'<w:style\b.*?</w:style>', colores, st, flags=re.S)
    cuerpo_txt = '<w:spacing w:before="0" w:after="160" w:line="360" w:lineRule="auto"/><w:jc w:val="both"/>'
    for sid in ('BodyText', 'FirstParagraph'):
        st = ajustar_estilo(st, sid, lambda c: poner_ppr(c, cuerpo_txt, ('spacing', 'jc')))
    st = ajustar_estilo(st, 'Compact', lambda c: poner_ppr(
        c, '<w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/>', ('spacing',)))
    for sid in ('ImageCaption', 'TableCaption', 'Caption'):
        st = ajustar_estilo(st, sid, lambda c: poner_ppr(
            c, '<w:jc w:val="center"/><w:spacing w:before="60" w:after="200" w:line="276" w:lineRule="auto"/>',
            ('jc', 'spacing')))
    st = ajustar_estilo(st, 'CaptionedFigure', lambda c: poner_ppr(c, '<w:jc w:val="center"/>', ('jc',)))
    st = ajustar_estilo(st, 'ImageCaption', lambda c: poner_ppr(
        c, '<w:keepNext/><w:jc w:val="center"/><w:spacing w:before="60" w:after="40" w:line="276" w:lineRule="auto"/>',
        ('keepNext', 'jc', 'spacing')))
    st = ajustar_estilo(st, 'Heading1', lambda c: poner_ppr(c, '<w:pageBreakBefore/>', ('pageBreakBefore',)))

    # Negrita, y un tabulador tras el número que deja espacio a los de tres niveles.
    def titulo(pos):
        def fn(c):
            c = re.sub(r'<w:tabs>.*?</w:tabs>', '', c, flags=re.S)
            tab = '<w:tabs><w:tab w:val="left" w:pos="%d"/></w:tabs>' % pos
            c = c.replace('<w:spacing', tab + '<w:spacing', 1) if '<w:spacing' in c else poner_ppr(c, tab)
            c = re.sub(r'<w:b(Cs)?\b[^>]*/>', '', c)
            return re.sub(r'(<w:rPr>(?:\s*<w:rFonts\b[^>]*/>)?)', r'\1<w:b/><w:bCs/>', c, count=1)
        return fn
    for sid, pos in (('Heading1', 560), ('Heading2', 720), ('Heading3', 960)):
        st = ajustar_estilo(st, sid, titulo(pos))

    def tabla(c):
        c = re.sub(r'<w:tblBorders>.*?</w:tblBorders>', '', c, flags=re.S)
        if '<w:tblPr>' in c:
            return c.replace('<w:tblPr>', '<w:tblPr>' + BORDES, 1)
        return c.replace('<w:tblPr/>', '<w:tblPr>' + BORDES + '</w:tblPr>', 1)
    st = ajustar_estilo(st, 'Table', tabla)
    extra = (
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="Portada"><w:name w:val="Portada"/>'
        '<w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:jc w:val="center"/>'
        '<w:spacing w:before="120" w:after="200" w:line="276" w:lineRule="auto"/></w:pPr></w:style>'
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="TextoTabla"><w:name w:val="Texto de tabla"/>'
        '<w:basedOn w:val="Normal"/><w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/></w:pPr>'
        '<w:rPr><w:sz w:val="19"/><w:szCs w:val="19"/></w:rPr></w:style>'
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="Fuente"><w:name w:val="Fuente"/>'
        '<w:basedOn w:val="Normal"/><w:pPr><w:spacing w:before="0" w:after="240" w:line="252" w:lineRule="auto"/>'
        '<w:jc w:val="center"/></w:pPr><w:rPr><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr></w:style>'
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="Leyendadecdigo"><w:name w:val="Leyenda de código"/>'
        '<w:basedOn w:val="Caption"/><w:pPr><w:keepNext w:val="0"/><w:spacing w:before="60" w:after="240" w:line="276" w:lineRule="auto"/>'
        '<w:jc w:val="center"/></w:pPr></w:style>'
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="TrasTabla"><w:name w:val="Tras tabla"/>'
        '<w:basedOn w:val="Normal"/><w:pPr><w:spacing w:before="240" w:after="160" w:line="360" w:lineRule="auto"/>'
        '<w:jc w:val="both"/></w:pPr></w:style>'
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="EntradaLista"><w:name w:val="Entrada de lista"/>'
        '<w:basedOn w:val="Normal"/><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9350"/></w:tabs>'
        '<w:spacing w:before="0" w:after="80" w:line="276" w:lineRule="auto"/><w:ind w:left="360" w:right="720" w:hanging="360"/>'
        '<w:jc w:val="left"/></w:pPr></w:style>'
        '<w:style w:type="character" w:customStyle="1" w:styleId="Pendiente"><w:name w:val="Pendiente"/>'
        '<w:rPr><w:b/><w:color w:val="C00000"/></w:rPr></w:style>'
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="Autorizacion"><w:name w:val="Autorizacion"/>'
        '<w:basedOn w:val="Normal"/><w:pPr><w:jc w:val="center"/></w:pPr></w:style>'
    )
    if 'w:styleId="TOCHeading"' not in st:
        extra += ('<w:style w:type="paragraph" w:styleId="TOCHeading"><w:name w:val="TOC Heading"/>'
                  '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:before="240" w:after="240"/></w:pPr>'
                  '<w:rPr><w:b/><w:sz w:val="32"/></w:rPr></w:style>')
    else:
        st = ajustar_estilo(st, 'TOCHeading', lambda c: re.sub(r'<w:numPr>.*?</w:numPr>', '', c, flags=re.S))
    st = st.replace('</w:styles>', extra + '</w:styles>')
    archivos['word/styles.xml'] = st.encode('utf-8')
    doc = archivos['word/document.xml'].decode('utf-8')
    doc = re.sub(r'<w:pgSz\b[^>]*/>', '<w:pgSz w:w="12240" w:h="15840"/>', doc)
    doc = re.sub(r'<w:pgMar\b[^>]*/>', '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" '
                 'w:header="720" w:footer="720" w:gutter="0"/>', doc)
    archivos['word/document.xml'] = doc.encode('utf-8')
    with zipfile.ZipFile(dest, 'w', zipfile.ZIP_DEFLATED) as z:
        for n, d in archivos.items():
            z.writestr(n, d)
    print('referencia.docx listo')


def sombrear_celdas(doc):
    def celda(m):
        tc = m.group(0)
        mc = re.search(r'ZZCOLOR([0-9A-F]{6}) ?', tc)
        if not mc:
            return tc
        color = mc.group(1)
        tc = re.sub(r'ZZCOLOR[0-9A-F]{6} ?', '', tc)
        shd = '<w:shd w:val="clear" w:color="auto" w:fill="%s"/>' % color
        if '<w:tcPr>' in tc:
            return tc.replace('<w:tcPr>', '<w:tcPr>' + shd, 1)
        return tc.replace('<w:tc>', '<w:tc><w:tcPr>' + shd + '</w:tcPr>', 1)
    return re.sub(r'<w:tc>.*?</w:tc>', celda, doc, flags=re.S)


PIE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
       '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:pPr>'
       '<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr>'
       '<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
       '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>'
       '</w:p></w:ftr>')


def seccion(formato, inicio=False, portada=False):
    """Página carta con márgenes de 2.54 cm y el número centrado al pie, como en el PDF."""
    return ('<w:sectPr><w:footerReference w:type="default" r:id="rIdPie"/>'
            '<w:footnotePr><w:numRestart w:val="eachSect"/></w:footnotePr>'
            '<w:type w:val="nextPage"/><w:pgSz w:w="12240" w:h="15840"/>'
            '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/>'
            '<w:pgNumType w:fmt="%s"%s/>%s</w:sectPr>'
            % (formato, ' w:start="1"' if inicio else '', '<w:titlePg/>' if portada else ''))


def paginar(doc):
    """Romanos en los preliminares y arábigos desde la introducción; pandoc crea una sección por capítulo."""
    marca = re.compile(r'<w:p>(?:(?!</w:p>).)*ZZARABIGOSZZ(?:(?!</w:p>).)*</w:p>', re.S)
    partes = marca.split(doc)
    if len(partes) != 2:
        raise SystemExit('No se encontró el cambio a números arábigos')
    patron = re.compile(r'<w:sectPr\b.*?</w:sectPr>', re.S)
    # La sección que pandoc abre antes del primer capítulo quedaría vacía, como una página en blanco.
    partes[1] = re.sub(r'^\s*<w:p>\s*<w:pPr>\s*<w:sectPr\b.*?</w:sectPr>\s*</w:pPr>\s*</w:p>', '', partes[1], count=1, flags=re.S)

    def numerar(parte, formato, portada):
        n = [0]

        def fn(_m):
            n[0] += 1
            return seccion(formato, n[0] == 1, portada and n[0] == 1)
        return patron.sub(fn, parte)
    preliminares = numerar(partes[0] + '<w:p><w:pPr><w:sectPr></w:sectPr></w:pPr></w:p>', 'upperRoman', True)
    doc = preliminares + numerar(partes[1], 'decimal', False)
    if 'xmlns:r=' not in doc[:doc.index('<w:body')]:
        doc = doc.replace('<w:document ', '<w:document xmlns:r='
                          '"http://schemas.openxmlformats.org/officeDocument/2006/relationships" ', 1)
    return doc


ANCHO_TEXTO = 9360  # 6.5 pulgadas, en veinteavos de punto


def tabla_diccionario(t):
    """Reparte las cinco columnas del diccionario como en el PDF, en todo el ancho."""
    partes = (3.6, 4.4, 1.2, 1.3, 5.0)
    anchos = [int(p * ANCHO_TEXTO / sum(partes)) for p in partes]
    rejilla = '<w:tblGrid>%s</w:tblGrid>' % ''.join('<w:gridCol w:w="%d"/>' % a for a in anchos)
    t = re.sub(r'<w:tblGrid>.*?</w:tblGrid>', rejilla, t, count=1, flags=re.S)
    t = re.sub(r'<w:tblW\b[^>]*/>', '<w:tblW w:type="pct" w:w="5000"/>', t, count=1)
    if '<w:tblLayout' in t:
        t = re.sub(r'<w:tblLayout\b[^>]*/>', '<w:tblLayout w:type="fixed"/>', t, count=1)
    else:
        t = re.sub(r'(<w:tblW\b[^>]*/>)', r'\1<w:tblLayout w:type="fixed"/>', t, count=1)

    def fila(f):
        celdas = re.findall(r'<w:tc>.*?</w:tc>', f.group(0), flags=re.S)
        if len(celdas) != 5:
            return f.group(0)
        n = [0]

        def celda(c):
            a = '<w:tcW w:w="%d" w:type="dxa"/>' % anchos[n[0]]
            n[0] += 1
            x = re.sub(r'<w:tcW\b[^>]*/>', '', c.group(0))
            x = re.sub(r'<w:tcPr ?/>', '<w:tcPr></w:tcPr>', x)
            return x.replace('<w:tcPr>', '<w:tcPr>' + a, 1) if '<w:tcPr>' in x else x.replace('<w:tc>', '<w:tc><w:tcPr>' + a + '</w:tcPr>', 1)
        return re.sub(r'<w:tc>.*?</w:tc>', celda, f.group(0), flags=re.S)
    return re.sub(r'<w:tr\b(?!P).*?</w:tr>', fila, t, flags=re.S)


def cabeceras_y_espacio(doc):
    """Sombrea la cabecera de las tablas, separa el texto que las sigue y da estilo a su fuente."""
    def tabla(m):
        t = m.group(0)
        if '<w:insideV w:val="nil"/>' in t:
            return t
        objetivo = 2 if 'Referencia (ON DELETE)' in re.sub(r'<[^>]+>', '', t) else 1
        n = [0]

        def fila(f):
            n[0] += 1
            return f.group(0) if n[0] != objetivo else re.sub(r'<w:tc>.*?</w:tc>', celda, f.group(0), flags=re.S)

        def celda(c):
            x, gris = c.group(0), '<w:shd w:val="clear" w:color="auto" w:fill="E6E6E6"/>'
            x = re.sub(r'<w:tcPr ?/>', '<w:tcPr></w:tcPr>', x)
            if '<w:tcPr>' in x:
                return x.replace('</w:tcPr>', gris + '</w:tcPr>', 1)
            return x.replace('<w:tc>', '<w:tc><w:tcPr>' + gris + '</w:tcPr>', 1)
        return re.sub(r'<w:tr\b(?!P).*?</w:tr>', fila, t, flags=re.S)
    doc = re.sub(r'<w:tbl>.*?</w:tbl>', tabla, doc, flags=re.S)

    def siguiente(m):
        fuente = re.sub(r'<[^>]+>', '', m.group(2)).strip().startswith('Fuente:')
        p = re.sub(r'<w:pStyle w:val="(BodyText|FirstParagraph)" ?/>',
                   '<w:pStyle w:val="%s"/>' % ('Fuente' if fuente else 'TrasTabla'), m.group(2), count=1)
        return m.group(1) + p
    return re.sub(r'(</w:tbl>\s*(?:<w:bookmark(?:Start|End)\b[^>]*/>\s*)*)(<w:p>(?:(?!</w:p>).)*</w:p>)', siguiente, doc, flags=re.S)


def ajustar_tablas(doc):
    """Reparte las columnas en el ancho del texto y usa la letra pequeña de las tablas del PDF."""
    def fn(m):
        t = m.group(0).replace('<w:pStyle w:val="Compact" />', '<w:pStyle w:val="TextoTabla" />')
        t = re.sub(r'(<w:rStyle w:val="VerbatimChar" ?/>)', r'\1<w:sz w:val="17"/><w:szCs w:val="17"/>', t)
        if 'Referencia (ON DELETE)' in re.sub(r'<[^>]+>', '', t):
            return tabla_diccionario(t)
        anchos = [int(v) for v in re.findall(r'<w:gridCol w:w="(\d+)"', t)]
        if 'w:type="pct"' not in t or not anchos or 'w:type="fixed"' not in t:
            return t
        total = sum(anchos)
        t = re.sub(r'<w:gridCol w:w="(\d+)"', lambda g: '<w:gridCol w:w="%d"' % (int(g.group(1)) * ANCHO_TEXTO // total), t)
        return re.sub(r'<w:tblW w:type="pct" w:w="\d+" ?/>', '<w:tblW w:type="pct" w:w="5000"/>', t, count=1)
    return re.sub(r'<w:tbl>.*?</w:tbl>', fn, doc, flags=re.S)


def evitar_cortes(doc):
    """No parte filas entre páginas ni separa el encabezado de una tabla o el pie de un código."""
    def tabla(m):
        n = [0]

        def fila(f):
            n[0] += 1
            tr = f.group(0)
            if '<w:trPr>' in tr:
                tr = tr.replace('<w:trPr>', '<w:trPr><w:cantSplit/>', 1)
            else:
                tr = re.sub(r'(<w:tr\b[^>]*>)', r'\1<w:trPr><w:cantSplit/></w:trPr>', tr, count=1)
            if n[0] <= 2:
                tr = re.sub(r'(<w:pStyle w:val="[^"]*" ?/>)', r'\1<w:keepNext/>', tr)
            return tr
        return re.sub(r'<w:tr\b(?!P).*?</w:tr>', fila, m.group(0), flags=re.S)
    doc = re.sub(r'<w:tbl>.*?</w:tbl>', tabla, doc, flags=re.S)
    doc = re.sub(r'(<w:pStyle w:val="SourceCode" ?/>)', r'\1<w:keepNext/>', doc)

    def parrafo(m):
        # Un párrafo solo en negrita es un subtítulo: va con lo que sigue.
        p = m.group(0)
        tramos = [r for r in re.findall(r'<w:r>.*?</w:r>', p, flags=re.S) if '<w:t' in r]
        if tramos and all(re.search(r'<w:b ?/>', r) for r in tramos):
            p = re.sub(r'(<w:pStyle w:val="(?:BodyText|FirstParagraph)" ?/>)', r'\1<w:keepNext/>', p, count=1)
        return p
    return re.sub(r'<w:p>(?:(?!</w:p>).)*</w:p>', parrafo, doc, flags=re.S)


def paginas_en_listas(doc):
    """Añade a los índices de figuras y tablas la página de cada leyenda, con campos que Word actualiza."""
    clave = re.compile(r'^(Figura|Tabla) ([A-Z]?\.?[\d.]*\d):')
    destinos = {}

    def texto_de(p):
        return ''.join(re.findall(r'<w:t\b[^>]*>([^<]*)</w:t>', p)).strip()

    def leyenda(m):
        p = m.group(0)
        c = clave.match(texto_de(p))
        if not c or not re.search(r'w:val="(ImageCaption|TableCaption)"', p) or c.group(0) in destinos:
            return p
        nombre = 'leyenda_%d' % (len(destinos) + 1)
        destinos[c.group(0)] = nombre
        n = 900000 + len(destinos)
        ini = '<w:bookmarkStart w:id="%d" w:name="%s"/>' % (n, nombre)
        return re.sub(r'</w:pPr>', '</w:pPr>' + ini, p, count=1)[:-len('</w:p>')] + '<w:bookmarkEnd w:id="%d"/></w:p>' % n
    parrafo = r'<w:p>(?:(?!</w:p>).)*</w:p>'
    doc = re.sub(parrafo, leyenda, doc, flags=re.S)
    faltan = []

    def entrada(m):
        p = m.group(0)
        if 'w:val="EntradaLista"' not in p:
            return p
        c = clave.match(texto_de(p))
        if not c or c.group(0) not in destinos:
            faltan.append(texto_de(p)[:60])
            return p
        campo = ('<w:r><w:tab/></w:r><w:r><w:fldChar w:fldCharType="begin"/></w:r>'
                 '<w:r><w:instrText xml:space="preserve"> PAGEREF %s \\h </w:instrText></w:r>'
                 '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>0</w:t></w:r>'
                 '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>' % destinos[c.group(0)])
        return p[:-len('</w:p>')] + campo
    doc = re.sub(parrafo, entrada, doc, flags=re.S)
    print('leyendas con marcador: %d; entradas sin leyenda: %s' % (len(destinos), faltan or 'ninguna'))
    return doc


def etapa_post(raiz):
    ruta = os.path.join(raiz, 'build', 'tesis.docx')
    tmp = ruta + '.tmp'
    with zipfile.ZipFile(ruta) as zin:
        archivos = [(i, zin.read(i.filename)) for i in zin.infolist()]
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        for info, datos in archivos:
            if info.filename == 'word/document.xml':
                datos = paginar(paginas_en_listas(cabeceras_y_espacio(evitar_cortes(ajustar_tablas(sombrear_celdas(datos.decode('utf-8'))))))).encode('utf-8')
            if info.filename == 'word/_rels/document.xml.rels':
                datos = datos.replace(b'</Relationships>', b'<Relationship Id="rIdPie" Type="http://schemas.openxmlformats.org/'
                                      b'officeDocument/2006/relationships/footer" Target="pie.xml"/></Relationships>')
            if info.filename == '[Content_Types].xml':
                datos = datos.replace(b'</Types>', b'<Override PartName="/word/pie.xml" ContentType="application/vnd.'
                                      b'openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>')
            if info.filename == 'word/settings.xml':
                s = datos.decode('utf-8')
                if 'w:updateFields' not in s:
                    s = re.sub(r'(<w:settings\b[^>]*>)', r'\1<w:updateFields w:val="true"/>', s, count=1)
                datos = s.encode('utf-8')
            z.writestr(info, datos)
        z.writestr('word/pie.xml', PIE)
    os.replace(tmp, ruta)


if __name__ == '__main__':
    etapa, raiz = sys.argv[1], sys.argv[2]
    {'prep': etapa_prep, 'final': etapa_final, 'ref': etapa_ref, 'post': etapa_post}[etapa](raiz)

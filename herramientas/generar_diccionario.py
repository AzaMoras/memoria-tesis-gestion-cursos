"""Genera las tablas del anexo del diccionario desde la salida de extraer_esquema.sh.

Uso: python -I generar_diccionario.py CARPETA_ESQUEMA PREAMBULO.tex SALIDA.tex [CIERRE.tex]
PREAMBULO contiene el título y la introducción del anexo; CIERRE, lo que va después de las tablas.
"""
import sys
from collections import defaultdict
from pathlib import Path

TECNICAS = {'cache', 'cache_locks', 'failed_jobs', 'job_batches', 'jobs', 'migrations',
            'notifications', 'password_reset_tokens', 'sessions'}


def leer(ruta):
    return [l.split('\t') for l in Path(ruta).read_text(encoding='utf-8').splitlines() if l]


def tex(s):
    return s.replace('_', r'\_\allowbreak{}').replace(',', r',\allowbreak{}')


def main(carpeta, preambulo, salida, cierre=None):
    carpeta = Path(carpeta)
    columnas, unicos, simples, compuestas = (defaultdict(list), defaultdict(list), {}, defaultdict(list))
    for tabla, _, *resto in leer(carpeta / 'columnas.tsv'):
        columnas[tabla].append(resto)
    for tabla, indice, no_unico, cols in leer(carpeta / 'indices.tsv'):
        if no_unico == '0' and indice != 'PRIMARY':
            unicos[tabla].append(f'{tex(indice)} ({tex(cols)})')
    foraneas = leer(carpeta / 'claves-foraneas.tsv')
    for tabla, _, cols, destino, refs, regla in foraneas:
        if ',' not in cols:
            simples[tabla, cols] = f'{tex(destino)}.{tex(refs)} ({regla})'
    for tabla, _, cols, destino, refs, regla in foraneas:
        if ',' in cols:
            compuestas[tabla].append(f'({tex(cols)}) a {tex(destino)} ({tex(refs)}), {regla}')
            for col, ref in zip(cols.split(','), refs.split(',')):
                simples.setdefault((tabla, col), f'{tex(destino)}.{tex(ref)} ({regla})')

    lineas = [r'\begingroup', r'\setstretch{1}', r'\scriptsize', r'\setlength{\tabcolsep}{3pt}', '']
    # MariaDB ordena los nombres sin distinguir mayúsculas: «_» va después de las letras.
    for n, tabla in enumerate(sorted(columnas, key=str.upper), 1):
        titulo = tex(tabla) + (' (técnica de Laravel)' if tabla in TECNICAS else '')
        encabezado = r'\hline\multicolumn{5}{|l|}{\textbf{F.%d}\ \ \textbf{%s}' % (n, titulo)
        lineas += [
            r'\begin{longtable}{|L{3.6cm}|L{4.4cm}|c|c|L{5.0cm}|}',
            encabezado + r'}\\',
            r'\hline\rowcolor[gray]{0.9}\textbf{Columna} & \textbf{Tipo} & \textbf{Nulo} & \textbf{Clave} & '
            r'\textbf{Referencia (ON DELETE)}\\ \hline\endfirsthead',
            encabezado + r' (continuación)}\\ \hline\endhead']
        for col, tipo, nulo, clave in columnas[tabla]:
            lineas.append(' & '.join([tex(col), tex(tipo.lower()), 'Sí' if nulo == 'YES' else 'No', clave,
                                      simples.get((tabla, col), '---')]) + r'\\ \hline')
        for rotulo, valores in (('Índices únicos', unicos[tabla]), ('Claves foráneas compuestas', compuestas[tabla])):
            if valores:
                lineas.append(r'\multicolumn{5}{|L{15.2cm}|}{%s: %s}\\ \hline' % (rotulo, '; '.join(valores)))
        lineas += [r'\end{longtable}', r'\vspace{-4pt}']
    lineas.append(r'\endgroup')
    texto = Path(preambulo).read_text(encoding='utf-8').rstrip('\n') + '\n\n' + '\n'.join(lineas) + '\n'
    if cierre:
        texto += '\n' + Path(cierre).read_text(encoding='utf-8')
    Path(salida).write_text(texto, encoding='utf-8', newline='\n')
    print(f'{len(columnas)} tablas, {sum(map(len, columnas.values()))} columnas -> {salida}')


if __name__ == '__main__':
    main(*sys.argv[1:])

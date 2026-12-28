#!/usr/bin/env python3
"""Genera, desde docs/, los archivos que reúnen el plan:

  - completo.html          : todo el plan en una sola página, sin depender de JS.
  - plan-completo.md, .txt : todo el texto en un archivo (los dos son iguales; el
                             .txt abre en cualquier navegador o asistente).
  - plan-completo.pdf      : todo el plan, para descargar o imprimir.
  - version-revisores.*    : versión corta (html, md y pdf) armada con apartados de
                             docs/ según scripts/plantilla-revisores.md.
  - llms.txt               : índice para asistentes de IA, con la dirección, el
                             tamaño y el tema de cada sección.

El orden se toma de _sidebar.md, igual que el sitio navegable. Corre en local
o desde CI. Requiere el paquete 'markdown' y, para los PDF, Chrome o Chromium.
Sin navegador, en local se omiten los PDF con un aviso; en CI es un error.
"""
import re, os, sys, datetime, shutil, subprocess, tempfile

EXCLUDE_GROUPS = {'Proyecto'}
SIDEBAR = '_sidebar.md'
OUT_MD = 'plan-completo.md'
OUT_HTML = 'completo.html'
OUT_TXT = 'plan-completo.txt'
OUT_PDF = 'plan-completo.pdf'
PLANTILLA = 'scripts/plantilla-revisores.md'
REV = 'version-revisores'
OUT_LLMS = 'llms.txt'
RESUMEN = 'docs/resumen-ejecutivo.md'
FIN = 'FIN DEL DOCUMENTO'
SITE = 'https://emardini.github.io/gobierno-colombia/'
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
         'septiembre', 'octubre', 'noviembre', 'diciembre']

def version_y_fecha():
    """Versión más reciente del CHANGELOG y fecha de generación (hora de Colombia)."""
    m = re.search(r'^## \[([\d.]+)\]', open('CHANGELOG.md', encoding='utf-8').read(), re.M)
    hoy = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5)))
    fecha = '%d de %s de %d' % (hoy.day, MESES[hoy.month - 1], hoy.year)
    return ('Versión %s, generada el %s' % (m.group(1), fecha)) if m else 'Generada el ' + fecha

def miles(n):
    return '{:,}'.format(n).replace(',', '.')

def palabras(md):
    """Cuenta aproximada: sin direcciones de enlaces ni signos de tabla."""
    return len(re.findall(r'\w[\w.,%/-]*', re.sub(r'\]\([^)]*\)', ']', md)))

def redondeo(n):
    return miles(int(round(n, -2)) if n >= 1000 else max(10, int(round(n, -1))))

def parse_sidebar(text):
    items, group = [], ''
    for line in text.splitlines():
        m = re.match(r'^-\s+\*\*(.+?)\*\*', line)
        if m:
            group = m.group(1).strip(); continue
        m = re.match(r'^\s+-\s+\[(.+?)\]\((.+?)\)', line)
        if m:
            title, href = m.group(1).strip(), m.group(2).strip()
            if group in EXCLUDE_GROUPS: continue
            if not re.search(r'\.md($|[#?])', href, re.I): continue
            href = re.sub(r'[#?].*$', '', href)
            href = href.lstrip('/')  # el sidebar usa rutas absolutas del sitio; el filesystem las quiere relativas al repo
            items.append((group, title, href))
    return items

def read_body(href):
    lines = open(href, encoding='utf-8').read().split('\n')
    if lines and lines[0].startswith('> **'):
        lines = lines[1:]
    return '\n'.join(lines).strip()

def sec_id(href):
    return 'sec-' + re.sub(r'[^a-z0-9]+', '-', href.lower()).strip('-')

def resolve_root(dirp, target):
    return os.path.normpath(os.path.join(dirp, target)).replace(os.sep, '/')

# ---------- Markdown consolidado ----------
def fix_md_frag(body, href, secmap):
    """Reescribe enlaces del cuerpo Markdown para que el archivo consolidado no
    tenga enlaces rotos: las imágenes relativas (que no existen en un solo
    archivo) se reducen a su texto alternativo; los enlaces a otra sección del
    propio documento se vuelven anclas internas; y cualquier enlace que apunte
    fuera del documento se deja como texto plano. Solo se conservan los enlaces
    externos (http, mailto) y las anclas que ya empiezan por '#'."""
    dirp = os.path.dirname(href)
    def img_repl(m):
        alt, src = m.group(1), m.group(2)
        if re.match(r'^(https?:|data:|/)', src):
            return m.group(0)
        return '![%s](%s)' % (alt, resolve_root(dirp, src))
    body = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', img_repl, body)
    def a_repl(m):
        label, h = m.group(1), m.group(2)
        if h.startswith('#') or re.match(r'^(https?:|mailto:)', h):
            return m.group(0)
        clean = re.sub(r'[#?].*$', '', h)
        if re.search(r'\.md$', clean, re.I):
            rr = resolve_root(dirp, clean)
            if rr in secmap:
                return '[%s](#%s)' % (label, secmap[rr])
            return label
        return label
    return re.sub(r'(?<!\!)\[([^\]]+)\]\(([^)]+)\)', a_repl, body)


def aviso_tamano(items, que):
    total = sum(palabras(read_body(h)) for _, _, h in items if os.path.exists(h))
    return (f'Este {que} tiene unas {redondeo(total)} palabras y muchos lectores automáticos '
            f'lo cortan antes de terminar. Llega completo si se alcanza a ver, en la última línea, '
            f'"{FIN}". Si no aparece, falta una parte.')


def build_md(items):
    secmap = {href: sec_id(href) for _, _, href in items if os.path.exists(href)}
    out = ['# Estado en el Territorio: plan completo', '',
           'Plan de gobierno de autor para Colombia. Todo el contenido en un solo '
           'archivo, generado desde los archivos de `docs/`. Versión navegable: ' + SITE, '',
           f'_{version_y_fecha()}. No editar a mano: '
           'la fuente son los archivos de `docs/`._', '',
           aviso_tamano(items, 'archivo') + ' La versión corta está en '
           f'{SITE}{REV}.md y el índice con la dirección de cada sección, en {SITE}{OUT_LLMS}.', '']
    # Índice con anclas internas
    out += ['## Contenido', '']
    last = None
    for group, title, href in items:
        if href not in secmap: continue
        if group != last:
            out += ['', f'**{group}**', '']; last = group
        out.append('- [%s](#%s), %s palabras' % (title, secmap[href], redondeo(palabras(read_body(href)))))
    out += ['']
    # Cuerpo
    last = None
    for group, title, href in items:
        if group != last:
            out += ['', f'# {group}', '']; last = group
        out += ['<a id="%s"></a>' % secmap[href], '',
                fix_md_frag(read_body(href), href, secmap), '', '---', '']
    out += [f'**{FIN}: plan completo.**']
    texto = '\n'.join(out).rstrip() + '\n'
    for salida in (OUT_MD, OUT_TXT):
        open(salida, 'w', encoding='utf-8').write(texto)

# ---------- HTML estático ----------
def fix_fragment(frag, href, secmap):
    dirp = os.path.dirname(href)
    def img_repl(m):
        whole, src = m.group(0), m.group(1)
        if re.match(r'^(https?:|data:|/|#)', src): return whole
        return whole.replace('src="%s"' % src, 'src="%s"' % resolve_root(dirp, src))
    frag = re.sub(r'<img\b[^>]*\bsrc="([^"]+)"[^>]*>', img_repl, frag)
    def a_repl(m):
        h, inner = m.group(1), m.group(2)
        if h.startswith('#'): return m.group(0)
        clean = re.sub(r'[#?].*$', '', h)
        if not re.match(r'^(https?:|mailto:)', h) and re.search(r'\.md$', clean, re.I):
            rr = resolve_root(dirp, clean)
            if rr in secmap:
                return '<a href="#%s">%s</a>' % (secmap[rr], inner)
        return inner  # cualquier enlace que apunte fuera: texto plano (solo vínculos internos)
    return re.sub(r'<a\b[^>]*\bhref="([^"]*)"[^>]*>(.*?)</a>', a_repl, frag, flags=re.S)

CSS = """
:root{--theme:#1f6f54;--ink:#2c3e50;--muted:#6b7c76;--line:#e3e8e6;--soft:#f4f8f6}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:var(--ink);line-height:1.7}
header.bar{position:sticky;top:0;z-index:10;background:#fff;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:.6rem 1.2rem}
header.bar .title{font-weight:700;color:var(--theme);font-size:.95rem}
header.bar a{color:var(--ink);text-decoration:none;font-size:.82rem;border:1px solid var(--line);padding:.35rem .7rem;border-radius:6px;margin:.15rem 0 .15rem .4rem;display:inline-block;white-space:nowrap}
header.bar a:hover{border-color:var(--theme);color:var(--theme)}
.wrap{max-width:860px;margin:0 auto;padding:1.5rem 1.2rem 5rem}
.lead{color:var(--muted);font-size:.9rem;border-left:4px solid var(--theme);background:var(--soft);padding:.6rem .9rem;border-radius:0 6px 6px 0}
.n{color:var(--muted);font-size:.78rem}
h1.portada{font-size:1.8rem;line-height:1.25;margin:1rem 0 .4rem}
.fin{margin-top:2rem;font-weight:700;color:var(--muted);font-size:.85rem}
.version{font-weight:600;color:var(--theme);font-size:.95rem}
#toc{margin:2rem 0;padding:1.2rem 1.4rem;background:var(--soft);border:1px solid var(--line);border-radius:8px}
#toc h2{margin:0 0 .6rem;font-size:1rem;color:var(--theme)}
#toc .grp{margin-top:.8rem;font-size:.72rem;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);font-weight:700}
#toc ul{list-style:none;margin:.2rem 0 0;padding:0}#toc li{margin:.12rem 0}
#toc a{color:var(--ink);text-decoration:none;font-size:.9rem}#toc a:hover{color:var(--theme);text-decoration:underline}
h1.group-title{margin:3.2rem 0 0;padding:.3rem 0 .5rem;color:var(--theme);font-size:1.05rem;text-transform:uppercase;letter-spacing:.06em;border-bottom:2px solid var(--theme)}
section.doc{scroll-margin-top:70px;padding:1rem 0 1.5rem;border-bottom:1px dashed var(--line)}
section.doc h1{font-size:1.7rem;margin-top:1.2rem}section.doc h2{font-size:1.3rem;margin-top:1.8rem}section.doc h3{font-size:1.08rem}
img{max-width:100%;height:auto}a{color:var(--theme)}
blockquote{border-left:4px solid var(--theme);background:var(--soft);margin:1rem 0;padding:.5rem 1rem;color:#3b4a44}
code{background:#eef2f0;padding:.1em .35em;border-radius:4px;font-size:.88em}
pre{background:#f6f8fa;padding:1rem;border-radius:8px;overflow:auto}pre code{background:none;padding:0}
table{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.92rem;display:block;overflow-x:auto}
th,td{border:1px solid var(--line);padding:.5rem .6rem;text-align:left;vertical-align:top}th{background:var(--soft)}
.toTop{position:fixed;right:1rem;bottom:1rem;background:var(--theme);color:#fff;text-decoration:none;padding:.5rem .7rem;border-radius:50%;box-shadow:0 2px 8px rgba(0,0,0,.2)}
@media print{
  @page{size:letter;margin:16mm 16mm 18mm}
  body{font-size:10pt;line-height:1.45}
  header.bar,.toTop{display:none}
  .wrap{max-width:none;width:auto;margin:0;padding:0}
  #content,section.doc{width:auto}
  a{text-decoration:none}
  section.doc{border:none}
  h1.group-title,section.doc h1,section.doc h2,section.doc h3,h3+p:has(>em:only-child){break-after:avoid}
  #toc{break-after:page}
  #toc.corta{break-after:auto}
  table{display:table;width:100%;overflow:visible;font-size:.72rem}
  th,td{overflow-wrap:break-word;padding:.3rem .45rem}
  tr{break-inside:avoid}
  pre{white-space:pre-wrap;word-break:break-word}
}
"""

def pagina(titulo, descripcion, barra, cuerpo, nombre_pdf):
    """Envoltura común de las páginas estáticas. El pie numerado solo sale al imprimir."""
    pie = f'{nombre_pdf}. {version_y_fecha()}'
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>{titulo}</title>
<meta name="description" content="{descripcion}"/>
<style>{CSS}
@page{{@bottom-left{{content:"{pie}";font:8pt sans-serif;color:#6b7c76}}@bottom-right{{content:counter(page) " de " counter(pages);font:8pt sans-serif;color:#6b7c76}}}}
</style></head>
<body>
<header class="bar"><span class="title">Estado en el Territorio</span>
<nav>{barra}</nav></header>
<div class="wrap">
{cuerpo}
<p class="fin">{FIN}: {nombre_pdf.lower()}.</p>
</div>
<a class="toTop" href="#" title="Volver arriba">&#8593;</a>
</body></html>
"""

def build_html(items, pdfs=None):
    """pdfs: páginas de cada PDF ya generado, para anunciarlas junto al enlace."""
    import markdown
    secmap = {href: sec_id(href) for _, _, href in items if os.path.exists(href)}
    toc, body, last = [], [], None
    for group, title, href in items:
        if href not in secmap: continue
        md = markdown.Markdown(extensions=['tables', 'fenced_code', 'sane_lists', 'attr_list'])
        frag = fix_fragment(md.convert(read_body(href)), href, secmap)
        if group != last:
            body.append('<h1 class="group-title" id="grp-%s">%s</h1>'
                        % (re.sub(r'[^a-z0-9]+','-',group.lower()).strip('-'), group))
            toc.append({'group': group, 'items': []}); last = group
        body.append('<section class="doc" id="%s">%s</section>' % (secmap[href], frag))
        toc[-1]['items'].append((title, secmap[href], redondeo(palabras(read_body(href)))))
    toc_html = ['<div id="toc"><h2>Contenido, con el tamaño de cada sección en palabras</h2>']
    for g in toc:
        toc_html.append('<div class="grp">%s</div><ul>' % g['group'])
        for t, i, n in g['items']:
            toc_html.append('<li><a href="#%s">%s</a> <span class="n">%s</span></li>' % (i, t, n))
        toc_html.append('</ul>')
    toc_html.append('</div>')
    pdfs = pdfs or {}
    barra = (f'<a href="index.html">Sitio navegable</a><a href="{REV}.html">Versión para revisores</a>'
             + enlace_pdf(OUT_PDF, pdfs) + f'<a href="{OUT_TXT}">Texto</a>')
    cuerpo = f"""<h1 class="portada">Estado en el Territorio: plan completo</h1>
<p class="version">{version_y_fecha()}</p>
<p class="lead">{aviso_tamano(items, 'documento')} Para juzgar el plan sin leerlo todo está la <a href="{SITE}{REV}.html">versión para revisores</a>. Para leer una sola sección sirve el <a href="{SITE}{OUT_LLMS}">índice de direcciones</a>.</p>
{''.join(toc_html)}
<div id="content">{''.join(body)}</div>"""
    open(OUT_HTML, 'w', encoding='utf-8').write(pagina(
        'Estado en el Territorio: plan completo',
        'Plan de gobierno para Colombia, todo el contenido en una sola página.',
        barra, cuerpo, 'Plan completo'))

def enlace_pdf(archivo, pdfs):
    return f'<a href="{archivo}">PDF, {pdfs[archivo]} páginas</a>' if archivo in pdfs else ''

# ---------- Versión para revisores ----------
class ErrorPlantilla(Exception):
    pass

def titulo_limpio(t):
    t = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', t)
    return re.sub(r'\s*\((?:nuevo|reformulado)[^)]*\)\s*$', '', t).strip()

def apartado(href, prefijo=None):
    """(título, cuerpo) del apartado de href cuyo título empieza por prefijo.
    Sin prefijo, el archivo entero. Falla si no hay exactamente uno."""
    if not os.path.exists(href):
        raise ErrorPlantilla(f'no existe {href}')
    lineas = read_body(href).split('\n')
    titulos = [(i, len(m.group(1)), titulo_limpio(m.group(2))) for i, l in enumerate(lineas)
               for m in [re.match(r'^(#{1,6})\s+(.+?)\s*$', l)] if m]
    if prefijo is None:
        i, nivel, titulo = titulos[0]
        fin = len(lineas)
    else:
        # "3.4" no debe confundirse con "3.4.1" ni con "3.4b"
        hallados = [t for t in titulos if re.match(re.escape(prefijo) + r'(?![\w]|\.\d)', t[2])]
        if len(hallados) != 1:
            raise ErrorPlantilla(f'{href}: {len(hallados)} títulos empiezan por "{prefijo}", debe haber uno')
        i, nivel, titulo = hallados[0]
        fin = next((j for j, n, _ in titulos if j > i and n <= nivel), len(lineas))
    cuerpo = '\n'.join(lineas[i + 1:fin]).strip()
    cuerpo = re.sub(r'\n+---\s*$', '', cuerpo).strip()
    # Los títulos internos quedan por debajo del título del apartado (###)
    cuerpo = re.sub(r'^(#{1,6})(?=\s)', lambda m: '#' * min(6, max(4, len(m.group(1)) - nivel + 3)),
                    cuerpo, flags=re.M)
    return titulo, cuerpo

def capa(href):
    primera = open(href, encoding='utf-8').readline()
    m = re.match(r'^> \*\*(NÚCLEO|EJECUCIÓN|MIXTO)\b', primera)
    return m.group(1).lower() if m else None

def enlaces_revisores(md, href, items, a_texto):
    """Los enlaces internos apuntan al sitio publicado: a la sección dentro de
    completo.html para personas, o al .md de la sección para lectores automáticos."""
    secmap = {h: sec_id(h) for _, _, h in items}
    dirp = os.path.dirname(href)
    def repl(m):
        label, h = m.group(1), m.group(2)
        if re.match(r'^(https?:|mailto:)', h): return m.group(0)
        rr = resolve_root(dirp, re.sub(r'[#?].*$', '', h))
        if rr in secmap and not a_texto:
            return f'[{label}]({SITE}{OUT_HTML}#{secmap[rr]})'
        if rr.endswith('.md') and os.path.exists(rr):
            return f'[{label}]({SITE}{rr})'
        raise ErrorPlantilla(f'{href}: enlace roto a {h}')
    return re.sub(r'(?<!\!)\[([^\]]+)\]\(([^)]+)\)', repl, md)

def temas():
    """Primera frase del resumen ejecutivo sobre cada sección, por archivo."""
    out = {}
    texto = open(RESUMEN, encoding='utf-8').read()
    for m in re.finditer(r'^### (.+)\n+(.+)$', texto, re.M):
        parrafo = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', m.group(2))
        frase = re.split(r'(?<=[.:])\s+(?=[A-ZÁÉÍÓÚÑ])', parrafo)[0].rstrip(':').rstrip('.') + '.'
        for h in re.findall(r'\]\(([^)]+\.md)\)', m.group(1)):
            out[resolve_root('docs', h)] = frase
    return out

def indice_md(items, a_texto):
    tema, out, last = temas(), [], None
    for group, title, href in items:
        if group != last:
            out += ['', f'**{group}**', '']; last = group
        destino = SITE + (href if a_texto else f'{OUT_HTML}#{sec_id(href)}')
        linea = f'- [{title}]({destino}), {redondeo(palabras(read_body(href)))} palabras.'
        out.append(linea + (' ' + tema[href] if href in tema else ''))
    return '\n'.join(out).strip()

def revisores_md(items, a_texto):
    titulos = {h: t for _, t, h in items}
    plantilla = re.sub(r'<!--.*?-->', '', open(PLANTILLA, encoding='utf-8').read(), flags=re.S).strip()
    def incluir(m):
        href, prefijo = m.group(1), m.group(2)
        if href not in titulos:
            raise ErrorPlantilla(f'{href} no está en {SIDEBAR}')
        titulo, cuerpo = apartado(href, prefijo)
        origen = f'*Tomado de [{titulos[href]}]({os.path.relpath(href, os.path.dirname(href))})'
        origen += f'. Capa: {capa(href)}.*' if capa(href) else '.*'
        # Un archivo entero ya queda titulado por la plantilla
        cabeza = f'### {titulo}\n\n{origen}' if prefijo else origen
        return enlaces_revisores(f'{cabeza}\n\n{cuerpo}', href, items, a_texto)
    # Una función como reemplazo evita que \ en el contenido se interprete
    texto = re.sub(r'\{\{incluir\s+([^|}]+?)\s*(?:\|\s*(.+?)\s*)?\}\}', incluir, plantilla)
    texto = texto.replace('{{indice}}', indice_md(items, a_texto))
    if '{{' in texto:
        raise ErrorPlantilla('directiva sin reconocer: ' + texto[texto.index('{{'):][:60])
    return texto

def build_revisores(items, pdfs=None):
    import markdown
    pdfs = pdfs or {}
    titulo = 'Estado en el Territorio: versión para revisores'
    texto = revisores_md(items, a_texto=True)
    n = redondeo(palabras(texto))
    tamano = (f'Unas {n} palabras. Llega completa si se alcanza a ver, en la última línea, "{FIN}".')
    open(REV + '.md', 'w', encoding='utf-8').write('\n'.join([
        f'# {titulo}', '', f'_{version_y_fecha()}. No editar a mano: se arma con '
        f'`{PLANTILLA}` y los archivos de `docs/`._', '', tamano + f' Plan completo: {SITE}{OUT_TXT}', '',
        texto, '', f'**{FIN}: versión para revisores.**', '']))
    md = markdown.Markdown(extensions=['tables', 'fenced_code', 'sane_lists', 'attr_list', 'toc'])
    frag = md.convert(revisores_md(items, a_texto=False))
    toc = ''.join('<li><a href="#%s">%s</a></li>' % (t['id'], t['name'])
                  for t in md.toc_tokens if t['level'] == 2)
    barra = (f'<a href="index.html">Sitio navegable</a><a href="{OUT_HTML}">Plan completo</a>'
             + enlace_pdf(REV + '.pdf', pdfs) + f'<a href="{REV}.md">Texto</a>')
    cuerpo = f"""<h1 class="portada">{titulo}</h1>
<p class="version">{version_y_fecha()}</p>
<p class="lead">{tamano}</p>
<div id="toc" class="corta"><h2>Contenido</h2><ul>{toc}</ul></div>
<div id="content"><section class="doc">{frag}</section></div>"""
    open(REV + '.html', 'w', encoding='utf-8').write(pagina(
        titulo, 'La tesis, las cuentas, la ruta política y los riesgos del plan, con enlace a cada detalle.',
        barra, cuerpo, 'Versión para revisores'))
    return palabras(texto)

# ---------- Índice para asistentes ----------
def build_llms(items, pdfs):
    def paginas(f):
        return f' ({pdfs[f]} páginas)' if f in pdfs else ''
    out = ['# Estado en el Territorio', '',
           '> Plan de gobierno de autor para Colombia, en español. Dos raíces (Estado ausente del territorio '
           'e instituciones débiles con un fisco frágil) y un método, el nodo.', '',
           f'{version_y_fecha()}. {aviso_tamano(items, "plan")} Para opinar sobre el plan conviene '
           'empezar por la versión para revisores y abrir después las secciones que hagan falta. '
           'Cada dirección de la lista entrega solo esa sección, en texto.', '',
           '## Para empezar', '',
           f'- [Versión para revisores]({SITE}{REV}.md): tesis, cuentas, ruta política, riesgos e índice',
           f'- [Versión para revisores en PDF]({SITE}{REV}.pdf){paginas(REV + ".pdf")}',
           f'- [Plan completo en texto]({SITE}{OUT_TXT})',
           f'- [Plan completo en PDF]({SITE}{OUT_PDF}){paginas(OUT_PDF)}', '',
           '## Secciones', '', indice_md(items, a_texto=True), '',
           f'**{FIN}: índice.**', '']
    open(OUT_LLMS, 'w', encoding='utf-8').write('\n'.join(out))

# ---------- PDF ----------
def navegador():
    for c in (os.environ.get('CHROME'), 'google-chrome', 'google-chrome-stable', 'chromium',
              'chromium-browser', '/opt/pw-browsers/chromium'):
        ruta = c and shutil.which(c)
        if ruta: return ruta
    return None

def imprimir(html, pdf):
    """Imprime html con Chrome y devuelve cuántas páginas salieron."""
    if os.path.exists(pdf): os.remove(pdf)
    with tempfile.TemporaryDirectory() as perfil:
        p = subprocess.run([navegador(), '--headless', '--no-sandbox', '--disable-gpu',
                            '--user-data-dir=' + perfil, '--no-pdf-header-footer',
                            '--generate-pdf-document-outline', '--print-to-pdf=' + os.path.abspath(pdf),
                            'file://' + os.path.abspath(html)],
                           capture_output=True, text=True, timeout=600)
    if not os.path.exists(pdf):
        sys.exit(f'No se pudo generar {pdf}:\n{p.stderr[-2000:]}')
    return len(re.findall(rb'/Type\s*/Page\b', open(pdf, 'rb').read()))

# ---------- Documentos que se actualizan a mano ----------
README = 'README.md'
MAPA = 'MAPA-NUCLEO-EJECUCION.md'
PRESENTACION = 'presentacion.html'
AL_DIA = (RESUMEN, 'docs/preguntas-de-revisores.md', PRESENTACION)
_FISCAL = 'docs/transversal/cuadro-fiscal.md'
_CATASTRO = 'docs/transversal/catastro-acelerado.md'
_RIESGOS = 'docs/cierre/riesgos-limites.md'
# (documento manual, texto que cita, sección fuente, texto que debe seguir en la fuente)
CIFRAS_VIGILADAS = [
    (PRESENTACION, 'de 6,4% del PIB en 2025', _FISCAL, '6,4%'),
    (PRESENTACION, 'techo del déficit es 7% del PIB', _FISCAL, 'techo de 7%'),
    (PRESENTACION, 'entre 0,3 y 0,7 billones', _FISCAL, '$0,3 a $0,7 billones al año'),
    (PRESENTACION, 'cerca de 15 billones', _FISCAL, '**cerca de 15**'),
    (PRESENTACION, '42.000 a 88.000', 'docs/transversal/industrias-que-emplean.md', '42.000 a 88.000'),
    (PRESENTACION, 'entre 7 y 16', 'docs/transversal/industrias-que-emplean.md', '$11 a $13 / $13 a $16'),
    (PRESENTACION, 'unos 13 de lo que gasta', 'docs/transversal/industrias-que-emplean.md', 'unos $13 se van en importaciones'),
    (PRESENTACION, '(hoy es 41%)', _CATASTRO, 'va en 41%'),
    (PRESENTACION, '90% del territorio en cuatro años', _CATASTRO, 'cerca de 90% del territorio'),
    (PRESENTACION, '60.000 familias', 'docs/transversal/redistribuir-tierra-sin-conflicto.md', '60.000 familias en 4 años'),
    (PRESENTACION, 'entre 6 y 10 años', 'docs/05-columna-vertebral.md', '6 a 10 años'),
    (PRESENTACION, '200 empleos formales netos', 'docs/cierre/hitos-credibilidad.md', '200 empleos formales netos'),
    (PRESENTACION, 'mes 18', 'docs/05-columna-vertebral.md', 'a más tardar en el mes 18'),
    (PRESENTACION, 'sube un punto o más', _RIESGOS, 'un punto o más por encima'),
    (PRESENTACION, '3% menos de empresas', _RIESGOS, 'son 3% menos que un año antes'),
    (PRESENTACION, 'empleo formal cae 2%', _RIESGOS, 'son 2% menos que un año antes'),
    (RESUMEN, 'suba un punto o más', _RIESGOS, 'un punto o más por encima'),
    (RESUMEN, '3% menos de empresas', _RIESGOS, 'son 3% menos que un año antes'),
    (RESUMEN, 'empleo formal caiga 2%', _RIESGOS, 'son 2% menos que un año antes'),
    (RESUMEN, 'entre 0,3 y 0,7 billones al año', _FISCAL, '$0,3 a $0,7 billones al año'),
    (RESUMEN, 'suman cerca de 15 billones', _FISCAL, '**cerca de 15**'),
    (RESUMEN, 'entre 10 y 16 al año', _FISCAL, '**10 a 16**'),
    (RESUMEN, 'no pasar de 7%', _FISCAL, 'techo de 7%'),
    (RESUMEN, 'unos 13.300 millones', 'docs/transversal/reforma-tributaria.md', 'unos $13.300 millones'),
    (RESUMEN, 'entre 78% y 86% del PIB', _FISCAL, '86%'),
    (RESUMEN, '42.000 a 88.000', 'docs/transversal/industrias-que-emplean.md', '42.000 a 88.000'),
    (RESUMEN, '100.000 empleos formales netos', 'docs/cierre/hitos-credibilidad.md', '100.000 empleos formales netos'),
    (RESUMEN, 'de 9,6% a 8,5%', 'docs/transversal/crecer-y-repartir.md', '8,5%'),
]

def revisar_manuales(items):
    """Compara con docs/ lo que se escribe a mano. Devuelve (errores, avisos):
    los errores son contradicciones comprobables; los avisos, documentos cuya
    línea "Al día con la versión X" va detrás del CHANGELOG."""
    leer = lambda f: open(f, encoding='utf-8').read()
    errores, avisos = [], []
    readme, mapa = leer(README), leer(MAPA)
    propios = {README, MAPA, *AL_DIA}
    for _, titulo, href in items:
        if href in propios:
            continue
        if f']({href})' not in readme:
            errores.append((README, f'el índice no incluye "{titulo}" ({href})'))
    # El mapa lista una por una las secciones de núcleo y las mixtas
    partes = re.split(r'^## ', mapa, flags=re.M)
    for clave, banner in (('Núcleo:', 'NÚCLEO'), ('Mixto:', 'MIXTO')):
        bloque = next((p for p in partes if clave in p.split('\n')[0]), '')
        en_mapa = set(re.findall(r'^\| \[[^\]]+\]\(([^)]+)\)', bloque, re.M))
        en_docs = {h for _, _, h in items if leer(h).startswith('> **' + banner)}
        for h in sorted(en_docs - en_mapa):
            errores.append((MAPA, f'falta {h}, que se declara {banner}'))
        for h in sorted(en_mapa - en_docs):
            errores.append((MAPA, f'{h} figura como {banner} y su encabezado dice otra cosa'))
    for doc, cita, fuente, original in CIFRAS_VIGILADAS:
        if cita not in leer(doc):
            errores.append((doc, f'ya no dice "{cita}"; ajusta CIFRAS_VIGILADAS en scripts/build-completo.py'))
        if original not in leer(fuente):
            errores.append((doc, f'dice "{cita}", pero {fuente} ya no dice "{original}"'))
    m = re.search(r'^## \[([\d.]+)\]', leer('CHANGELOG.md'), re.M)
    vigente = m.group(1) if m else ''
    for doc in AL_DIA:
        v = re.search(r'Al día con la versión (\d+(?:\.\d+)*)', leer(doc))
        if not v:
            errores.append((doc, 'falta la línea "Al día con la versión X"'))
        elif v.group(1) != vigente:
            avisos.append((doc, f'está al día con la versión {v.group(1)} y el plan va en la {vigente}: '
                                'hay que releerlo'))
    return errores, avisos

def informar_manuales(items):
    """En un pull request los errores detienen la comprobación. Al publicar solo
    avisan, para que un índice atrasado no impida publicar el plan."""
    errores, avisos = revisar_manuales(items)
    actions = bool(os.environ.get('GITHUB_ACTIONS'))
    estricto = os.environ.get('GITHUB_EVENT_NAME') == 'pull_request'
    for lista, nivel in ((errores, 'error' if estricto else 'warning'), (avisos, 'warning')):
        for doc, texto in lista:
            print(f'::{nivel} file={doc}::{doc}: {texto}' if actions else f'{"ERROR" if lista is errores else "AVISO"}: {doc}: {texto}')
    if errores and estricto:
        sys.exit(1)

def main():
    items = parse_sidebar(open(SIDEBAR, encoding='utf-8').read())
    faltan = [h for _, _, h in items if not os.path.exists(h)]
    if faltan:
        print('FALTAN:', faltan, file=sys.stderr); sys.exit(1)
    informar_manuales(items)
    build_md(items)
    build_html(items)
    try:
        n_rev = build_revisores(items)
    except ErrorPlantilla as e:
        sys.exit(f'Versión para revisores: {e}. Corrige {PLANTILLA} o el archivo citado.')
    pdfs = {}
    if navegador():
        pdfs = {OUT_PDF: imprimir(OUT_HTML, OUT_PDF), REV + '.pdf': imprimir(REV + '.html', REV + '.pdf')}
        # Segunda pasada: las páginas web anuncian cuántas hojas tiene cada PDF
        build_html(items, pdfs)
        build_revisores(items, pdfs)
    elif os.environ.get('CI'):
        sys.exit('No hay Chrome para generar los PDF.')
    else:
        print('AVISO: sin Chrome ni Chromium; se omiten los PDF.', file=sys.stderr)
    build_llms(items, pdfs)
    print(f'{len(items)} secciones')
    for f in (OUT_HTML, OUT_MD, OUT_TXT, OUT_PDF, REV + '.html', REV + '.md', REV + '.pdf', OUT_LLMS):
        if os.path.exists(f):
            print('  %-24s %6d KB%s' % (f, os.path.getsize(f) // 1024,
                                        f', {pdfs[f]} páginas' if f in pdfs else ''))
    print(f'Versión para revisores: {miles(n_rev)} palabras')

if __name__ == '__main__':
    main()

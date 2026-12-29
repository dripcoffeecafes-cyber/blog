#!/usr/bin/env python3
"""Blog da Blooming. python3 gerar.py -> docs/ (o que o GitHub Pages publica) e previa.html (um arquivo só).
Texto novo: um arquivo em textos/, com o cabeçalho igual ao do primeiro. O nome do arquivo vira o endereço."""
import base64, html, json, mimetypes, re, shutil
from pathlib import Path
AQUI = Path(__file__).parent
SITE = 'https://blog.bloomingclub.com.br'
CLUBE = 'https://www.bloomingclub.com.br'
NO_AR = True  # False: noindex e sem sitemap
GRUPOS = ['Preparo', 'Origem e grão', 'Na xícara']   # blocos da página inicial; o campo `grupo` do texto usa um destes
GA = '''<script async src="https://www.googletagmanager.com/gtag/js?id=G-BEN4NNW1F8"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());gtag('config','G-BEN4NNW1F8')</script>'''   # GA4 do grupo
MESES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()

# Laudo do Arara (blooming-criativo, 03-banco/ciclos/2026-11.md) e cores-notas.json
ATR = [('Fragrância e aroma', 8.25, 'A identidade e o frescor do grão, no pó seco e depois com água quente.'),
       ('Sabor', 8.25, 'O caráter principal do café, entre o primeiro aroma e o final.'),
       ('Acidez', 8.25, 'A vivacidade e a estrutura no paladar.'),
       ('Corpo', 8.50, 'O peso e a textura da bebida na boca.'),
       ('Finalização', 8.25, 'A persistência e a limpeza depois do gole.'),
       ('Equilíbrio', 8.25, 'Como sabor, finalização, acidez e corpo combinam entre si.'),
       ('Geral', 8.25, 'A avaliação pessoal do provador sobre o conjunto.')]
XIC = ['Uniformidade', 'Xícara limpa', 'Doçura']
NOTAS = [('caramelo tostado', '#C2601E', '#fff'), ('chocolate', '#7A4030', '#fff'), ('milho verde', '#EDE36A', '#1D1D1B'),
         ('tangerina', '#FF8A1F', '#1D1D1B'), ('mamão papaia', '#FF6F61', '#1D1D1B'), ('mel', '#F5B301', '#1D1D1B')]
# Tabela de medidas: mesmas proporções do card 07 da box (leve 1:18, equilíbrio 1:15, encorpado 1:10)
MEDIDAS = '<table class="medidas"><thead><tr><th scope="col">Água</th><th scope="col">Mais leve<small>1:18</small></th><th scope="col">Equilíbrio<small>1:15</small></th><th scope="col">Encorpado<small>1:10</small></th></tr></thead><tbody>' + ''.join(
    f'<tr><th scope="row">{rot}</th>' + ''.join(f'<td>{round(ml / p)} g</td>' for p in (18, 15, 10)) + '</tr>' for ml, rot in ((150, '150 ml'), (300, '300 ml'), (500, '500 ml'), (1000, '1 litro'))) + '</tbody></table>'
n2 = lambda v: f'{v:.2f}'.replace('.', ',')
SETE = sum(a[1] for a in ATR)
assert SETE + 30 == 88, 'a soma dos atributos não bate com a pontuação'

lin = lambda p: '<div class="lin">' + ''.join(f'<span>{a}</span><span>{b}</span>' for a, b in p) + '</div>'
def bloco(n, miolo, rot): return f'<a href="#p{n}" aria-label="{rot}, explicação {n}"><span class="n">{n}</span><div>{miolo}</div></a>'
PECAS = {
 'laudo': '<div class="laudo"><div class="cores">' + ''.join(f'<i style="background:{c}"></i>' for _, c, _ in NOTAS) + '</div>'
   + bloco(1, '<div class="nome">Arara</div><div class="leg">Sítio da Pedra, Campestre, MG · 1.150 m<br>Natural · Peneira 16 AC · Safra 2026/2027</div>', 'Origem')
   + bloco(2, '<div class="pts">88 <small>pontos, escala SCA</small></div>', 'Pontuação')
   + bloco(3, lin((a, n2(v)) for a, v, _ in ATR), 'Sete atributos')
   + bloco(4, lin((a, '10,00') for a in XIC), 'Três notas por xícara')
   + bloco(5, '<div class="leg">Aroma doce, corpo licoroso, acidez cítrica e final de mel</div><div class="pil">' + ''.join(f'<span style="background:{c};color:{t}">{a}</span>' for a, c, t in NOTAS) + '</div>', 'Descrição')
   + bloco(6, '<div class="leg">Leonardo Custódio, Q‑Grader<br>Território do Café 33</div>', 'Assinatura')
   + '</div><p class="leg">Dados do laudo original, reorganizados para leitura.</p>',
 'escala': '<div class="escala"><div class="reg"><span class="pino">Arara, 88</span><div><b>80 a 84,99</b>Muito bom</div><div class="aqui"><b>85 a 89,99</b>Excelente</div><div><b>90 a 100</b>Excepcional</div></div></div>',
 'atributos': '<dl class="atr">' + ''.join(f'<div><dt>{a}</dt><dd class="v">{n2(v)}</dd><dd>{d}</dd></div>' for a, v, d in ATR) + '</dl>',
 'conta': f'<div class="conta"><span>Sete atributos de sabor e aroma</span><span>{n2(SETE)}</span><span>Uniformidade, xícara limpa e doçura</span><span>30,00</span><span>Defeitos</span><span>0,00</span><span class="t">Pontuação final</span><span class="t">88</span></div>',
 'medidas': MEDIDAS}

def ler(p):
    cab, corpo = p.read_text('utf8').split('\n---\n', 1)
    d = dict((k.strip(), v.strip()) for k, v in (l.split(':', 1) for l in cab.splitlines()))
    d['slug'], d['corpo'] = p.stem, corpo
    d['min'] = max(1, round(len(re.sub('<[^>]+>', ' ', corpo).split('Fontes</h3>')[0].split()) / 200))
    return d

def montar(t, corpo, link):
    corpo = re.sub(r'\{\{blog:([\w-]+)\}\}', lambda m: link(next(d for d in ds if d['slug'] == m[1])), corpo)
    return re.sub(r'\{\{(\w+)\}\}', lambda m: t if m[1] == 'img' else PECAS[m[1]], corpo)
def topo(r): return f'<header class="topo"><div class="wrap"><a href="{r}" aria-label="Blog da Blooming, início"><img src="{{IMG}}logo-branco.png" alt="BloomingClub Cafés Especiais"></a><a class="blog" href="{r}">Blog</a><a class="bt" href="{CLUBE}/#planos">Assine</a></div></header>'
RODAPE = f'''<footer class="rodape"><div class="wrap"><img src="{{IMG}}logo-branco.png" alt="BloomingClub Cafés Especiais"><p><a href="{CLUBE}/">Clube de assinatura</a><a href="https://laudo.bloomingclub.com.br/">Laudos</a><a href="https://www.instagram.com/bloomingclubcafes/">Instagram</a><a href="https://wa.me/5554997081666">WhatsApp (54) 99708‑1666</a></p><p>Blooming Club Cafés Especiais Ltda · CNPJ 62.660.408/0001‑47 · Erechim, RS</p></div></footer>'''

def capa(d, link=None):
    tag = 'h1'
    tit = f'<a href="{link}">{d["titulo_html"]}</a>' if link else d['titulo_html']
    data = ''
    if d['data']:
        a, m, dia = d['data'].split('-'); data = f'<time datetime="{d["data"]}">{int(dia)} de {MESES[int(m)-1]} de {a}</time> · '
    bt = f'<a class="bt" href="{link}">Ler o artigo</a>' if link else ''
    return f'<section class="capa"><div class="grade"><div class="txt"><{tag}>{tit}</{tag}><p>{d["resumo"]}</p><p class="min">{data}Leitura de {d["min"]} minuto{"s" * (d["min"] > 1)}</p>{bt}</div><img src="{{IMG}}{d["foto"]}" width="1200" height="1375" style="object-position:50% {d.get("foto_pos", "40%")}" alt="{d["foto_alt"]}"></div></section>'

def artigo(d, link): return topo(link(None)) + '<main>' + capa(d) + '<article>' + montar('{IMG}', d['corpo'], link) + '</article></main>' + RODAPE
def item(d, u): return f'<li><a href="{u}"><img src="{{IMG}}mini-{d["foto"]}" width="640" height="733" loading="lazy" style="object-position:50% {d.get("foto_pos", "40%")}" alt=""><h3>{d["titulo_html"]}</h3><p>{d["resumo"]}</p></a></li>'
def inicio(ds, link):
    mais = ''.join(f'<h2>{g}</h2><ul>' + ''.join(item(d, link(d)) for d in do) + '</ul>' for g in GRUPOS if (do := [d for d in ds[1:] if d['grupo'] == g]))
    return topo(link(None)) + '<main>' + capa(ds[0], link(ds[0])) + f'<div class="lista">{mais}</div>' + f'<section class="convite"><h2>Uma nova origem, todo mês, na sua porta.</h2><p>O clube da Blooming envia cafés especiais da Região Vulcânica, com o laudo de cada um. A assinatura não tem fidelidade.</p><a class="bt" href="{CLUBE}/#planos">Ver os planos</a></section></main>' + RODAPE

def pagina(corpo, titulo, desc, url, foto, raiz, ld=None):
    e = html.escape
    robos = '' if NO_AR else '<meta name="robots" content="noindex">\n'
    return f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
{robos}<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/img/{foto}"><meta property="og:locale" content="pt_BR"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1D1D1B"><link rel="icon" href="{raiz}img/icone.png"><link rel="apple-touch-icon" href="{raiz}img/icone.png"><link rel="stylesheet" href="{raiz}estilo.css">
{'<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>' if ld else ''}{GA if NO_AR else ''}</head><body>
{corpo.replace('{IMG}', raiz + 'img/')}
</body></html>'''

ds = sorted((ler(p) for p in (AQUI / 'textos').glob('*.html')), key=lambda d: d['mes'], reverse=True)
assert all(d['grupo'] in GRUPOS for d in ds), 'grupo fora da lista'
NO_SITE = lambda d: f'/{d["slug"]}/' if d else '/'
S = AQUI / 'docs'; shutil.rmtree(S, ignore_errors=True); shutil.copytree(AQUI / 'base', S)
(S / '.nojekyll').touch(); (S / 'CNAME').write_text('blog.bloomingclub.com.br\n'); (S / 'robots.txt').write_text('User-agent: *\nAllow: /\n' + (f'Sitemap: {SITE}/sitemap.xml\n' if NO_AR else ''))
(S / 'index.html').write_text(pagina(inicio(ds, NO_SITE), 'Blog da Blooming · Café especial', 'Artigos da Blooming sobre café especial: laudo, origem e preparo, com fontes.', SITE + '/', ds[0]['foto_link'], '/'), 'utf8')
for d in ds:
    u = f'{SITE}/{d["slug"]}/'; (S / d['slug']).mkdir()
    ld = {'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': d['titulo'], 'description': d['descricao'], 'image': f'{SITE}/img/{d["foto_link"]}', 'mainEntityOfPage': u, 'inLanguage': 'pt-BR',
          'author': {'@type': 'Organization', 'name': 'Blooming Club', 'url': CLUBE}, 'publisher': {'@type': 'Organization', 'name': 'Blooming Club', 'url': CLUBE}}
    if d['data']: ld['datePublished'] = d['data']
    (S / d['slug'] / 'index.html').write_text(pagina(artigo(d, NO_SITE), d['titulo_google'], d['descricao'], u, d['foto_link'], '/', ld), 'utf8')
if NO_AR:
    (S / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{u}</loc></url>' for u in [SITE + '/'] + [f'{SITE}/{d["slug"]}/' for d in ds]) + '</urlset>')

# prévia: um arquivo só, com o início e os artigos trocando pelo endereço (#inicio / #nome-do-texto)
def uri(p): return f'data:{mimetypes.guess_type(p.name)[0] or "font/woff2"};base64,' + base64.b64encode(p.read_bytes()).decode()
css = re.sub(r'url\((fontes/[^)]+)\)', lambda m: f'url({uri(AQUI / "base" / m[1])})', (AQUI / 'base/estilo.css').read_text())
NA_PREVIA = lambda d: '#' + d['slug'] if d else '#inicio'
c = ''.join(f'<div class="tela" data-tela="{n}" hidden>{t}</div>' for n, t in [('inicio', inicio(ds, NA_PREVIA))] + [(d['slug'], artigo(d, NA_PREVIA)) for d in ds])
fotos = {n: uri(AQUI / 'base/img' / n) for n in sorted(set(re.findall(r'\{IMG\}([\w.-]+)', c)))}   # cada foto entra uma vez só
c = re.sub(r'src="\{IMG\}([\w.-]+)"', r'data-f="\1"', c)
js = 'const F=' + json.dumps(fotos) + ";document.querySelectorAll('[data-f]').forEach(i=>i.src=F[i.dataset.f]);" + "function v(){const h=location.hash.slice(1),t=[...document.querySelectorAll('.tela')],a=h&&document.getElementById(h),x=t.find(e=>e.dataset.tela===h)||(a&&a.closest('.tela'))||t[0];t.forEach(e=>e.hidden=e!==x);a?a.scrollIntoView():scrollTo(0,0)}addEventListener('hashchange',v);v()"
(AQUI / 'previa.html').write_text(f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Prévia do blog da Blooming</title><meta name="claude:search" content="Prévia do blog da Blooming, com a página inicial e doze artigos sobre café especial: preparo, origem, torra, laudo, degustação e harmonização. Página de leitura em preto e papel, com fotos e tabelas."><style>{css}</style></head><body>{c}<script>{js}</script></body></html>', 'utf8')
print('ok', [(d['slug'], d['min']) for d in ds])

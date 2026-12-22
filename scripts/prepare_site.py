"""Apply the editable site refinements to the extracted website."""
from pathlib import Path
import re
import html
import urllib.request
import concurrent.futures

root = Path("_site")
css = root / "assets/style.css"
base_css = css.read_text(encoding="utf-8")
# Discard any desktop-only font reference and the invalid fragments in the uploaded CSS.
base_css = re.sub(r'@font-face\s*\{[^}]*X:/[^}]*\}', '', base_css, flags=re.I)
css.write_text(base_css, encoding="utf-8")
for page in root.glob("*.html"):
    content = page.read_text(encoding="utf-8")
    if "assets/refinements.css" not in content:
        content = content.replace("</head>", '<link rel="stylesheet" href="assets/refinements.css"></head>', 1)
    if 'name="robots"' not in content:
        content = content.replace("</head>", '<meta name="robots" content="noindex,nofollow"></head>', 1)
    page.write_text(content, encoding="utf-8")

# Images are sourced from the current official clinic website, not generated marks.
plans = [
    ("Unimed", "926e87_1e146842877e4e319c43bf982237869d~mv2.png"),
    ("Bradesco Saúde", "926e87_4f45debe1ce145cf8a5ff1d1023006b7~mv2.jpg"),
    ("CABEFI", "926e87_6b4d73e932b2409db608ccf09e5fbfd7~mv2.jpg"),
    ("CASA Embrapa", "926e87_352e167eb76d4d4caf561db18c259983~mv2.png"),
    ("Fundação Copel", "926e87_fc2c7a3655df4e3d80ec9fa8090f0474~mv2.jpg"),
    ("Sane Saúde", "926e87_6c1ace1f7fd64dd1a6d161bb6e719b27~mv2.jpg"),
    ("Unipax", "926e87_f14c48af15a2450e86c5992ab771da87~mv2.jpg"),
    ("Prever", "926e87_60c31f1f0627461b9d045811e9a86fcd~mv2.png"),
    ("GRAM", "926e87_38cd1436e81f4b3db46dffb221a7150e~mv2.png"),
    ("Saúde Caixa", "926e87_12c3d3c54a2b4ace969c065d7bbf4cd0~mv2.png"),
]
logodir = root / "assets/convenios"
logodir.mkdir(parents=True, exist_ok=True)
def get_plan(item):
    name, filename = item
    remote = "https://static.wixstatic.com/media/" + filename
    local = logodir / filename
    src = remote
    try:
        request = urllib.request.Request(remote, headers={"User-Agent":"Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=15) as response:
            data = response.read()
            if response.headers.get_content_type().startswith("image/") and data:
                local.write_bytes(data)
                src = "assets/convenios/" + filename
    except Exception as e:
        print("Logo CDN fallback:", name, str(e))
    safe = html.escape(name)
    return f'<div class="insurance"><img src="{src}" alt="Logotipo {safe}" loading="lazy" onerror="this.hidden=true;this.style.display=\'none\'"><span>{safe}</span></div>'
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
    cards = "".join(pool.map(get_plan, plans))
page = root / "convenios.html"
content = page.read_text(encoding="utf-8")
content = re.sub(r'<div class="insurance-grid">.*?(?=<div class="band")', '<div class="insurance-grid">'+cards+'</div>', content, count=1, flags=re.S)
content = content.replace('<div class="band" style="margin-top:50px;border-radius:28px">','<div class="band insurance-cta" style="margin-top:50px;border-radius:28px">',1)
content = content.replace('<div class="wrap row" style="padding:0 0">','<div class="wrap row">',1)
page.write_text(content, encoding="utf-8")

# Preserve the blog design. New articles are draft educational adaptations of recent posts.
articles = [
    {
        "slug":"diabetes-e-visao", "topic":"Prevenção",
        "title":"Diabetes e visão: por que acompanhar a retina?",
        "desc":"Tanto o diabetes tipo 1 quanto o tipo 2 podem afetar a retina. Saiba por que o acompanhamento oftalmológico é importante.",
        "image":"assets/eye-exam.jpg",
        "intro":"O diabetes pode afetar os pequenos vasos sanguíneos da retina e causar retinopatia diabética. Essa alteração pode não provocar sintomas nas fases iniciais.",
        "sections":[("O acompanhamento faz diferença","Mesmo sem mudanças perceptíveis na visão, pessoas com diabetes devem conversar com seu médico sobre o acompanhamento da retina. A periodicidade depende do tipo de diabetes e das características de cada caso."),("Prevenção na rotina","O controle da glicemia e da pressão arterial, associado ao acompanhamento médico e oftalmológico, ajuda a reduzir o risco de complicações."),("Não espere os sintomas","Uma avaliação individualizada ajuda a identificar alterações e orientar os cuidados necessários.")],
    },
    {
        "slug":"lasik-ou-prk", "topic":"Cirurgia refrativa",
        "title":"LASIK ou PRK: a escolha começa na avaliação",
        "desc":"Conheça as diferenças gerais entre as técnicas de correção de grau a laser e a importância da avaliação individual.",
        "image":"assets/dr-equipment.jpg",
        "intro":"LASIK e PRK são técnicas de cirurgia refrativa a laser utilizadas, quando indicadas, para tratar erros de refração como miopia, astigmatismo e hipermetropia.",
        "sections":[("Duas técnicas, diferentes abordagens","No LASIK, o laser atua após a criação de um flap corneano. Na PRK, o tratamento é realizado na superfície da córnea após a remoção do epitélio."),("Qual técnica pode ser indicada?","A escolha depende de fatores como as características da córnea, a estabilidade do grau, a saúde ocular e as necessidades individuais."),("O primeiro passo","A avaliação oftalmológica permite discutir benefícios, riscos, limitações e recuperação antes de qualquer decisão sobre cirurgia.")],
    },
    {
        "slug":"cuidar-da-visao", "topic":"Saúde ocular",
        "title":"Cuidar da visão é cuidar do que você ainda quer ver",
        "desc":"A prevenção também faz parte dos planos para uma vida com mais conforto e autonomia.",
        "image":"assets/friends.jpg",
        "intro":"Ler, trabalhar, dirigir e aproveitar os encontros com as pessoas queridas são atividades em que a visão tem um papel importante. Cuidar dos olhos também é cuidar da rotina.",
        "sections":[("Atenção aos detalhes","Algumas alterações da visão podem ocorrer gradualmente. Mudanças na nitidez ou desconforto visual merecem avaliação."),("Inclua a saúde ocular nos seus planos","O acompanhamento oftalmológico permite orientar os cuidados conforme a idade, o histórico e as necessidades de cada pessoa."),("Um conselho para todos os ciclos","Não é preciso esperar uma dificuldade para conversar com o oftalmologista sobre prevenção e saúde ocular.")],
    },
]
template = (root / "artigo.html").read_text(encoding="utf-8")
blog = root / "blog.html"
b = blog.read_text(encoding="utf-8")
new_cards = []
for article in articles:
    esc = html.escape
    slug = article["slug"]
    title = esc(article["title"])
    desc = esc(article["desc"], quote=True)
    topic = esc(article["topic"])
    image = esc(article["image"], quote=True)
    body = f'<section class="section soft"><div class="wrap article"><div class="breadcrumb"><a href="blog.html">Conteúdos</a> / <span>{topic}</span></div><div class="kicker">{topic} · Saúde ocular</div><h1>{title}</h1><div class="by">Conteúdo educativo em prévia, sujeito à revisão médica.</div><p>{esc(article["intro"])}</p><img src="{image}" alt="Imagem ilustrativa sobre saúde ocular">'
    for heading, paragraph in article["sections"]:
        body += f'<h2>{esc(heading)}</h2><p>{esc(paragraph)}</p>'
    body += '<a class="btn" href="agendar.html">Agendar avaliação</a></div></section>'
    doc = re.sub(r'<title>.*?</title>', f'<title>{title} | Dr. Anderson Kusumoto</title>', template, count=1, flags=re.S)
    doc = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', doc, count=1)
    doc = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{title}">', doc, count=1)
    doc = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">', doc, count=1)
    doc = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{image}">', doc, count=1)
    doc = re.sub(r'<script type="application/ld\+json">.*?</script>', '', doc, count=1, flags=re.S)
    doc = re.sub(r'<section class="section soft">.*?</section>', lambda _:body, doc, count=1, flags=re.S)
    (root / f"{slug}.html").write_text(doc, encoding="utf-8")
    new_cards.append(f'<a class="article-card" href="{slug}.html"><img src="{image}" alt="Imagem ilustrativa do artigo"><div class="body"><div class="meta">{topic} · leitura 3 min</div><h3>{title}</h3><p>{desc}</p></div></a>')
if 'href="diabetes-e-visao.html"' not in b:
    b = b.replace('<div class="grid-3">','<div class="grid-3">'+''.join(new_cards),1)
blog.write_text(b, encoding="utf-8")
assert 'insurance-cta' in page.read_text(encoding="utf-8")
assert len(list(root.glob("*.html"))) >= 17
assert "diabetes-e-visao.html" in blog.read_text(encoding="utf-8")
print("Website refinements ready.")

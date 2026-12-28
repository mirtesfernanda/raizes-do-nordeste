"""Gera docs/documento.html; no navegador, imprima em PDF."""
import base64
import html
import json
import re
from pathlib import Path

import markdown

DOCS = Path("docs")
capa = json.loads((DOCS / "capa.json").read_text(encoding="utf-8"))
if "PREENCHER" in capa.values():
    raise SystemExit("Preencha docs/capa.json")


def ler(nome):
    return (DOCS / nome).read_text(encoding="utf-8")


def converter(texto):
    saida = []
    for n, parte in enumerate(re.split(r"```mermaid\n(.*?)```", texto, flags=re.S)):
        if n % 2:
            saida.append(f'<pre class="mermaid">{html.escape(parte)}</pre>')
        else:
            parte = re.sub(r"^(#+) ", r"#\1 ", parte, flags=re.M)
            saida.append(markdown.markdown(parte, extensions=["tables", "fenced_code"]))
    return "".join(saida)


def evidencias():
    arquivos = sorted((DOCS / "evidencias").iterdir())
    textos = [a for a in arquivos if a.suffix == ".txt"]
    imagens = [a for a in arquivos if a.suffix == ".png"]
    if not textos or not imagens:
        raise SystemExit("Faltam evidências: .txt e .png em docs/evidencias")
    partes = [f"<h3>{a.stem}</h3><pre>{html.escape(a.read_text(encoding='utf-8'))}</pre>" for a in textos]
    partes += [f'<h3>{a.stem}</h3><img src="data:image/png;base64,{base64.b64encode(a.read_bytes()).decode()}">'
               for a in imagens]
    return "".join(partes)


revisao, referencias = ler("06-usabilidade-revisao.md").split("## Referências")
links = "".join(f'<p>{r}: <a href="{html.escape(capa[k])}">{html.escape(capa[k])}</a></p>' for k, r in (
    ("repositorio", "Repositório"), ("swagger", "Swagger"), ("colecao", "Coleção Postman")))
execucao = ler("../README.md").split("## Executar")[1].split("## Estrutura")[0]


def doc(nome):
    return converter(ler(nome).split("\n", 1)[1])


secoes = [
    ("Introdução", doc("00-introducao.md")),
    ("Análise e requisitos", doc("01-requisitos.md")),
    ("Diagramas e arquitetura", doc("03-modelagem.md") + doc("02-arquitetura.md") + doc("04-atividades.md")),
    ("API e endpoints", doc("07-api.md")),
    ("LGPD, privacidade e segurança", doc("09-lgpd.md")),
    ("Entrega técnica", links + converter("## Executar" + execucao)),
    ("Plano de testes e evidências", doc("05-testes.md") + evidencias()),
    ("Conclusão", doc("08-conclusao.md") + converter(revisao)),
]
campos = ("curso", "disciplina", "professor", "polo", "semestre")
dados = "".join(f"<p>{html.escape(capa[k])}</p>" if k in ("curso", "disciplina") else
                f"<p>{k.title()}: {html.escape(capa[k])}</p>" for k in campos if capa[k])
sumario = "".join(f"<li>{t}</li>" for t, _ in secoes)
corpo = "".join(f"<section><h1>{n} {t.upper()}</h1>{c}</section>" for n, (t, c) in enumerate(secoes, 1))
(DOCS / "documento.html").write_text(f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<title>{capa['ru']}_Projeto_Back_End</title><style>
@page{{size:A4;margin:3cm 2cm 2cm 3cm;@top-right{{content:counter(page);font-size:10pt}}}}
@page:first{{@top-right{{content:none}}}}
body{{font:12pt/1.5 Arial,sans-serif;max-width:16cm;margin:auto}} p{{text-align:justify}}
section{{break-before:page}} h1,h2,h3,h4{{font-size:12pt}} .capa{{text-align:center}} .capa p{{text-align:center}}
table{{border-collapse:collapse;width:100%;font-size:10pt;line-height:1.2}} td,th{{border:1px solid #444;padding:3px}}
pre{{white-space:pre-wrap;font-size:10pt;line-height:1.2;overflow-wrap:anywhere}} img,svg{{max-width:100%}}
.mermaid,img{{break-inside:avoid}}
</style><div class="capa"><p><b>CENTRO UNIVERSITÁRIO INTERNACIONAL UNINTER</b></p>{dados}
<p style="margin:5cm 0"><b>PROJETO MULTIDISCIPLINAR — TRILHA BACK-END<br>REDE RAÍZES DO NORDESTE</b></p>
<p>{capa['aluna']}<br>RU {capa['ru']}</p><p style="margin-top:6cm">2026</p></div>
<section><h1>SUMÁRIO</h1><ol>{sumario}<li style="list-style:none">Referências</li></ol></section>{corpo}
<section><h1>REFERÊNCIAS</h1>{converter(referencias)}</section>
<script src="https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js"></script>
<script>mermaid.initialize({{startOnLoad:true}})</script></html>""", encoding="utf-8")
print("Gerado docs/documento.html")

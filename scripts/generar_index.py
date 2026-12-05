"""Genera public/index.html a partir de boceto/Main.dc.html.

- Cambia las rutas /_blob/<id> del artefacto por las rutas locales de public/assets/
  (según boceto/assets_manifest.json).
- Apunta a support.js, el runtime mínimo que hace funcionar el boceto en un navegador.

Uso (desde la raíz del repositorio):
    python scripts/generar_index.py
"""
import json
import pathlib
import re

raiz = pathlib.Path(__file__).resolve().parent.parent
manifiesto = json.loads((raiz / "boceto/assets_manifest.json").read_text(encoding="utf-8"))
html = (raiz / "boceto/Main.dc.html").read_text(encoding="utf-8")

for blob_id, ruta in manifiesto.items():
    # Rutas absolutas (empiezan con /): así funcionan también en direcciones como /articulos/<nombre>.
    html = html.replace(f"/_blob/{blob_id}", "/" + ruta)

restos = re.findall(r"/_blob/[0-9a-f]+", html)
if restos:
    raise SystemExit(f"Quedan rutas sin traducir: {sorted(set(restos))}")

# Las imágenes cuyo src es una variable ({{c.logo}}) se marcan con data-dc-src para que
# el navegador no pida un archivo inexistente antes de que support.js las rellene.
html = html.replace('<img src="{{', '<img data-dc-src="{{')

# defer: el navegador dibuja el esqueleto de carga sin esperar a support.js (que se ejecuta al terminar de leer la página).
html = html.replace('src="./support.js"', 'src="/support.js" defer')

relativas = re.findall(r'(?:src|href)="(?:assets/|support\.js)[^"]*"', html)
if relativas:
    raise SystemExit(f"Quedan rutas relativas: {sorted(set(relativas))}")
html = html.replace('<html lang="en">', '<html lang="es">', 1)
html = html.replace("<title>Portafolio Panel</title>",
                    "<title>Portafolio · Cristian David Miranda Garces</title>", 1)

# Esqueleto de carga (boceto/esqueleto.html): la parte @cabeza va en <head> y la @cuerpo al inicio de <body>.
esq = (raiz / "boceto/esqueleto.html").read_text(encoding="utf-8")
partes = re.split(r"<!-- @(cabeza|cuerpo) -->\n", esq)
if partes[1::2] != ["cabeza", "cuerpo"]:
    raise SystemExit("boceto/esqueleto.html debe tener las marcas <!-- @cabeza --> y <!-- @cuerpo -->")
cabeza, cuerpo = partes[2], partes[4]
if html.count("</head>") != 1 or html.count("<body>") != 1:
    raise SystemExit("No encuentro <head> o <body> para insertar el esqueleto")
html = html.replace("</head>", cabeza + "</head>", 1)
html = html.replace("<body>", "<body>\n" + cuerpo, 1)

(raiz / "public/index.html").write_text(html, encoding="utf-8")
print("Listo: public/index.html")

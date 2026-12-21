#!/usr/bin/env python3
"""Dibuja en local mesas .dc.html del canvas: las revisa en texto y, con --imagen, las captura juntas.

ver-mesas.py <carpeta project/> [--imagen salida.png] [--escala 0.6] <mesa> [<mesa>…]
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

CHROMES = [
    os.environ.get("CHROME", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome",
    "chromium",
]
SEPARACION = 20

REVISION = r"""
function terminarAnimaciones(documento) {
  for (const animacion of documento.getAnimations()) {
    if (animacion.playState === 'paused') continue;
    if (animacion.effect.getComputedTiming().endTime === Infinity) animacion.cancel();
    else animacion.finish();
  }
}

function palabraSuelta(elemento) {
  const nodo = elemento.childNodes.length === 1 && elemento.firstChild.nodeType === 3 && elemento.firstChild;
  const texto = nodo ? nodo.data.trimEnd() : '';
  const corte = texto.lastIndexOf(' ');
  if (corte < 1) return null;
  const altura = (desde, hasta) => {
    const rango = elemento.ownerDocument.createRange();
    rango.setStart(nodo, desde);
    rango.setEnd(nodo, hasta);
    return rango.getBoundingClientRect().top;
  };
  return altura(corte + 1, texto.length) > altura(corte - 1, corte) + 4 ? texto.slice(corte + 1) : null;
}

const esperar = (ms) => new Promise((seguir) => setTimeout(seguir, ms));

async function cargarTipografias(documento) {
  for (let i = 0; i < 20 && !documento.fonts.size; i++) await esperar(200);
  const enUso = new Set();
  for (const e of documento.body.querySelectorAll('*')) {
    const { fontStyle, fontWeight, fontFamily } = documento.defaultView.getComputedStyle(e);
    if (e.innerText?.trim()) enUso.add(`${fontStyle} ${fontWeight} 16px ${fontFamily}`);
  }
  const cargas = await Promise.allSettled([...enUso].map((letra) => documento.fonts.load(letra)));
  await documento.fonts.ready;
  return documento.fonts.size > 0 && cargas.every((c) => c.status === 'fulfilled');
}

async function revisar(marco) {
  const { body } = marco.contentDocument;
  const conTipografias = await cargarTipografias(marco.contentDocument);
  terminarAnimaciones(marco.contentDocument);
  const avisos = new Set();
  if (!body.innerText.trim()) avisos.add('mesa vacía');
  if (body.innerText.includes('{{')) avisos.add('hueco {{…}} sin resolver');
  if (!conTipografias) avisos.add('sin sus tipografías: los saltos de línea no son fiables');
  let fin = 0;
  for (const e of body.querySelectorAll('a,button,input,h1,h2,h3,li,p,span')) {
    if (!e.getClientRects().length || e.closest('[aria-hidden=true]')) continue;
    const caja = e.getBoundingClientRect();
    const texto = (e.innerText || e.value || '').trim().slice(0, 30);
    fin = Math.max(fin, caja.bottom);
    if (caja.right > marco.clientWidth + 1 || caja.left < -1) avisos.add('se sale: ' + texto);
    if (e.clientWidth && e.scrollWidth > e.clientWidth + 1) avisos.add('cortado: ' + texto);
    const suelta = palabraSuelta(e);
    if (suelta) avisos.add('palabra suelta: ' + suelta);
  }
  return `${marco.dataset.mesa} | alto ${marco.clientHeight}, contenido hasta ${Math.round(fin)} | ${[...avisos].join('; ') || 'ok'}`;
}

addEventListener('load', async () => {
  await esperar(2500);
  const informes = await Promise.all([...document.querySelectorAll('iframe')].map(revisar));
  document.getElementById('informe').textContent = informes.join('\n');
});
"""


def pagina(mesas):
    marcos = "".join(
        f'<iframe data-mesa="{m}" src="{m}.dc.html" style="flex:none;border:0;background:#fff;'
        f'width:{b["w"]}px;height:{b["h"]}px"></iframe>'
        for m, b in mesas.items()
    )
    return (
        "<!doctype html><meta charset=utf-8><body style='margin:0;background:#bbb'><pre id=informe hidden></pre>"
        f"<script>{REVISION}</script><div style='display:flex;gap:{SEPARACION}px;align-items:flex-start'>{marcos}</div>"
    ).encode()


class Servidor(SimpleHTTPRequestHandler):
    def __init__(self, *args, portada, faltan, **kwargs):
        self.portada, self.faltan = portada, faltan
        super().__init__(*args, **kwargs)

    def do_GET(self):
        if self.path != "/":
            return super().do_GET()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(self.portada)

    def translate_path(self, path):
        local = Path(super().translate_path(path))
        if local.name == "support.js" and not local.exists():
            return str(motor(Path(self.directory)))
        return str(local)

    def send_error(self, code, *args, **kwargs):
        if code == 404 and not self.path.endswith("favicon.ico"):
            self.faltan.add(self.path.lstrip("/"))
        super().send_error(code, *args, **kwargs)

    def log_message(self, *args):
        pass


def motor(carpeta):
    return carpeta.parent / "artifact-type" / "dc-runtime.js"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("carpeta", type=Path)
    parser.add_argument("mesas", nargs="+")
    parser.add_argument("--imagen", type=Path)
    parser.add_argument("--escala", type=float, default=0.6)
    args = parser.parse_args()

    chrome = next((c for c in CHROMES if c and shutil.which(c)), None)
    if not chrome:
        sys.exit("No encuentro Chrome: indica su ruta en la variable CHROME.")
    carpeta = args.carpeta.resolve()
    if not (carpeta / "support.js").exists() and not motor(carpeta).exists():
        sys.exit(f"Falta el motor del canvas: lee artifact-type/dc-runtime.js y déjalo en {motor(carpeta)}.")

    indice = json.loads((carpeta / "canvas.json").read_text(encoding="utf-8"))["boards"]
    nombres = [m.removesuffix(".dc.html") for m in args.mesas]
    if desconocidas := [m for m in nombres if f"{m}.dc.html" not in indice]:
        sys.exit("No están en canvas.json: " + ", ".join(desconocidas))
    mesas = {m: indice[f"{m}.dc.html"] for m in nombres}

    faltan = set()
    servidor = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(Servidor, directory=str(carpeta), portada=pagina(mesas), faltan=faltan)
    )
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    ancho = sum(b["w"] + SEPARACION for b in mesas.values()) - SEPARACION
    alto = max(b["h"] for b in mesas.values())

    perfil = tempfile.mkdtemp()

    def abrir(*opciones):
        orden = [
            chrome, "--headless=new", f"--user-data-dir={perfil}", "--no-first-run", "--hide-scrollbars",
            "--virtual-time-budget=20000", f"--window-size={ancho},{alto}", *opciones,
            f"http://127.0.0.1:{servidor.server_port}/",
        ]
        return subprocess.run(orden, capture_output=True, text=True, timeout=120).stdout

    try:
        informe = re.search(r'<pre id="informe"[^>]*>(.+?)</pre>', abrir("--dump-dom"), re.S)
        if not informe:
            sys.exit("Chrome no ha podido dibujar las mesas.")
        print(html.unescape(informe[1]))
        if faltan:
            print("Faltan ficheros: " + ", ".join(sorted(faltan)))
        if args.imagen:
            args.imagen.unlink(missing_ok=True)
            abrir(f"--force-device-scale-factor={args.escala}", f"--screenshot={args.imagen.resolve()}")
            if not args.imagen.exists():
                sys.exit("Chrome no ha podido hacer la captura.")
            print(f"Imagen: {args.imagen}")
    finally:
        shutil.rmtree(perfil, ignore_errors=True)


if __name__ == "__main__":
    main()

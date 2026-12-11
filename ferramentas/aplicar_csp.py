#!/usr/bin/env python3
"""Insere a Content-Security-Policy (CSP) nas páginas geradas do Prefeitura em Dia.

Rode como ÚLTIMO passo do gerador, depois de escrever os .html e antes do commit:

    python3 aplicar_csp.py caminho/da/pasta/do/site

O script calcula o hash SHA-256 de cada <script> embutido na própria página.
Assim, se o código JavaScript do gerador mudar, a política acompanha sozinha.
Rodar duas vezes não duplica nada: a CSP antiga é trocada pela nova.
"""
import base64
import hashlib
import pathlib
import re
import sys

# Endereço do contador de visitas (GoatCounter).
GOATCOUNTER = "https://prefeituraemdia.goatcounter.com"

SCRIPT_EMBUTIDO = re.compile(r"<script>(.*?)</script>", re.S)
CSP_ANTIGA = re.compile(r'[ \t]*<meta http-equiv="Content-Security-Policy"[^>]*>\n?', re.I)
REFERRER_ANTIGO = re.compile(r'[ \t]*<meta name="referrer"[^>]*>\n?', re.I)
CHARSET = re.compile(r'<meta charset="utf-8">\n?', re.I)


def politica(html: str) -> str:
    hashes = []
    for m in SCRIPT_EMBUTIDO.finditer(html):
        h = base64.b64encode(hashlib.sha256(m.group(1).encode("utf-8")).digest()).decode()
        if f"'sha256-{h}'" not in hashes:
            hashes.append(f"'sha256-{h}'")
    diretivas = [
        "default-src 'none'",
        "script-src 'self' " + " ".join(hashes) + " https://gc.zgo.at",
        # 'unsafe-inline' em estilos é necessário por causa dos atributos style="..."
        # dos gráficos. CSS não executa código; o risco é baixo.
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
        "font-src https://fonts.gstatic.com",
        "img-src 'self' " + GOATCOUNTER,
        "connect-src " + GOATCOUNTER,
        "base-uri 'none'",
        "form-action 'none'",
        "object-src 'none'",
        "upgrade-insecure-requests",
    ]
    return "; ".join(diretivas)


def aplicar(caminho: pathlib.Path) -> None:
    html = caminho.read_text(encoding="utf-8")
    html = CSP_ANTIGA.sub("", html)
    html = REFERRER_ANTIGO.sub("", html)
    if not CHARSET.search(html):
        sys.exit(f"{caminho}: não achei <meta charset=\"utf-8\">; nada foi alterado.")
    metas = (
        f'<meta http-equiv="Content-Security-Policy" content="{politica(html)}">\n'
        '<meta name="referrer" content="strict-origin-when-cross-origin">\n'
    )
    # A CSP precisa vir antes de qualquer <script>: logo depois do charset.
    html = CHARSET.sub(lambda m: m.group(0) + metas, html, count=1)
    caminho.write_text(html, encoding="utf-8")
    print(f"CSP aplicada: {caminho}")


if __name__ == "__main__":
    pasta = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    paginas = sorted(pasta.glob("*.html"))
    if not paginas:
        sys.exit(f"Nenhum .html em {pasta}")
    for p in paginas:
        aplicar(p)

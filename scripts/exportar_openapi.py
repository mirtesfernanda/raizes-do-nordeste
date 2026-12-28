"""Publica o contrato em docs/swagger para o GitHub Pages."""
import json
from pathlib import Path

from raizes.api.main import app

destino = Path("docs/swagger")
(destino / "openapi.json").write_text(json.dumps(app.openapi(), ensure_ascii=False, indent=1), encoding="utf-8")
(destino / "index.html").write_text("""<!doctype html><meta charset="utf-8"><title>Raízes API</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17.14/swagger-ui.css">
<div id="ui"></div><script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17.14/swagger-ui-bundle.js"></script>
<script>SwaggerUIBundle({url:"openapi.json",dom_id:"#ui",supportedSubmitMethods:[]})</script>""", encoding="utf-8")
print("Contrato exportado para docs/swagger")

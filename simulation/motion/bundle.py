"""Build a single HTML replay lab. No package manager or server required."""

import base64
import gzip
import json
from .experiments import ROOT


def build():
    v = ROOT / "viewer"
    html = (v / "index.html").read_text()
    html = html.replace(
        '<link rel="stylesheet" href="style.css">',
        "<style>" + (v / "style.css").read_text() + "</style>",
    )

    def module(path):
        src = (
            (v / path)
            .read_text()
            .replace("./three.core.min.js", "core")
            .replace("./vendor/OrbitControls.js", "orbit")
        )
        return "data:text/javascript;base64," + base64.b64encode(src.encode()).decode()

    modules = {
        "three": "vendor/three.module.min.js",
        "core": "vendor/three.core.min.js",
        "orbit": "vendor/OrbitControls.js",
        "flat": "flat.js",
        "scene": "scene.js",
        "app": "app.js",
        "power": "power.js",
        "sense": "sense.js",
    }
    imports = json.dumps({"imports": {k: module(p) for k, p in modules.items()}})
    html = html[: html.index('{"imports"')] + imports + html[html.index("</script>") :]
    files = {
        str(p.relative_to(v)): base64.b64encode(
            gzip.compress(p.read_bytes(), mtime=0)
        ).decode()
        for p in sorted((v / "runs").glob("*.json"))
    }
    boot = """<script>
    const files=FILES
    window.readLocal=async name=>{
        const bytes=Uint8Array.from(atob(files[name]),x=>x.charCodeAt(0))
        return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
    }
    </script><script type="module">import 'app'</script>""".replace(
        "FILES", json.dumps(files)
    )
    html = html.replace('<script type="module" src="app.js"></script>', boot)
    html = html.replace(
        "</body>",
        "<!-- Three.js license\n" + (v / "vendor/LICENSE").read_text() + "-->\n</body>",
    )
    (ROOT / "Stockhuman.html").write_text(html)


if __name__ == "__main__":
    build()

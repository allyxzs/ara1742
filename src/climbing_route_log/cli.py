
"""CLI: demo | log <file.json> | grafico [path] | serve | --version [--lang en|pt|es]."""
import json, sys
from pathlib import Path
from .core import DEMO, LABELS, analyze, grafico_svg
from .web import DICIONARIOS

def show(result, lang):
    d = DICIONARIOS.get(lang, DICIONARIOS["en"])
    print("ARA 1742 Climbing Route Log — " + d["slogan"])
    for label, m in zip(LABELS, result["metrics"]):
        print(f"{label}: {m['v']:g}{m['suffix']}")
    print("verdict: " + result["verdict"] + " — " + d["v_" + result["verdict"]])
    print(d["note"])

def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    lang = "en"
    if "--lang" in args:
        i = args.index("--lang"); lang = args[i + 1] if i + 1 < len(args) else ""
        args = args[:i] + args[i + 2:]
        if lang not in ("en", "pt", "es"):
            print("--lang must be en|pt|es", file=sys.stderr); return 2
    cmd = args[0] if args else "demo"
    try:
        if cmd == "--version":
            print("ara1742 1.0.0")
        elif cmd == "demo":
            print("demo (fictional data, 2026-12-18)"); show(analyze(DEMO), lang)
        elif cmd == "log":
            if len(args) < 2:
                print("usage: ara1742 log <file.json>", file=sys.stderr); return 2
            show(analyze(json.loads(Path(args[1]).read_text(encoding="utf-8"))), lang)
        elif cmd == "grafico":
            svg = grafico_svg(analyze(DEMO))
            if len(args) > 1: Path(args[1]).write_text(svg, encoding="utf-8")
            else: sys.stdout.write(svg)
        elif cmd == "serve":
            from .server import serve; serve()
        else:
            print("usage: ara1742 demo|log <file.json>|grafico [path]|serve|--version [--lang en|pt|es]", file=sys.stderr)
            return 2
    except Exception as exc:
        print(str(exc), file=sys.stderr); return 1
    return 0

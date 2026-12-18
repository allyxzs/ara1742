
"""Climbing route log core: send rate, hardest sent, pyramid base."""
DEMO = {'routes': [{'name': 'Linha do Sol', 'grade': 6.0, 'attempts': 2, 'sent': True, 'heightM': 28}, {'name': 'Fissura Central', 'grade': 6.5, 'attempts': 4, 'sent': True, 'heightM': 35}, {'name': 'Teto Amarelo', 'grade': 7.0, 'attempts': 9, 'sent': False, 'heightM': 22}, {'name': 'Aresta Fina', 'grade': 6.2, 'attempts': 1, 'sent': True, 'heightM': 30}, {'name': 'Dihedro Azul', 'grade': 6.8, 'attempts': 6, 'sent': True, 'heightM': 40}, {'name': 'Projeto Vertical', 'grade': 7.2, 'attempts': 12, 'sent': False, 'heightM': 25}, {'name': 'Via do Lago', 'grade': 5.8, 'attempts': 1, 'sent': True, 'heightM': 18}]}
def _r2(x): return round(float(x) + 1e-9, 2)
def analyze(data):
    routes = (data or {}).get("routes")
    if not isinstance(routes, list) or not routes:
        raise ValueError("routes must be a non-empty array")
    for r in routes:
        if not (r.get("grade", 0) > 0) or r.get("attempts", 0) < 1 or r.get("heightM", 0) < 0:
            raise ValueError("each route needs grade>0, attempts>=1, heightM>=0")
    sent = [r for r in routes if r.get("sent")]
    hardest_sent = max((r["grade"] for r in sent), default=0)
    hardest_tried = max(r["grade"] for r in routes)
    metres = sum(r["heightM"] for r in sent)
    avg_att = _r2(sum(r["attempts"] for r in routes) / len(routes))
    base = [r for r in sent if r["grade"] <= hardest_sent - 0.5] if hardest_sent else []
    pyramid = _r2(min(100, len(base) * 18 + len(sent) * 6)) if sent else 0
    open_top = [r for r in routes if not r.get("sent") and r["grade"] >= hardest_sent]
    verdict = "project" if open_top and avg_att >= 5 else ("top_heavy" if pyramid < 45 else "pyramid")
    return {"verdict": verdict,
      "metrics": [
        {"k": "m1", "v": len(routes), "suffix": ""},
        {"k": "m2", "v": _r2(len(sent) / len(routes) * 100), "suffix": "%"},
        {"k": "m3", "v": hardest_sent, "suffix": ""},
        {"k": "m4", "v": metres, "suffix": "m"},
        {"k": "m5", "v": avg_att, "suffix": ""},
        {"k": "m6", "v": pyramid, "suffix": ""}],
      "details": [{"k": "d1", "v": str(len(sent))},
                  {"k": "d2", "v": str(len([r for r in routes if not r.get("sent")]))},
                  {"k": "d3", "v": str(hardest_tried)}]}

LABELS = ['Routes', 'Send rate %', 'Hardest sent (grade)', 'Metres climbed', 'Avg attempts', 'Pyramid score /100']
def grafico_svg(result):
    mx = max([abs(m["v"]) for m in result["metrics"]] + [1])
    rows = []
    for i, m in enumerate(result["metrics"]):
        y = 64 + i * 44; w = abs(m["v"]) / mx * 420
        rows.append(f'<text x="24" y="{y+16}" fill="#cbd5e1" font-size="14">{LABELS[i]}</text>'
          f'<rect x="270" y="{y}" width="420" height="20" rx="10" fill="#232b3d"/>'
          f'<rect x="270" y="{y}" width="{w:.2f}" height="20" rx="10" fill="#fbbf24"/>'
          f'<text x="700" y="{y+16}" fill="#f4f7fb" font-size="14">{m["v"]:g}{m["suffix"]}</text>')
    h = 64 + len(result["metrics"]) * 44 + 24
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{h}" viewBox="0 0 800 {h}">'
      f'<rect width="800" height="{h}" fill="#0a0e16"/>'
      f'<text x="24" y="38" fill="#f4f7fb" font-size="20" font-weight="bold">ARA 1742 · Climbing Route Log — demo</text>'
      + "".join(rows) + "</svg>\n")

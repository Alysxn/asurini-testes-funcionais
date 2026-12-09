"""Consolida os JUnit XML das suítes em uma tabela Markdown de métricas.

Uso: python scripts/gerar_metricas.py reports/api/junit.xml reports/ui/junit.xml [> metricas.md]
No CI a saída vai para o resumo do job ($GITHUB_STEP_SUMMARY).
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def resumir(caminho: Path) -> dict:
    raiz = ET.parse(caminho).getroot()
    casos = raiz.iter("testcase")
    r = {"total": 0, "passou": 0, "falhou": 0, "erro": 0, "xfail": 0, "pulado": 0, "tempo": 0.0, "falhas": []}
    for caso in casos:
        r["total"] += 1
        r["tempo"] += float(caso.get("time", 0) or 0)
        nome = f"{caso.get('classname', '')}::{caso.get('name', '')}"
        if caso.find("failure") is not None:
            r["falhou"] += 1
            r["falhas"].append(nome)
        elif caso.find("error") is not None:
            r["erro"] += 1
            r["falhas"].append(nome)
        elif (sk := caso.find("skipped")) is not None:
            if sk.get("type") == "pytest.xfail":
                r["xfail"] += 1
            else:
                r["pulado"] += 1
        else:
            r["passou"] += 1
    return r


def main(arquivos) -> int:
    linhas = ["## Métricas da execução", "",
              "| Suíte | Total | Passou | Falhou | Erro | xfail (defeito conhecido) | Pulado | Tempo (s) |",
              "|---|---|---|---|---|---|---|---|"]
    soma = {"total": 0, "passou": 0, "falhou": 0, "erro": 0, "xfail": 0, "pulado": 0, "tempo": 0.0}
    falhas = []
    for arq in arquivos:
        p = Path(arq)
        if not p.exists():
            linhas.append(f"| {p.parent.name or p.name} | (relatório não gerado) | | | | | | |")
            continue
        r = resumir(p)
        for k in soma:
            soma[k] += r[k]
        falhas += r["falhas"]
        linhas.append(f"| {p.parent.name.upper()} | {r['total']} | {r['passou']} | {r['falhou']} | {r['erro']} | "
                      f"{r['xfail']} | {r['pulado']} | {r['tempo']:.1f} |")
    linhas.append(f"| **Total** | **{soma['total']}** | **{soma['passou']}** | **{soma['falhou']}** | "
                  f"**{soma['erro']}** | **{soma['xfail']}** | **{soma['pulado']}** | **{soma['tempo']:.1f}** |")
    executados = soma["total"] - soma["pulado"]
    if executados:
        conforme = 100 * soma["passou"] / executados
        linhas += ["", f"Conformidade (passou / executados): **{conforme:.1f}%** — "
                       f"os {soma['xfail']} xfail são testes que descrevem o comportamento correto e falham "
                       "por defeitos registrados no relatório de qualidade."]
    if falhas:
        linhas += ["", "### Falhas inesperadas", ""] + [f"- `{f}`" for f in falhas]
    print("\n".join(linhas))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["reports/api/junit.xml", "reports/ui/junit.xml"]))

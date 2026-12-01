"""Bases de isolados de mentira, no formato do NCBI Pathogen Detection.

Pequenas o bastante para o treino levar poucos segundos, e montadas para que
cada regra do pipeline tenha um caso que a prove:

* drogax: treinável. Clusters de 3 isolados, metade resistente; quem é
  resistente tem o gene geneR_S91F.
* drogay: 4 resistentes só, não dá para treinar.
* linhas incompletas (sem antibiograma, sem genótipo, só "I") que precisam
  ser descartadas.
* gene "raro" em só 2 isolados, que não pode virar variável.
"""

from __future__ import annotations

import csv
import io
import random

COLUNAS = ["#Organism group", "Isolate", "SNP cluster", "Location",
           "Isolation source", "AST phenotypes", "AMR genotypes"]

# Quantas linhas da base não servem para drogax, de propósito.
INCOMPLETAS = 4


def linhas(n_clusters: int = 40, semente: int = 0) -> list[dict]:
    rnd = random.Random(semente)
    saida = []
    for c in range(n_clusters):
        resistente = c % 2 == 0
        for k in range(3):
            i = c * 3 + k
            genes = ["mtrR=COMPLETE", "penA_A311V=POINT"]
            if resistente:
                genes.append("geneR_S91F=POINT")
            if rnd.random() < 0.3:
                genes.append("ruido=COMPLETE")
            if i in (1, 2):
                genes.append("raro=COMPLETE")
            ast = [f"drogax={'R' if resistente else 'S'}"]
            ast.append(f"drogay={'R' if i < 4 else 'S'}")
            saida.append({
                "#Organism group": "Bacteria ficticia",
                "Isolate": f"PDT{i:09d}.1",
                "SNP cluster": f"PDS{c:09d}.1",
                "Location": "Brasil: Belo Horizonte" if i % 2 else "Brasil: Contagem",
                "Isolation source": "urogenital",
                "AST phenotypes": ",".join(ast),
                "AMR genotypes": ",".join(genes),
            })
    # As que o pipeline tem que descartar para drogax (RN01, RN04).
    saida += [
        {"Isolate": "SEM_AST", "SNP cluster": "PDSX1",
         "AST phenotypes": "", "AMR genotypes": "geneR_S91F=POINT"},
        {"Isolate": "SEM_GENES", "SNP cluster": "PDSX2",
         "AST phenotypes": "drogax=R", "AMR genotypes": ""},
        {"Isolate": "INTERMEDIARIO", "SNP cluster": "PDSX3",
         "AST phenotypes": "drogax=I", "AMR genotypes": "mtrR=COMPLETE"},
        {"Isolate": "SDD", "SNP cluster": "",
         "AST phenotypes": "drogax=SDD", "AMR genotypes": "mtrR=COMPLETE"},
    ]
    return saida


def texto(sep: str = ",", **kw) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLUNAS, delimiter=sep, restval="",
                       lineterminator="\n")
    w.writeheader()
    w.writerows(linhas(**kw))
    return buf.getvalue()


def salvar(caminho, sep: str = ",", **kw):
    caminho.write_text(texto(sep, **kw), encoding="utf-8")
    return caminho

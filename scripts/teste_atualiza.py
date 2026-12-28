"""Regras do atualiza.py que quebrariam o perfil em silêncio. Sem rede: python -m unittest scripts/teste_atualiza.py"""
import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import atualiza as A
from curadoria import DESTAQUES, PROJETOS


def repo(nome, ling=("Python",), pastas=0, criado="2026-01-01T00:00:00Z", **mais):
    r = {"name": nome, "html_url": f"https://github.com/x/{nome}", "created_at": criado, "topics": [], "description": None,
         "fork": False, "archived": False, "private": False, "_ling": list(ling), "_bytes": 5000, "_pastas": pastas, **mais}
    r["_titulo"], r["_frase"] = A.titulo_e_resumo(r, "")
    r["_tema"], r["_desenho"] = A.tema(r, r["_ling"]), "orbe"
    return r


class Curadoria(unittest.TestCase):
    def test_config_aponta_para_coisas_que_existem(self):
        for nome, c in PROJETOS.items():
            self.assertLessEqual(set(c), {"desenho", "titulo", "frase", "detalhe", "tecnologias", "nota", "tema", "idioma"}, nome)
            self.assertIn(c.get("tema", "Estudos"), A.TEMAS, nome)
            for t in ("claro", "escuro") if "desenho" in c else ():
                self.assertTrue((A.RAIZ / "rabiscos" / f"{c['desenho']}-{t}.svg").exists(), nome)

    def test_readme_tem_as_marcas(self):
        for p in ("traducoes/modelo.md", *(i.pagina for i in A.IDIOMAS.values())):
            t = (A.RAIZ / p).read_text(encoding="utf-8")
            for m in ("destaques", "projetos", "linguagens", "deploy"):
                self.assertEqual((t.count(f"<!-- {m} -->"), t.count(f"<!-- /{m} -->")), (1, 1), (p, m))


class Selecao(unittest.TestCase):
    def test_destaque_na_ordem_e_sem_repetir(self):
        repos = [repo(n) for n in reversed(DESTAQUES)] + [repo("novo")]
        principais, outros = A.separa(repos)
        self.assertEqual([r["name"] for r in principais], DESTAQUES)
        self.assertEqual([r["name"] for r in outros], ["novo"])

    def test_destaque_que_sumiu_e_pulado(self):
        with contextlib.redirect_stderr(io.StringIO()) as err:
            principais, _ = A.separa([repo(DESTAQUES[1])])
        self.assertEqual([r["name"] for r in principais], [DESTAQUES[1]])
        self.assertIn(DESTAQUES[0], err.getvalue())

    def test_repositorio_novo_e_classificado_sozinho(self):
        for ling, topicos, esperado in ((["PHP"], [], "Web e aplicações"), (["R"], [], "Dados e machine learning"),
                                        (["Python"], ["web"], "Web e aplicações"), ([], [], "Web e aplicações")):
            self.assertEqual(repo("novo", ling, topics=topicos)["_tema"], esperado)
        self.assertEqual(repo("estudos-go", ["Go"])["_tema"], "Estudos")
        self.assertEqual(repo("hardwork-routine-simulator", ["PHP"])["_tema"], "Por diversão")

    def test_privado_fork_e_arquivado_ficam_de_fora(self):
        lista = [repo("ok"), repo("a", private=True), repo("b", fork=True), repo("c", archived=True), repo(A.USUARIO)]
        with mock.patch.object(A, "api", return_value=lista):
            self.assertEqual([r["name"] for r in A.lista_repos()], ["ok"])


class Texto(unittest.TestCase):
    def test_tema_vazio_nao_aparece(self):
        t = A.projetos([repo("novo", ["PHP"])])
        self.assertEqual(re.findall(r"<summary><b>(.*?)</b> · (.*?)</summary>", t), [("Web e aplicações", "1 projeto")])
        self.assertEqual(A.projetos([]), "")

    def test_html_de_fora_e_escapado(self):
        r = repo("novo", description="usa <script>alert(1)</script> & cia")
        r["_titulo"] = 'a "b" <i>'
        for t in (A.entrada(r), A.destaque(r)):
            self.assertNotIn("<script", t)
            self.assertNotIn("<i>", t)
            self.assertIn("&amp; cia", t)
            self.assertIn("&quot;b&quot;", t)  # dentro do alt

    def test_ordem_de_preferencia_da_descricao(self):
        md = "# Nome\n\nPrimeira frase do README do projeto. Segunda."
        frase = lambda nome, desc: A.titulo_e_resumo({"name": nome, "description": desc}, md)[1]
        self.assertEqual(frase("ticketflow", "do GitHub"), PROJETOS["ticketflow"]["frase"])
        self.assertEqual(frase("novo", "do GitHub"), "do GitHub")
        self.assertEqual(frase("novo", None), "Primeira frase do README do projeto.")
        self.assertEqual(A.titulo_e_resumo({"name": "novo"}, ""), ("novo", "Ainda sem descrição."))

    def test_colecao_conta_como_exercicio(self):
        repos = [repo("a", ["Python"]), repo("estudos-r", ["R", "Python"], 15), repo("b", ["TypeScript", "Python"])]
        self.assertEqual(A.conta_linguagens(repos), [("R", 0, 15), ("Python", 2, 0), ("TypeScript", 1, 0)])


class Falha(unittest.TestCase):
    def test_sem_api_o_que_havia_continua(self):
        antes = "# Eu\n\n" + "\n\n".join(f"<!-- {m} -->\n\nantigo {m}\n\n<!-- /{m} -->" for m in ("destaques", "projetos", "linguagens", "deploy"))
        for erro in (OSError("sem rede"), ValueError("json"), A.HTTPException("cortou")):
            with tempfile.TemporaryDirectory() as d, mock.patch.object(A, "RAIZ", Path(d)), mock.patch.object(A, "baixa", side_effect=erro), \
                    contextlib.redirect_stderr(io.StringIO()):
                (Path(d) / "README.md").write_text(antes, encoding="utf-8")
                A.main()
                depois = (Path(d) / "README.md").read_text(encoding="utf-8")
            for parte in ("# Diego Ribeiro", "antigo destaques", "antigo projetos", "antigo linguagens"):
                self.assertIn(parte, depois)
            self.assertIn("d20 do dia", depois)  # lua e dado não dependem da API


if __name__ == "__main__":
    unittest.main()

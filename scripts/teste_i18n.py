"""O que quebraria as traduções em silêncio. Sem rede e sem tradutor: python -m unittest scripts/teste_i18n.py"""
import contextlib
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import atualiza as A
import i18n
import traduz as T
from curadoria import DESTAQUES

RAIZ = i18n.RAIZ
DESCRICAO = "Controle de estoque para uma cooperativa, feito em React e PHP."


def repo(nome, descricao=None, ling=("Python",)):
    r = {"name": nome, "html_url": f"https://github.com/x/{nome}", "created_at": "2026-01-01T00:00:00Z", "topics": [], "description": descricao,
         "_ling": list(ling), "_bytes": 5000, "_pastas": 0, "_desenho": "orbe"}
    r["_titulo"], r["_frase"] = A.titulo_e_resumo(r, "")
    r["_tema"] = A.tema(r, r["_ling"])
    return r


class Paginas(unittest.TestCase):
    """As quatro páginas que estão no repositório."""

    def setUp(self):
        self.t = {i: (RAIZ / d.pagina).read_text(encoding="utf-8") for i, d in i18n.IDIOMAS.items()}

    def iguais(self, tira):
        vistos = {i: tira(t) for i, t in self.t.items()}
        self.assertTrue(vistos["pt-BR"])
        for i, v in vistos.items():
            self.assertEqual(v, vistos["pt-BR"], i)

    def test_mesmos_projetos_links_tecnologias_lua_e_dado(self):
        self.iguais(lambda t: re.findall(r'href="([^"]+)"|\]\(([^)]+)\)', t))  # projetos, ordem, contato, placas e oficina
        self.iguais(lambda t: re.findall(r"<sub>(?:&nbsp;)?([^·<]+?)(?: ·[^<]*)?</sub><br>", t))
        self.iguais(lambda t: re.findall(r"rabiscos/((?!idioma-|linguagens)[\w-]+\.svg)", t))  # desenhos, estante, fase da lua e d20
        self.iguais(lambda t: re.findall(r"\d+", re.search(r'linguagens[\w-]*\.svg" alt="([^"]+)"', t)[1]))
        self.iguais(lambda t: [t.count(x) for x in ("<details>", "</details>", "<summary>", "</summary>", "<picture>", "</picture>", "\n### ")])

    def test_todo_caminho_leva_a_um_arquivo(self):
        for i, t in self.t.items():
            caminhos = re.findall(r'(?:src|srcset)="([^"]+)"', t)
            self.assertGreater(len(caminhos), 60)
            for c in caminhos:
                self.assertTrue(((RAIZ / i18n.IDIOMAS[i].pagina).parent / c).resolve().is_file(), (i, c))

    def test_seletor(self):
        for i, t in self.t.items():
            topo = t[:t.index("# Diego Ribeiro")]
            self.assertEqual(re.findall(r'<a href="([^"]+)"', topo), [d.url for d in i18n.IDIOMAS.values()])
            self.assertEqual(re.findall(r'<img src="[./]*rabiscos/idioma-(\w+)-ativo', topo), [i18n.IDIOMAS[i].curto])
            for d in i18n.IDIOMAS.values():
                self.assertIn(d.nome, topo)
                self.assertTrue(d.url.endswith("/blob/main/" + d.pagina) or d.pagina == "README.md")

    def test_nada_de_chave_nem_de_portugues_esquecido(self):
        pt = i18n.textos("pt-BR")
        for i, t in self.t.items():
            self.assertNotRegex(t, r"\{\{|\{\w+\}")
            for chave in [c for c in pt if c.count(".") > 1 or c.startswith(("perfil.", "secoes."))]:
                self.assertNotIn(chave, t)
            if i != "pt-BR":
                for c in ("perfil.frase", "perfil.trabalho", "secoes.oficina", "estante.texto", "grafico.texto"):
                    self.assertNotIn(pt[c], t)


class Textos(unittest.TestCase):
    def test_revisados_completos_e_em_dia(self):
        self.assertEqual(i18n.confere(), [])

    def test_toda_combinacao_de_lua_e_dado_sai_em_todo_idioma(self):
        for i in i18n.IDIOMAS:
            for n in range(1, 21):
                for fase in A.FASES:
                    for sexta in (False, True):
                        self.assertNotRegex(A.deploy((fase, sexta, n), i), r"[{}]|None")

    def test_idioma_da_descricao(self):
        for t, i in ((DESCRICAO, "pt-BR"), ("Painel React", "pt-BR"), ("A small tool to rename files", "en"), ("Herramienta para los archivos del proyecto", "es"),
                     ("一个小工具", "zh-CN")):
            self.assertEqual(i18n.detecta(t), i, t)


class Desenhos(unittest.TestCase):
    def test_svgs_inteiros_e_leves(self):
        for p in (RAIZ / "rabiscos").glob("*.svg"):
            ElementTree.parse(p)
        for p in (RAIZ / "rabiscos").glob("idioma-*.svg"):
            self.assertLess(p.stat().st_size, 8000, p.name)
            self.assertNotIn("<text", p.read_text(encoding="utf-8"))  # contorno: nenhuma letra depende de fonte
        self.assertEqual(len(list((RAIZ / "rabiscos").glob("idioma-*.svg"))), 4 * len(i18n.IDIOMAS))

    def test_ha_contorno_para_cada_ideograma(self):
        letras = json.loads((RAIZ / "oficina/fonte/letreiro.json").read_text(encoding="utf-8"))
        for i, d in i18n.IDIOMAS.items():
            legenda = "".join(i18n.texto(f"grafico.{k}", i) for k in ("projetos", "exercicios"))
            for c in d.nome + "".join(c for c in legenda if c >= "\u2e80"):
                self.assertTrue(letras[c][1], c)


class Isolado(unittest.TestCase):
    """Com uma cópia de traducoes/ em pasta temporária, para poder estragar à vontade."""

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.d = Path(d.name)
        shutil.copytree(i18n.PASTA, self.d / "traducoes")
        self.escreve("automaticas.json", {})
        for alvo, attr, valor in ((A, "RAIZ", self.d), (i18n, "PASTA", self.d / "traducoes"), (A, "desenha", mock.Mock(return_value=True))):
            p = mock.patch.object(alvo, attr, valor)
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(i18n.esquece)
        i18n.esquece()

    def escreve(self, nome, dados):
        i18n.grava_json(nome, dados)
        i18n.esquece()

    def le(self, nome):
        return json.loads((self.d / "traducoes" / nome).read_text(encoding="utf-8"))

    def pagina(self, idioma):
        return (self.d / i18n.IDIOMAS[idioma].pagina).read_text(encoding="utf-8")

    def roda(self, *repos):
        """Uma execução do atualiza.py com estes projetos. Devolve o que ficou pendente dos que não estão no curadoria.py."""
        i18n.esquece()
        with mock.patch.object(A, "coleta", return_value=[repo(n) for n in DESTAQUES] + list(repos)) as c, contextlib.redirect_stderr(io.StringIO()):
            A.main()
        self.assertEqual(c.call_count, 1)  # uma coleta para os quatro idiomas
        return [(p["projeto"], p["idioma"], p["motivo"]) for p in self.le("pendentes.json") if "projeto" in p]

    def traduz(self, passa=lambda t, par, pasta: t.replace("Controle", "[" + par[1] + "]") + "库存" * (par[1] == "zh-CN")):
        i18n.esquece()
        with mock.patch.object(T, "passa", side_effect=passa) as m, contextlib.redirect_stderr(io.StringIO()):
            T.main([])
        return m.call_count

    def test_projeto_novo_e_traduzido_uma_vez_so(self):
        self.assertEqual(self.roda(repo("novo", DESCRICAO)), [("novo", i, "traduzir") for i in ("en", "es", "zh-CN")])
        self.assertIn(DESCRICAO, self.pagina("en"))  # enquanto não há tradução, o original
        self.assertEqual(self.traduz(), 4)  # direto para en e es; zh-CN passa pelo inglês
        self.assertEqual(self.roda(repo("novo", DESCRICAO)), [])
        self.assertIn("[en] de estoque", self.pagina("en"))
        self.assertIn(DESCRICAO, self.pagina("pt-BR"))
        self.assertEqual(self.traduz(), 0)

    def test_descricao_alterada_so_refaz_a_dela(self):
        self.roda(repo("a", DESCRICAO), repo("b", "Controle de gastos da casa em PHP."))
        self.traduz()
        b = self.le("automaticas.json")["b"]
        nova = "Controle de estoque e de vendas para uma cooperativa, feito em React e PHP."
        self.assertEqual({p[0] for p in self.roda(repo("a", nova), repo("b", "Controle de gastos da casa em PHP."))}, {"a"})
        self.assertIn(nova, self.pagina("es"))  # a antiga diria outra coisa
        self.traduz()
        self.assertEqual(self.le("automaticas.json")["b"], b)
        self.roda(repo("a", nova))
        self.assertIn("[es] de estoque e de vendas", self.pagina("es"))

    def test_so_a_pontuacao_mudou_a_anterior_serve(self):
        self.roda(repo("a", DESCRICAO))
        self.traduz()
        self.roda(repo("a", DESCRICAO.rstrip(".")))
        self.assertIn("[en] de estoque", self.pagina("en"))

    def test_descricao_em_ingles_vai_para_o_portugues_e_nao_para_o_ingles(self):
        pend = self.roda(repo("novo", "A small tool to rename files in bulk."))
        self.assertEqual({i for _, i, _ in pend}, {"pt-BR", "es", "zh-CN"})

    def test_renomeado_continua_traduzido(self):
        self.roda(repo("velho", DESCRICAO))
        self.traduz()
        self.assertEqual(self.roda(repo("nome-novo", DESCRICAO)), [])

    def test_falha_do_tradutor_nao_apaga_nem_interrompe(self):
        self.roda(repo("a", DESCRICAO))
        self.traduz()
        antes = self.le("automaticas.json")
        nova = "Controle de gado em PHP."
        for erro in (OSError("sem modelo"), ImportError("ctranslate2"), RuntimeError("memória")):
            self.roda(repo("a", nova))
            self.traduz(mock.Mock(side_effect=erro))
            self.assertEqual(self.le("automaticas.json"), antes)
        self.assertEqual(len(self.roda(repo("a", nova))), 3)  # continua na fila

    def test_resposta_ruim_e_recusada_e_nao_se_insiste(self):
        self.roda(repo("a", DESCRICAO))
        self.traduz(lambda t, par, pasta: t.replace("React", "reaction"))
        self.assertEqual({m for *_, m in self.roda(repo("a", DESCRICAO))}, {"recusada"})
        self.assertEqual(self.traduz(), 0)
        self.assertIn(DESCRICAO, self.pagina("en"))

    def test_revisada_vale_mais_e_nunca_e_sobrescrita(self):
        self.roda(repo("a", DESCRICAO))
        self.traduz()
        en = self.le("en.json")
        en["projetos"]["a"] = {"frase": "Stock control, by hand."}
        self.escreve("en.json", en)
        self.assertEqual(self.roda(repo("a", DESCRICAO)), [("a", "en", "revisar")])  # escrita à mão, ainda sem o "revisado"
        i18n.revisado("en", "projetos.a.frase")
        self.roda(repo("a", DESCRICAO))
        self.assertIn("Stock control, by hand.", self.pagina("en"))
        pend = self.roda(repo("a", "Controle de tudo em PHP."))
        self.assertIn(("a", "en", "revisar"), pend)
        self.traduz()
        self.assertEqual(self.le("en.json"), en)

    def test_texto_fixo_que_mudou_e_apontado_e_nao_vai_para_o_tradutor(self):
        pt = self.le("pt-BR.json")
        pt["perfil"]["frase"] = "Outra frase."
        self.escreve("pt-BR.json", pt)
        self.roda()
        self.assertEqual({(p["idioma"], p["chave"], p["motivo"]) for p in self.le("pendentes.json")}, {(i, "perfil.frase", "revisar") for i in ("en", "es", "zh-CN")})
        self.assertEqual(T.a_fazer(), [])
        self.assertIn("Country by nature", self.pagina("en"))

    def test_arquivo_incompleto_ou_estragado_so_afeta_o_seu_idioma(self):
        self.roda()
        en = self.le("en.json")
        del en["secoes"]["estante"]
        self.escreve("en.json", en)
        self.roda()
        self.assertIn("### Minha estante", self.pagina("en"))
        (self.d / "traducoes/en.json").write_text('{"perfil": ', encoding="utf-8")
        antes = self.pagina("en")
        self.roda(repo("novo", DESCRICAO))
        self.assertEqual(self.pagina("en"), antes)
        self.assertIn(DESCRICAO, self.pagina("es"))

    def test_cache_estragado_nao_e_sobrescrito(self):
        self.roda(repo("a", DESCRICAO))
        p = self.d / "traducoes/automaticas.json"
        p.write_text("{quebrado", encoding="utf-8")
        self.roda(repo("a", DESCRICAO))
        with self.assertRaises(ValueError):
            self.traduz()
        self.assertEqual(p.read_text(encoding="utf-8"), "{quebrado")

    def test_sem_api_nada_se_perde_e_pagina_vazia_nao_nasce(self):
        with mock.patch.object(A, "coleta", side_effect=OSError("limite")), contextlib.redirect_stderr(io.StringIO()):
            A.main()
            self.assertFalse((self.d / "README.md").exists())
            self.roda(repo("a", DESCRICAO))
            antes = {i: A.bloco(self.pagina(i), "projetos") for i in i18n.IDIOMAS}
            A.main()
        self.assertEqual({i: A.bloco(self.pagina(i), "projetos") for i in i18n.IDIOMAS}, antes)

    def test_segunda_execucao_nao_encosta_em_nada(self):
        self.roda(repo("a", DESCRICAO))
        with mock.patch.object(Path, "write_text", side_effect=AssertionError("gravou")):
            self.roda(repo("a", DESCRICAO))

    def test_html_e_markdown_da_descricao_chegam_inofensivos(self):
        self.roda(repo("a", "Usa <script>x</script> & {chaves} para o projeto"))
        for i in i18n.IDIOMAS:
            self.assertNotIn("<script", self.pagina(i))
            self.assertIn("{chaves}", self.pagina(i))


class Tradutor(unittest.TestCase):
    def test_recusa_o_que_estragou(self):
        for original, saida, para in (("Painel em React.", "Panel de reacción.", "es"), ("API em PHP.", "接口。", "zh-CN"), ("Compara 3 modelos.", "Compares models.", "en"),
                                      ("Um projeto novo.", "Um projeto novo.", "en"), ("Um projeto novo.", "A new project.", "zh-CN"), ("Um projeto.", "the the the the", "en")):
            with self.assertRaises(T.Recusada, msg=saida):
                T.confere(original, saida, para)
        T.confere("Erro de 4,2% com IA em React.", "4.2% error with AI in React.", "en")

    def test_rotas(self):
        self.assertEqual(T.rota("pt-BR", "es"), [("pt-BR", "es")])
        self.assertEqual(T.rota("pt-BR", "zh-CN"), [("pt-BR", "en"), ("en", "zh-CN")])
        self.assertIsNone(T.rota("zh-CN", "en"))

    def test_pontuacao_chinesa(self):
        self.assertEqual(T.pontua_chines("一个工具, 用Go写成. 准确率4.2%"), "一个工具，用Go写成。准确率4.2%")

    def test_pacote_trocado_nao_e_aberto(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(T, "urlopen", return_value=io.BytesIO(b"outra coisa")):
            with self.assertRaises(OSError):
                T.baixa("en_es-1_0", "0" * 64, Path(d))
            self.assertEqual(list(Path(d).rglob("*.*")), [])


if __name__ == "__main__":
    unittest.main()

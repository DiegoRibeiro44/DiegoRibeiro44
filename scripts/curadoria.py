"""As escolhas editoriais do perfil. O resto (quais projetos existem, linguagens, desenhos novos) o atualiza.py descobre sozinho.

DESTAQUES: os projetos que abrem a página, nesta ordem.
PROJETOS: um item por repositório, e todo campo é opcional.
    desenho      nome em oficina/desenhos.py (sem ele, sai um do sorteio)
    titulo       no lugar do título do README do projeto
    frase        no lugar da descrição do GitHub e do resumo do README
    detalhe      segunda parte do texto, só aparece nos destaques
    tecnologias  no lugar das linguagens que a API informa
    nota         aviso curto ao lado das tecnologias
    tema         um dos TEMAS do atualiza.py, no lugar da classificação automática
    idioma       em que idioma está a descrição no GitHub ("pt-BR", "en"), quando a detecção errar

A ordem de PROJETOS é a ordem dentro de cada tema. Repositório novo entra depois destes, sem precisar estar aqui.
Os textos são texto puro: o que parecer HTML é escapado. São sempre em português; as traduções ficam em traducoes/.
"""

DESTAQUES = ["Zeeway", "brazilian-ecommerce-data-mining", "cifar10-cnn-classifier"]

PROJETOS = {
    "Zeeway": {
        "desenho": "podio",
        "titulo": "Painel de Demandas",
        "frase": "O que a equipe de produto deve fazer primeiro? Cada pedido recebe notas de impacto e urgência, e a lista se "
                 "ordena pela prioridade, com filtros, status e resumo.",
        "detalhe": "A prioridade não fica gravada: a API calcula e ordena no SQL, então mudar a fórmula não exige migrar "
                   "dados. Com testes e Docker Compose; nasceu de um desafio técnico.",
        "tecnologias": ["Python", "FastAPI", "TypeScript", "Next.js", "Docker"],
    },
    "brazilian-ecommerce-data-mining": {
        "desenho": "caixa",
        "frase": "Oito tabelas reais de um marketplace viram uma base só. Dela saem os produtos comprados juntos, o sentimento "
                 "das avaliações e uma estimativa de frete.",
        "detalhe": "Cada modelo é comparado com um palpite ingênuo. No conjunto de teste, o classificador de sentimento chega a "
                   "0,900 de macro F1; responder sempre a classe mais comum daria 0,415.",
        "tecnologias": ["Python", "pandas", "scikit-learn", "mlxtend"],
    },
    "cifar10-cnn-classifier": {
        "desenho": "navio",
        "frase": "Avião, sapo ou caminhão? Uma rede neural convolucional aprende a separar dez classes de imagens de 32×32 pixels.",
        "detalhe": "Depois de 50 épocas em CPU, acertou 85,6% das 10 mil imagens de teste. No treino foram 94,8%: há algum "
                   "sobreajuste, e ele está documentado. Projeto de estudo.",
        "tecnologias": ["Python", "TensorFlow", "Keras"],
    },
    "ticketflow": {
        "desenho": "bilhete",
        "frase": "Vai ser um sistema de chamados organizado por departamentos. Por enquanto existem login, perfil e os testes "
                 "dos dois; os chamados ainda não.",
        "tecnologias": ["PHP", "Laravel", "React"],
        "nota": "em construção",
    },
    "enade-engenharia-florestal-report-dashboard": {
        "desenho": "arvore",
        "titulo": "ENADE Engenharia Florestal",
        "frase": "Como foram os estudantes de Engenharia Florestal no ENADE 2017? Os microdados do INEP viram um relatório e um "
                 "dashboard interativo, com recortes por turno, raça e região.",
    },
    "rio-hospedagem-custo-beneficio": {
        "desenho": "bondinho",
        "frase": "Qual bairro do Rio entrega mais hospedagem pelo preço? Um score cruza nota e preço dos anúncios, e só concorre "
                 "bairro com pelo menos 30 deles.",
    },
    "digits-knn-classifier": {
        "desenho": "pixels",
        "frase": "Oito classificadores diante dos mesmos dígitos manuscritos. O k-NN do título acertou 98,6% do teste e perdeu "
                 "para um SVC, com 99,4%. São números otimistas: os parâmetros foram comparados nesse mesmo teste.",
    },
    "sp500-stock-returns-analysis": {
        "desenho": "montanhas",
        "frase": "Os retornos diários de uma ação seguem a curva normal? O script baixa a série histórica, aplica dois testes de "
                 "normalidade e escreve o relatório.",
    },
    "polynomial-regression-bias-variance": {
        "desenho": "lagartixa",
        "frase": "Um seno com ruído e polinômios cada vez maiores. O erro de teste é menor no grau 3 e explode no 8; Ridge e "
                 "Lasso seguram o estrago.",
    },
    "iris-model-comparison-final-project": {
        "desenho": "iris",
        "frase": "Quatro modelos clássicos acertaram as 45 flores do teste; a rede neural foi a que oscilou. Trabalho de curso em "
                 "grupo, com cinco autores.",
    },
    "estudos-r": {
        "desenho": "livros",
        "frase": "Exercícios que vão do primeiro vetor à regressão múltipla, com simulações de intervalo de confiança no caminho.",
    },
    "estudos-python-ml": {
        "desenho": "cobra",
        "frase": "Exercícios com as flores do Iris, os preços de casas de Boston e um primeiro contato com o PySpark.",
    },
    "hardwork-routine-simulator": {
        "desenho": "caneca",
        "frase": "Uma madrugada de trabalho simulada no terminal, com procrastinação e café em laço de repetição. Não resolve "
                 "nada, mas roda sem dependências.",
        "tema": "Por diversão",
    },
}

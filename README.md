Sistema Fuzzy - Churrasqueira
==============================

O projeto calcula o tempo necessario para grelhar uma carne ao ponto usando logica fuzzy.
As entradas sao a temperatura da grelha e a espessura do corte.
A saida e o tempo em minutos que a carne deve ficar na churrasqueira.


O que e logica fuzzy
---------------------

Logica fuzzy trabalha com graus de verdade ao inves de verdadeiro/falso.
Um valor de temperatura como 170 graus C nao e simplesmente "ideal" ou "baixa".
Ele pertence parcialmente a cada conjunto, e o sistema pondera isso nas regras.

Isso aproxima o raciocinio de como um churrasqueiro experiente pensa:
"esta quente, mas nao esta no ponto ideal ainda."


Variaveis do sistema
---------------------

Temperatura da grelha (0 a 400 graus C)
  - Baixa:   0 a 160 graus
  - Ideal:   150 a 250 graus (pico em 200)
  - Extrema: 230 a 400 graus

Espessura da carne (0 a 10 cm)
  - Fina:   0 a 3 cm
  - Media:  2 a 6 cm
  - Grossa: 5 a 10 cm

Tempo de grelha - saida (0 a 30 minutos)
  - Pouco: 0 a 9 min
  - Medio: 7 a 19 min
  - Longo: 16 a 30 min


Regras
-------

SE temperatura e baixa                         ENTAO tempo e longo
SE temperatura e ideal  E espessura e fina     ENTAO tempo e pouco
SE temperatura e ideal  E espessura e media    ENTAO tempo e medio
SE temperatura e ideal  E espessura e grossa   ENTAO tempo e longo
SE temperatura e extrema E espessura e fina    ENTAO tempo e pouco
SE temperatura e extrema E espessura e media   ENTAO tempo e medio
SE temperatura e extrema E espessura e grossa  ENTAO tempo e medio

A logica segue fisica termica basica: fogo fraco demora mais independente do corte.
Corte grosso com fogo ideal precisa de mais tempo para chegar ao ponto por dentro.
Fogo extremo com corte grosso tambem precisa de tempo medio porque a grelha sobe.


Estrutura do projeto
---------------------

churras_fuzzy.py   motor fuzzy em Python orientado a objetos
index.html         interface web com calculo e graficos no navegador
style.css          estilo da pagina
README.md          explicação sobre o projeto


Como rodar o Python
--------------------

Instalar dependencias (somente numpy e matplotlib, sem scikit-fuzzy):

    pip install numpy matplotlib

Rodar:

    python churras_fuzzy.py

Caso o professor queira testar, pode alterar os valores de teste, edite as duas linhas no final do arquivo:

    temperatura = 200   # graus C
    espessura   = 4     # cm

O script imprime o resultado no terminal e abre uma janela com tres graficos:
um para cada variavel linguistica, com a linha vertical indicando o valor de entrada
e, no grafico de tempo, a area agregada e o centroide resultante.
Fiz eles usando a bliblioteca matplotlib


Como rodar o HTML
------------------

Abra o arquivo index.html direto no navegador.
Nao precisa de servidor. Nao precisa de Python instalado.

Informe a temperatura da grelha e a espessura da carne e clique em Calcular.
Os graficos aparecem logo abaixo com as funcoes de pertinencia de cada variavel.


Estrutura do codigo Python
---------------------------

FuzzyMF
  Funcoes estaticas de pertinencia: trimf, trapmf e suas versoes em array.

Temperatura / Espessura / Tempo
  Cada variavel linguistica e uma classe com seus conjuntos definidos.
  Os metodos _arr retornam arrays numpy para plotagem.

SistemaChurras
  Motor de inferencia Mamdani.
  calcular() fuzzifica as entradas, aplica as regras, agrega e defuzzifica por centroide.
  status() retorna o texto de orientacao com base no resultado.

Visualizador
  Plota os tres graficos usando matplotlib.
  Salva automaticamente como grafico_fuzzy.png na mesma pasta.


Desenvolvimento
----------------

O sistema foi construido sem scikit-fuzzy para garantir compatibilidade com
Python 3.12 em diante, onde a biblioteca ainda apresenta falhas de importacao.

A inferencia e Mamdani com operador AND por minimo e agregacao por maximo.
A defuzzificacao usa o metodo do centroide (centro de gravidade da area agregada).

A pagina HTML reimplementa a mesma logica em JavaScript puro, sem dependencias
de servidor, para permitir uso direto no navegador em qualquer sistema operacional.

Toda vez que o sistema py roda, ele gera um png contendo a imagem do grafico, todos eles ficam salvos na página do projeto

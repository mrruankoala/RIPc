# RIP Current Monitor

Ferramenta experimental em Python para análise visual de vídeos de ambientes aquáticos, com foco na identificação de padrões de movimentação da água que possam estar associados a correntes de retorno (*rip currents*).

O projeto processa vídeos, gera representações visuais da atividade observada e permite delimitar manualmente uma região de interesse (ROI) para uma análise mais direcionada.

> **Aviso importante:** o RIP Current Monitor é um projeto experimental e de pesquisa. Seus resultados não foram apresentados como validados por estudos de campo ou por especialistas em segurança aquática. As métricas e classificações geradas não devem ser usadas para declarar uma praia segura, substituir sinalização, salva-vidas ou avaliação profissional, nem orientar decisões de entrada no mar.

## Funcionalidades observadas

- Leitura de vídeos nos formatos `.mp4`, `.mov` e `.avi`.
- Interface de terminal com tabelas, painéis e barras de progresso usando [Rich](https://github.com/Textualize/rich).
- Modo de calibração para ajustar parâmetros de sensibilidade e aprendizado.
- Geração de uma **assinatura visual** para apoiar a inspeção de padrões na imagem.
- Seleção manual de uma região de interesse (ROI).
- Geração de heatmap direcionado à ROI.
- Extração de métricas como percentual de área ativa e coordenadas de pontos de interesse.
- Registro de experimentos em JSON e organização dos resultados por execução.

## Como funciona

O fluxo principal de análise implementado no projeto é:

1. O programa procura vídeos em `data/input/`.
2. O usuário seleciona um vídeo.
3. Pode executar o modo de calibração ou iniciar a análise completa.
4. Na análise completa, o sistema gera uma assinatura visual.
5. O usuário seleciona manualmente a região que deseja investigar.
6. O sistema calcula um heatmap para a região selecionada.
7. As métricas e referências aos resultados são registradas no log mestre.

## Tecnologias

O código versionado utiliza Python e bibliotecas voltadas a processamento de imagem, análise numérica e interface de terminal, incluindo:

- [OpenCV](https://opencv.org/) — leitura e processamento de vídeo/imagens.
- [NumPy](https://numpy.org/) — operações numéricas e manipulação de arrays.
- [Matplotlib](https://matplotlib.org/) — visualização de resultados e calibração.
- [tqdm](https://tqdm.github.io/) — barras de progresso.
- [Rich](https://github.com/Textualize/rich) — interface formatada no terminal.

## Requisitos

- Python 3.
- Dependências Python listadas acima.
- Ambiente com suporte a janelas gráficas para as etapas interativas de visualização e seleção de ROI.
- Vídeos de entrada compatíveis com OpenCV.

## Instalação

Clone o repositório:

```bash
git clone https://github.com/mrruankoala/RIPc.git
cd RIPc
```

Crie e ative um ambiente virtual:

```bash
python -m venv .venv
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

Instale as dependências identificadas no código:

```bash
python -m pip install opencv-python numpy matplotlib tqdm rich
```

## Organização dos dados

O programa utiliza os diretórios abaixo:

```text
data/
├── input/       # vídeos que serão analisados
├── output/      # resultados organizados por experimento
└── log_mestre.json
```

Coloque os vídeos em `data/input/`. Os diretórios de entrada e saída são ignorados pelo Git para evitar versionar vídeos e resultados pesados.

Os resultados de cada execução são organizados em pastas de experimento, e o histórico é mantido em `data/log_mestre.json`.

## Execução

O repositório ainda não possui instruções de execução consolidadas neste README. Consulte o script principal presente no código para identificar o ponto de entrada da versão atual e execute-o a partir da raiz do projeto, com o ambiente virtual ativado.

## Limitações atuais

- A seleção da ROI depende de intervenção manual.
- Os parâmetros de análise podem exigir calibração para diferentes vídeos, condições de iluminação, distância e características da água.
- Um heatmap representa atividade visual calculada pelo algoritmo; não comprova, isoladamente, a presença ou ausência de uma corrente de retorno.
- As classificações exibidas no terminal são heurísticas experimentais e precisam de validação antes de qualquer uso operacional.
- A qualidade dos resultados depende da qualidade, enquadramento e estabilidade dos vídeos.

## Estado do projeto

Projeto em desenvolvimento. Estrutura, parâmetros, algoritmos e fluxo de execução podem mudar.

## Autor

Desenvolvido por **Mr Koala**.

---

Se você tiver sugestões, encontrar problemas ou quiser contribuir, abra uma *issue* no repositório.

# FraudGuard Analytics

**Detecção de fraudes em cartões de crédito • Desafio DIO**  
Rodrigo Dominguez · Análise e Desenvolvimento de Sistemas · Universidade Católica de Brasília

[Notebook executado](FraudGuard.ipynb) · [Abrir no Colab](https://colab.research.google.com/github/rodrigodominguez-dev/fraudguard-analytics/blob/main/FraudGuard.ipynb) · [Métricas completas](resultados/metricas.json) · [Guia de entrevista](ENTREVISTA.md)

## Quantas compras vão para revisão?

**79 alertas em 56.746 transações** com XGBoost no limiar 0,5. Foram 72 fraudes detectadas, 7 falsos alertas e 23 fraudes perdidas. Esse corte teve o maior F1 de validação (0,8757), à frente de 0,3 no mesmo modelo (0,8571).

## Resultados no teste

A classe positiva é fraude. TP conta fraudes encontradas, FN conta as perdidas e FP representa compras legítimas sinalizadas. ROC-AUC e Average Precision (AP) avaliam o ranking completo e se repetem nos dois cortes.

| Modelo | Corte | Precisão | Recall | F1 | ROC-AUC | AP | TP | FN | FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Logística | 0,5 | 0,0499 | 0,8737 | 0,0945 | 0,9617 | 0,6765 | 83 | 12 | 1579 |
| Logística | 0,3 | 0,0254 | 0,8737 | 0,0493 | 0,9617 | 0,6765 | 83 | 12 | 3187 |
| Random Forest | 0,5 | 0,8816 | 0,7053 | 0,7836 | 0,9375 | 0,7875 | 67 | 28 | 9 |
| Random Forest | 0,3 | 0,8588 | 0,7684 | 0,8111 | 0,9375 | 0,7875 | 73 | 22 | 12 |
| XGBoost | 0,5 | 0,9114 | 0,7579 | 0,8276 | 0,9649 | 0,8102 | 72 | 23 | 7 |
| XGBoost | 0,3 | 0,8824 | 0,7895 | 0,8333 | 0,9649 | 0,8102 | 75 | 20 | 10 |

A regressão encontrou mais fraudes (83), mas gerou 1.579 falsos alertas em 0,5. Na floresta, baixar o corte recuperou seis fraudes extras por três falsos alertas adicionais. No XGBoost, a mudança recuperou três por três e elevou o F1 no teste para 0,8333. Mantive 0,5 como decisão do experimento porque usar o teste para trocar o limiar contaminaria a avaliação.

![Matrizes de confusão em dois limiares e três modelos](resultados/matrizes.png)

A referência aleatória para AP é a proporção de fraudes. A curva de precisão e recall mostra a qualidade da fila de alertas, enquanto a ROC divide os falsos positivos pelo grande número de compras normais.

![Curvas ROC e precisão-recall com as áreas e AP por modelo](resultados/curvas.png)

## Dados e método

O pandas leu 284.807 transações da [base indicada pela DIO](https://storage.googleapis.com/download.tensorflow.org/data/creditcard.csv), com 492 fraudes (0,173%) e nenhum valor ausente. Aprovar tudo daria 99,83% de acurácia e perderia todas as fraudes. Após remover 1.081 duplicatas, restaram 283.726 linhas e 473 fraudes. O treino recebeu 170.235 linhas (284 fraudes), a validação 56.745 (94) e o teste 56.746 (95).

![Contagens em escala logarítmica, valores e tempo por classe no treino](resultados/exploracao.png)

1. **Separação.** Após retirar cópias exatas e verificar atributos repetidos, duas divisões estratificadas com semente 42 reservam 60% para treino, 20% para validação e 20% para teste. As distribuições de valor e tempo são exploradas no treino.
2. **Transformação.** Dentro de cada Pipeline, `np.log1p` reduz a assimetria de Amount sem perder zeros. O StandardScaler aprende os parâmetros em cada dobra de treino. A regressão se beneficia de escalas comparáveis. As árvores recebem a mesma representação por consistência.
3. **Desbalanceamento.** Regressão Logística e Random Forest usam pesos balanceados. O XGBoost testa pesos positivos 10 e 100. Validação e teste conservam a prevalência observada após deduplicação.
4. **Ajuste.** GridSearchCV maximiza recall em três dobras estratificadas no treino. A grade compara C de 0,1 e 1 na regressão, profundidade 12 ou livre na floresta e os dois pesos no boosting. Cada melhor configuração é reajustada apenas no treino.
5. **Decisão.** Entre os seis pares de modelo e limiar, vence o maior F1 na validação, com desempate por recall. Sem custo por erro definido, essa regra equilibra cobertura e qualidade dos alertas. A comparação no teste mantém a escolha congelada.

## O que pesou no alerta?

Na fraude detectada com maior escore do XGBoost (0,99982), V14 (+5,33), V12 (+1,98) e V10 (+1,14) elevaram a saída em log-odds. V14 também liderou na floresta (+0,139 em probabilidade), enquanto V10 liderou na regressão (+17,11 em log-odds). O caso é extremo. O painel superior resume outra amostra aleatória de 300 transações. Os componentes de PCA anonimizados não identificam comportamentos específicos nem demonstram causalidade.

![Importância média por SHAP em 300 transações e explicação do mesmo alerta nos três modelos](resultados/shap.png)

## O que acrescentei ao roteiro da aula

Além da comparação pedida, separei a validação do teste, passei os três modelos pelo mesmo fluxo, medi AP e contabilizei o custo operacional em alertas adicionais. O código confere se as contribuições SHAP reconstroem os escores do caso e valida as métricas pelas matrizes.

## Como reproduzir

No Colab, abra o link do topo em uma sessão CPU com as bibliotecas científicas instaladas e execute todas as células em ordem. Para repetir o ambiente de referência, use Python 3.11 em um ambiente virtual limpo na raiz do repositório.

```bash
python -m pip install -r requirements.txt
jupyter nbconvert --execute --inplace --ExecutePreprocessor.timeout=1200 FraudGuard.ipynb
python validar.py
```

A execução requer internet para ler a base. O notebook grava gráficos e JSON em `resultados/`. O [verificador](validar.py) testa sequência das células, saídas, imagens, decisão e métricas. Consulte as [dependências](requirements.txt) e a [execução de referência](https://github.com/rodrigodominguez-dev/fraudguard-analytics/actions/runs/48976733812).

## Limitações e próximos passos

Há poucas fraudes no teste. Algumas transações mudam sensivelmente o recall. A remoção de duplicatas pode descartar compras genuinamente idênticas. Sem identificadores, não há garantia de independência por cliente. A separação aleatória não mede degradação futura. Pesos de classe afetam a calibração. Antes de uso operacional seria preciso validar em período posterior, estimar custos e adequar a fila à capacidade de análise humana.

## Checklist DIO

- [x] Leitura direta, primeiras linhas, prevalência e exploração.
- [x] Transformações, estratificação, pesos e três classificadores.
- [x] Pipeline, busca por recall e comparação de 0,5 e 0,3.
- [x] Relatórios por classe, matrizes, ROC, PR, AP e SHAP.
- [x] Notebook público executado com saídas salvas e sem o CSV.

**Assistência de IA.** O ChatGPT (Codex) implementou o código, configurou a execução, verificou os resultados e redigiu a documentação e o guia de estudos a partir dos requisitos do autor e da DIO. As métricas foram calculadas pelo notebook no GitHub Actions.

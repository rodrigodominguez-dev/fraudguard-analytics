# Guia de entrevista · FraudGuard Analytics

## Uma apresentação de 45 segundos

“Sou estudante de Análise e Desenvolvimento de Sistemas na Universidade Católica de Brasília. Neste desafio da DIO comparei três classificadores para priorizar a revisão de transações. Separei os dados antes de ajustar as transformações, dei mais peso à fraude e medi quantas compras legítimas seriam sinalizadas. Usei SHAP para investigar um alerta. O ChatGPT auxiliou na implementação, nos testes e na documentação. O notebook guarda as saídas para que a análise possa ser conferida.”

Complete com os números da seção de resultados do README. Explique uma escolha com suas palavras e seja claro sobre quais trechos você já reproduziu sozinho.

## Como estudar no Colab

1. Faça uma cópia e execute até a seção 2. Calcule a taxa de fraude dividindo fraudes por total. Compare com a acurácia de sempre responder “normal”.
2. Na seção 3, abra a tabela de cada grade. Localize o maior recall médio e confira o parâmetro escolhido. Compare o desvio entre as dobras com a diferença de médias.
3. Pare na validação. Anote qual par vence por F1. Só então veja o teste. Se mudar a regra após ver o teste, será necessário um novo conjunto independente para avaliá-la.
4. Cubra a tabela e use uma matriz para calcular precisão, recall e F1. Confira a resposta na tabela. A linha é a classe real e a coluna é a previsão.
5. Encontre o componente que mais elevou o escore do exemplo SHAP. Procure uma contribuição negativa. O gráfico exibe só sete componentes, mas a reconstrução usa todos.

## Perguntas de um gestor técnico

**Por que a acurácia engana?** Um modelo que aprova tudo acerta as compras normais e deixa passar todas as fraudes. Recall é TP / (TP + FN). Precisão é TP / (TP + FP). F1 é 2TP / (2TP + FP + FN).

**Por que duas métricas de seleção?** Na busca interna, o requisito é recuperar fraudes. Na validação, F1 evita escolher automaticamente a opção que gera mais alertas. Se houver um limite diário de revisões, eu avaliaria precisão e recall nos primeiros K alertas.

**Como as técnicas diferem?** A regressão combina as entradas linearmente em log-odds. A floresta combina árvores treinadas em amostras aleatórias. O boosting adiciona árvores em sequência para reduzir o erro da função de perda.

**Por que aplicar log antes de padronizar?** log1p aceita zero e comprime valores extremos. O scaler centraliza e ajusta a escala, o que ajuda a regressão regularizada. Árvores em geral dispensam essa etapa.

**Onde poderia ocorrer vazamento?** Ajustar o scaler antes da validação cruzada exporia a média das linhas de avaliação. O pipeline aprende essas estatísticas em cada dobra. Remover duplicatas exatas reduz repetição, mas sem ID não dá para garantir separação por cliente.

**Por que as duas linhas têm a mesma AP?** O corte altera apenas os rótulos binários. A ordenação por escore permanece igual. A ROC mede a relação entre cobertura e taxa de falsos positivos. A PR evidencia a proporção de acertos entre alertas.

**O que significa SHAP positivo?** A variável elevou a saída em relação à referência. Na regressão e no XGBoost, converta a soma da base e de todas as contribuições com a função sigmoide. Na floresta a soma já representa a probabilidade da classe 1. Não atribua uma identidade comercial a V14 ou a qualquer componente anônimo.

**Como colocaria em produção?** Validaria em meses futuros, investigaria deriva, calibraria os escores e mediria custo de revisão e fraude perdida. Começaria em modo de observação, com revisão humana e monitoramento de falsos positivos.

## Exercício de decisão

Calcule a diferença de FP e TP ao reduzir o limiar. Se uma revisão custasse R$ 2 e uma fraude recuperada poupasse R$ 100, o saldo incremental hipotético seria 100 × ΔTP − 2 × (ΔTP + ΔFP). São hipóteses de estudo. A base não informa esses custos.

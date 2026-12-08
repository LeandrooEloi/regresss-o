# Previsão de demanda de aluguel de bicicletas

Trabalho de Ciência de Dados e Aprendizado de Máquina (regressão).

| Arquivo | O que é |
|---|---|
| `demanda_bicicletas.ipynb` | Canvas, análise, pipeline, comparação de modelos e avaliação |
| `app.py` | App Streamlit que usa o modelo |
| `modelo_bicicletas.joblib` | Pipeline treinado |
| `bicicletas.csv` | Dados limpos |

## Rodar o app
Abra o terminal nesta pasta:
```
pip install -r requirements.txt
streamlit run app.py
```

## Link do Colab
1. Abra https://colab.research.google.com e use **Arquivo > Fazer upload de notebook**.
2. Envie `demanda_bicicletas.ipynb` e use **Ambiente de execução > Executar tudo**. A busca de hiperparâmetros pode levar vários minutos.
3. Em **Compartilhar**, libere "qualquer pessoa com o link" como leitor e copie o link.

Os números podem mudar um pouco no Colab por causa das versões das bibliotecas. Confira com os slides.
O app deve usar o `modelo_bicicletas.joblib` desta pasta, compatível com o `requirements.txt`.

## Fonte dos dados
Seoul Bike Sharing Demand [Dataset]. (2020). UCI Machine Learning Repository. https://doi.org/10.24432/C5F62R (licença CC BY 4.0).

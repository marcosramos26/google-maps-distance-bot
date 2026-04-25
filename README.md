# 🤖 Bot de Roteamento Inteligente: Matriz de Distâncias (Google Maps RPA)

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Playwright](https://img.shields.io/badge/Playwright-45ba4b?style=for-the-badge&logo=Playwright&logoColor=white)
![Pandas](https://img.shields.io/badge/pandas-%23150458.svg?style=for-the-badge&logo=pandas&logoColor=white)

**Categoria:** Automação de Dados & RPA (Robotic Process Automation)  
**Status:** Completo e Operacional

---

## 🎯 O Desafio de Negócio

Em grandes redes corporativas, o deslocamento diário de colaboradores entre filiais exige um sistema de reembolso de quilometragem rigoroso. A maioria das empresas realiza esse cálculo de forma manual (buscando rota por rota) ou utilizando algoritmos de distância "em linha reta", o que gera discrepâncias financeiras.

**O objetivo deste projeto:** Criar uma matriz de distâncias de carro, exata e escalável, abrangendo todas as unidades de uma rede de lojas, garantindo precisão milimétrica com o Google Maps, mas contornando problemas comuns de faturamento e bloqueios severos das APIs do Google Cloud.

## 🛠️ A Solução (Engenharia e Arquitetura)

Para contornar bloqueios de cartão de crédito e custos escaláveis nas APIs oficiais, foi implementada uma estratégia de **RPA via Web Scraping Headless**. 

O robô simula o comportamento de um usuário humano no navegador, buscando o CEP de origem e destino na interface pública do Google Maps e processando a resposta visual do site.

### Diferenciais Técnicos

1. **Otimização de Performance em Lote:** Bloqueio nativo de carregamento de imagens, mídias e fontes na engine do Chromium. Isso acelera a renderização da página do Google Maps em quase 40%, crucial ao calcular milhares de rotas.
2. **Algoritmo de "Menor Rota":** O Google Maps, por padrão, retorna a rota mais "rápida" (menor tempo), que muitas vezes é mais longa (via avenidas expressas). Em reembolsos corporativos, a **"menor distância"** é a métrica financeira correta. O robô intercepta o DOM (Document Object Model) da página, extrai todas as opções alternativas de rotas sugeridas pela interface e filtra programaticamente a de menor distância em quilômetros.
3. **Resiliência (Failsafe):** Tratamento avançado de exceções com blocos `try/except` sobrepostos, espera condicional assíncrona da DOM e mecanismo de auto-salvamento em tempo real a cada lote de 20 iterações. Se a conexão cair, nenhum dado anterior é perdido.

## 🚀 Como Executar

### 1. Instalação de Dependências

Primeiro, instale os pacotes necessários:
```bash
pip install -r requirements.txt
```

Em seguida, instale os navegadores controlados pelo Playwright:
```bash
python -m playwright install chromium
```

### 2. Preparação dos Dados
Na pasta `data/`, você encontrará um arquivo chamado `sample_locations.xlsx`. Este arquivo contém dados genéricos para teste. 
Você pode substituí-lo pelos dados reais da sua empresa, mantendo o padrão das colunas:
- `LOJA FORMATADA`: O identificador da loja (ex: LOJA 1)
- `CEP`: O CEP limpo ou com traço para a pesquisa.

### 3. Execução
Basta executar o arquivo principal:
```bash
python main.py
```
O robô iniciará no modo invisível (headless) e você acompanhará o progresso diretamente pelo terminal. Ao final, será gerado o arquivo `output_distances.xlsx` na pasta `data/`.

---

## 📊 Impacto e ROI do Projeto
* **Autonomia Operacional:** O setor de DP/RH não precisa mais investigar manualmente no Google Maps as rotas para validar o reembolso.
* **Precisão Financeira:** Com a lógica de *Menor Rota*, a empresa evita pagar sobrevalores gerados por caminhos que priorizam velocidade mas gastam mais combustível.
* **Escalabilidade "Zero-Cost":** Eliminação completa de custos recorrentes mensais com APIs da Google, permitindo o cálculo infinito de rotas de forma gratuita.

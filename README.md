# 💧 Simulador e Auditor de Consumo de Água

> **Projeto de Extensão Universitária** > *Desenvolvido como parte do programa de Integração da Extensão ao Currículo — Bacharelado em Ciência da Computação.*

Este repositório contém um simulador web interativo projetado para auditar, calcular e visualizar o consumo hídrico residencial diário e mensal. O objetivo principal do projeto é traduzir métricas técnicas de engenharia hidráulica (como vazão por minuto e ciclos de consumo) em dados financeiros (R$) e de volume (Litros e metros cúbicos), promovendo a educação financeira e a conscientização sobre o uso da água de forma acessível para o cidadão comum.

A aplicação está publicada e pronta para uso na nuvem através do endereço web fornecido pela coordenação do projeto.

---

## 🎯 Justificativa Social e Extensão

A extensão universitária busca levar o conhecimento gerado na academia para a comunidade externa. Este programa atua diretamente na resolução de um problema comum a todas as famílias: o desperdício de recursos hídricos e o impacto financeiro nas contas domésticas devido às faixas de cobrança progressivas aplicadas pelas empresas de saneamento.

A ferramenta permite que qualquer pessoa insira os hábitos reais da sua residência para identificar quais atividades são as principais responsáveis pelos gastos no orçamento mensal, incentivando o controle financeiro e a mudança prática de comportamento no dia a dia.

---

## 🚀 Funcionalidades do Sistema

O sistema foi arquitetado utilizando os conceitos fundamentais de Engenharia de Software, implementando um ciclo completo de gerenciamento de dados operado inteiramente em memória e de forma reativa através do estado temporário do navegador:

* **Adicionar (Criação):** Interface inteligente que adapta o campo de entrada dependendo da atividade selecionada (minutos para banho e torneira ou quantidade de vezes para descarga e máquina de lavar).
* **Visualizar (Leitura):** * Painel de métricas gerais consolidadas (Litros, metros cúbicos e custo estimado em R$).
  * Gráfico de barras horizontal interativo com rótulos descritivos atualizados em tempo real.
  * **Painel de Uso por Mês** com o resumo analítico individual e detalhado de cada hábito cadastrado.
* **Editar (Atualização):** Aba dedicada para alteração rápida do tempo de uso ou da frequência mensal de uma atividade previamente inserida na sessão atual.
* **Remover (Exclusão):** Eliminação individual de hábitos diretamente através do painel de controle principal ou reinicialização total do estado da aplicação.
* **📥 Exportação de Relatório (PDF):** Geração e download imediato de um relatório em formato PDF formatado, contendo o resumo do consumo, a tabela analítica e o gráfico estatístico embutido eletronicamente para fins de comprovação física ou arquivamento.

---

## 🛠️ Tecnologias Utilizadas

* **Python 3.10+** (Linguagem base do projeto)
* **Streamlit** (Ferramenta para construção de interfaces web reativas e gerenciamento de estado interno)
* **Pandas** (Estruturação, modelagem matemática e manipulação de dados)
* **Matplotlib e Seaborn** (Geração de gráficos estatísticos e visualização analítica)
* **ReportLab** (Mecanismo de compilação programática e renderização de documentos PDF dinâmicos)

---

## 📋 Estrutura da Base de Cálculo (Vazões Padrão)

O motor de cálculo do programa utiliza coeficientes de vazão média referenciados por órgãos de saneamento e de metrologia nacionais (Inmetro e Sabesp):
* **Banho de Chuveiro ou Ducha:** cerca de 15.0 Litros por minuto.
* **Torneira da Pia (Cozinha ou Banheiro):** cerca de 9.0 Litros por minuto.
* **Descarga de Banheiro:** cerca de 6.0 Litros por acionamento fixo.
* **Uso de Mangueira (Rega ou Lavagem):** cerca de 18.0 Litros por minuto.
* **Máquina de Lavar Roupa (Ciclo):** cerca de 120.0 Litros por ciclo completo de lavagem.

---

## 👥 Autor

* **Thyago Monnerat** - *Desenvolvedor Principal e Acadêmico de Ciência da Computação*
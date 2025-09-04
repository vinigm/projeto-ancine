# 📊 Projeto ANCINE - Análise CRISP-DM para Investimento Cinematográfico
## 🎬 Estratégia de Investimento de R$ 200 Milhões em Cinema Brasileiro

Este projeto aplica a metodologia **CRISP-DM** aos dados de bilheteria da ANCINE para responder três questões fundamentais de negócio:

🎯 **O QUÊ PRODUZIR?** | **QUANDO LANÇAR?** | **ONDE DIVULGAR?**

## 📁 Estrutura dos Scripts

### 🎯 Scripts CRISP-DM (Análise Principal)

1. **`crisp_dm_corrigido.py`** - **⭐ SCRIPT PRINCIPAL**
   - Implementação completa CRISP-DM (Fases 1-2)
   - Classificação de gêneros corrigida e precisa
   - Amostragem estratificada otimizada (600k registros)
   - Resumo executivo com estratégia de investimento
   - **RESULTADO**: Recomendações baseadas em dados para R$ 200 milhões

2. **`crisp_dm_otimizado.py`** - Versão inicial com problemas
   - Primeira implementação CRISP-DM
   - Problema: 76.6% dos filmes classificados como "Outros"
   - Mantido para referência histórica

### 🔍 Scripts de Investigação

3. **`investigar_titulos.py`** - Análise de títulos populares
   - Identifica top 30 filmes por mês
   - Base para melhorar classificação de gêneros

4. **`investigar_generos.py`** - Diagnóstico de classificação
   - Revela problemas na categorização original
   - Justifica necessidade de correção

## 🚀 Como Executar

### 🏆 Execução Principal (Recomendada)
```bash
python crisp_dm_corrigido.py
```
**RESULTADO**: Análise completa CRISP-DM com estratégia de R$ 200 milhões
- ⚡ Execução rápida: ~20 segundos
- 📊 Amostra representativa: 600k registros de 2024
- 🎯 Respostas às 3 questões de negócio
- 📋 Resumo executivo completo

### 🔍 Scripts de Investigação
```bash
# Para analisar títulos populares
python investigar_titulos.py

# Para diagnóstico de gêneros
python investigar_generos.py
```

### 📈 Comparação de Versões
```bash
# Versão com problemas (referência)
python crisp_dm_otimizado.py
```

## 🎯 Principais Descobertas

### ✅ **RESPOSTAS ÀS QUESTÕES DE NEGÓCIO:**

1. **O QUÊ PRODUZIR?** → **ANIMAÇÃO** (37.2% do mercado)
2. **QUANDO LANÇAR?** → **JULHO** (período de pico)
3. **ONDE DIVULGAR?** → **SÃO PAULO** (33.1% do público)

### 📊 **CORREÇÕES IMPLEMENTADAS:**
- ❌ Classificação antiga: 76.6% "Outros"
- ✅ Classificação corrigida: 33.4% "Outros"
- 🎯 Melhoria: 43.2 pontos percentuais de precisão

# Carregue os dados
analise = AnaliseBilheteriaANCINE(caminho_dados)
analise.carregar_dados()

# Execute análises avançadas
analise_avancada = AnaliseAvancadaANCINE(analise.df)
analise_avancada.analise_sazonalidade()
analise_avancada.clustering_filmes()
```

## 📊 Dados Analisados

### Estrutura dos Dados
- **Período**: 2014-2025
- **Registros**: Milhões de sessões de cinema
- **Variáveis**: 18 colunas incluindo:
  - Data e horário da exibição
  - Títulos dos filmes (original e brasileiro)
  - Público por sessão
  - Informações da sala e exibidora
  - Localização geográfica
  - País de origem do filme
  - Tipo de áudio e legendas

### Principais Campos
- `DATA_EXIBICAO`: Data da sessão
- `TITULO_BRASIL`: Nome do filme no Brasil
- `PUBLICO`: Número de espectadores
- `RAZAO_SOCIAL_EXIBIDORA`: Nome da rede de cinema
- `UF_SALA_COMPLEXO`: Estado
- `MUNICIPIO_SALA_COMPLEXO`: Cidade
- `PAIS_OBRA`: País de origem do filme

## 📈 Análises Realizadas

### 1. Análise Temporal
- Evolução anual do público
- Sazonalidade mensal
- Padrões por dia da semana
- Análise de horários de pico
- Impacto da COVID-19 (2020-2021)

### 2. Análise de Filmes
- Top filmes por público total
- Análise por país de origem
- Filmes nacionais vs internacionais
- Distribuição por tipo de áudio/legendas

### 3. Análise de Exibidoras
- Ranking por público total
- Eficiência por sala
- Diversidade geográfica
- Concentração do mercado (Índice HHI)

### 4. Análise Geográfica
- Público por estado e região
- Top municípios
- Distribuição regional do cinema

### 5. Análise de Sessões
- Distribuição de público por sessão
- Horários de maior movimento
- Taxa de ocupação das salas

### 6. Análises Avançadas
- Clustering de filmes por performance
- Análise de correlações
- Métricas de concentração de mercado
- Padrões sazonais detalhados

## 📋 Outputs Gerados

### Visualizações
- Gráficos de evolução temporal
- Heatmaps de sazonalidade
- Rankings e comparações
- Distribuições estatísticas
- Mapas de concentração

### Relatórios CSV
- `top_filmes_bilheteria.csv`: Ranking de filmes
- `top_exibidoras_bilheteria.csv`: Ranking de exibidoras
- `publico_por_estado.csv`: Dados por estado
- `publico_por_municipio.csv`: Dados por município
- `resumo_estatistico.csv`: Métricas gerais

## 💡 Principais Insights

### Padrões Temporais
- Picos de público em dezembro (férias/lançamentos)
- Fins de semana concentram maior público
- Sessões noturnas (19h-22h) são mais populares

### Mercado
- Concentração em grandes redes exibidoras
- Domínio de filmes internacionais (especialmente americanos)
- Cinema nacional representa parcela significativa

### Geografia
- Concentração no Sudeste (SP, RJ, MG)
- Grandes centros urbanos dominam o mercado
- Diferenças regionais marcantes

### COVID-19
- Impacto severo em 2020-2021
- Recuperação gradual a partir de 2022
- Mudanças nos padrões de consumo

## 🔧 Requisitos Técnicos

### Bibliotecas Python
```bash
pip install pandas numpy matplotlib seaborn scikit-learn plotly scipy
```

### Especificações
- Python 3.7+
- RAM: Mínimo 8GB (recomendado 16GB para dados completos)
- Espaço em disco: ~5GB para dados + outputs

## 📌 Notas Importantes

1. **Performance**: Para análise completa, recomenda-se executar em partes ou usar amostragem
2. **Memória**: Dados completos podem consumir muita RAM
3. **Tempo**: Carregamento completo pode levar 30+ minutos
4. **Encoding**: Arquivos usam codificação UTF-8 para caracteres especiais

## 🎯 Casos de Uso

### Para Acadêmicos
- Análise de mercado cinematográfico
- Estudos de sazonalidade
- Impacto de eventos (pandemia)
- Padrões de consumo cultural

### Para Indústria
- Planejamento de lançamentos
- Análise de concorrência
- Otimização de programação
- Estratégias regionais

### Para Pesquisadores
- Análise de dados em grande escala
- Técnicas de visualização
- Clustering e segmentação
- Análise temporal

## 📞 Suporte

Para dúvidas ou sugestões:
- Verifique os comentários no código
- Execute primeiro a análise rápida
- Ajuste parâmetros conforme necessário

---

**Autor**: Análise de Dados - KDD  
**Data**: Setembro 2025  
**Fonte**: ANCINE - Agência Nacional do Cinema

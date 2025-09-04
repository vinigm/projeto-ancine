#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PROJETO: Estratégia de Investimento em Cinema Nacional
METODOLOGIA: CRISP-DM (Fases 1 e 2)
==================================================

FASE 1 - COMPREENSÃO DO NEGÓCIO:
Objetivo: Definir estratégia de investimento de R$ 200 milhões em filmes nacionais
para uma plataforma de streaming.

Perguntas de Negócio:
1. O quê produzir? (Análise de gêneros mais populares)
2. Quando lançar? (Análise de sazonalidade)
3. Onde divulgar? (Análise geográfica de público)

FASE 2 - COMPREENSÃO DOS DADOS:
Exploração e preparação dos dados da ANCINE 2024 para responder às perguntas de negócio.

Autor: Análise de Dados - KDD
Data: Setembro 2025
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import glob
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configuração para salvar gráficos
import matplotlib
matplotlib.use('Agg')
plt.style.use('default')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 11

class AnaliseInvestimentoCinema:
    """
    Classe para análise de investimento em cinema nacional usando CRISP-DM
    """
    
    def __init__(self):
        self.df = None
        self.df_filmes = None
        self.resultados = {}
        
    def fase1_compreensao_negocio(self):
        """
        FASE 1: COMPREENSÃO DO NEGÓCIO
        """
        print("🎬 FASE 1: COMPREENSÃO DO NEGÓCIO")
        print("="*60)
        print("📊 CONTEXTO:")
        print("   • Plataforma de streaming")
        print("   • Investimento: R$ 200 milhões")
        print("   • Foco: Filmes nacionais")
        print("   • Base de decisão: Dados ANCINE 2024")
        print()
        print("🎯 PERGUNTAS DE NEGÓCIO:")
        print("   1. O quê produzir? → Análise de gêneros populares")
        print("   2. Quando lançar? → Análise de sazonalidade")
        print("   3. Onde divulgar? → Análise geográfica")
        print()
        print("💰 MÉTRICAS DE SUCESSO:")
        print("   • Maximizar público potencial")
        print("   • Otimizar timing de lançamento")
        print("   • Focar regiões de maior impacto")
        print("="*60)
    
    def fase2_carregar_dados(self):
        """
        FASE 2: COMPREENSÃO DOS DADOS - Carregamento
        """
        print("\n🔍 FASE 2: COMPREENSÃO DOS DADOS")
        print("="*60)
        print("📁 Carregando dados da ANCINE 2024...")
        
        # Carrega todos os arquivos CSV
        arquivos_csv = glob.glob(os.path.join("dados", "*.csv"))
        print(f"   Encontrados {len(arquivos_csv)} arquivos")
        
        dataframes = []
        for i, arquivo in enumerate(arquivos_csv):
            try:
                df_temp = pd.read_csv(arquivo, sep=';', encoding='utf-8')
                dataframes.append(df_temp)
                
                if (i + 1) % 15 == 0:
                    print(f"   ✅ Processados {i + 1}/{len(arquivos_csv)} arquivos")
                    
            except Exception as e:
                print(f"   ❌ Erro ao carregar {arquivo}: {e}")
        
        # Concatena todos os DataFrames
        self.df = pd.concat(dataframes, ignore_index=True)
        print(f"✅ Dados carregados: {len(self.df):,} registros")
        
        return self.df
    
    def fase2_preparar_dados(self):
        """
        FASE 2: COMPREENSÃO DOS DADOS - Preparação e Limpeza
        """
        print("\n🔧 Preparando dados para análise de negócio...")
        
        # Converte tipos de dados
        self.df['DATA_EXIBICAO'] = pd.to_datetime(self.df['DATA_EXIBICAO'], format='%d/%m/%Y', errors='coerce')
        self.df['PUBLICO'] = pd.to_numeric(self.df['PUBLICO'], errors='coerce')
        
        # Remove registros inválidos
        self.df = self.df.dropna(subset=['DATA_EXIBICAO', 'PUBLICO'])
        
        # Cria colunas derivadas para análise de negócio
        self.df['MES_LANCAMENTO'] = self.df['DATA_EXIBICAO'].dt.month
        self.df['NACIONALIDADE'] = self.df['PAIS_OBRA'].apply(
            lambda x: 'Nacional' if x == 'BRASIL' else 'Estrangeiro'
        )
        self.df['UF_EXIBICAO'] = self.df['UF_SALA_COMPLEXO']
        
        # Mapeia gêneros (simplificado baseado nos títulos mais comuns)
        self.df['GENERO'] = self.df['TITULO_BRASIL'].apply(self._classificar_genero)
        
        print(f"✅ Dados preparados: {len(self.df):,} registros válidos")
        print(f"   📊 Colunas criadas: MES_LANCAMENTO, NACIONALIDADE, UF_EXIBICAO, GENERO")
        
        # Cria dataset agregado por filme
        self.df_filmes = self.df.groupby(['TITULO_BRASIL', 'PAIS_OBRA', 'GENERO']).agg({
            'PUBLICO': 'sum',
            'DATA_EXIBICAO': 'min',  # Data do primeiro registro (aproximação do lançamento)
            'UF_SALA_COMPLEXO': 'nunique'  # Número de estados onde foi exibido
        }).reset_index()
        
        self.df_filmes.columns = ['Titulo', 'Pais', 'Genero', 'Publico_Total', 'Data_Lancamento', 'Estados_Exibicao']
        self.df_filmes['Nacionalidade'] = self.df_filmes['Pais'].apply(
            lambda x: 'Nacional' if x == 'BRASIL' else 'Estrangeiro'
        )
        self.df_filmes['Mes_Lancamento'] = self.df_filmes['Data_Lancamento'].dt.month
        
        print(f"✅ Dataset de filmes criado: {len(self.df_filmes):,} filmes únicos")
        
        return self.df
    
    def _classificar_genero(self, titulo):
        """
        Classifica gênero baseado em palavras-chave do título
        """
        titulo = str(titulo).upper()
        
        # Animação
        if any(palavra in titulo for palavra in ['DIVERTIDA MENTE', 'MOANA', 'MALVADO FAVORITO', 'PATOS', 
                                                'KUNG FU PANDA', 'GARFIELD', 'ROBÔ SELVAGEM', 'MUFASA']):
            return 'Animação'
        
        # Ação/Aventura
        elif any(palavra in titulo for palavra in ['DEADPOOL', 'AQUAMAN', 'PLANETA DOS MACACOS', 'VENOM',
                                                  'GODZILLA', 'KONG', 'GLADIADOR', 'DUNA', 'BAD BOY']):
            return 'Ação/Aventura'
        
        # Drama
        elif any(palavra in titulo for palavra in ['ASSIM QUE ACABA', 'FORJA', 'CORINGA', 'TODOS MENOS VOCÊ']):
            return 'Drama'
        
        # Comédia
        elif any(palavra in titulo for palavra in ['COMÉDIA', 'COMEDY', 'ENGRAÇADO']):
            return 'Comédia'
        
        # Terror/Suspense
        elif any(palavra in titulo for palavra in ['TERROR', 'MEDO', 'SUSPENSE', 'HORROR']):
            return 'Terror/Suspense'
        
        # Nacional
        elif any(palavra in titulo for palavra in ['BRASIL', 'BRAZILIAN']):
            return 'Nacional'
        
        else:
            return 'Outros'
    
    def analise_pergunta1_o_que_produzir(self):
        """
        PERGUNTA 1: O QUÊ PRODUZIR?
        Análise de gêneros mais populares
        """
        print("\n" + "="*60)
        print("🎯 PERGUNTA 1: O QUÊ PRODUZIR?")
        print("="*60)
        
        # Análise por gênero - dados agregados
        generos_publico = self.df.groupby('GENERO')['PUBLICO'].agg(['sum', 'count', 'mean']).round(0)
        generos_publico.columns = ['Publico_Total', 'Sessoes', 'Publico_Medio']
        generos_publico = generos_publico.sort_values('Publico_Total', ascending=False)
        
        print("📊 RANKING DE GÊNEROS POR PÚBLICO TOTAL:")
        total_geral = generos_publico['Publico_Total'].sum()
        
        for i, (genero, row) in enumerate(generos_publico.iterrows(), 1):
            participacao = (row['Publico_Total'] / total_geral) * 100
            print(f"{i:2d}. {genero:<20} | {row['Publico_Total']:>12,} pessoas ({participacao:>5.1f}%) | {row['Sessoes']:>8,} sessões")
        
        # Análise específica de filmes nacionais por gênero
        print(f"\n🇧🇷 ANÁLISE ESPECÍFICA - FILMES NACIONAIS:")
        filmes_nacionais = self.df[self.df['NACIONALIDADE'] == 'Nacional']
        
        if len(filmes_nacionais) > 0:
            generos_nacionais = filmes_nacionais.groupby('GENERO')['PUBLICO'].agg(['sum', 'count']).round(0)
            generos_nacionais.columns = ['Publico_Total', 'Sessoes']
            generos_nacionais = generos_nacionais.sort_values('Publico_Total', ascending=False)
            
            total_nacional = generos_nacionais['Publico_Total'].sum()
            print(f"   Total de público nacional: {total_nacional:,} pessoas")
            print(f"   Participação no mercado: {(total_nacional/total_geral)*100:.1f}%")
            print()
            
            for i, (genero, row) in enumerate(generos_nacionais.head(10).iterrows(), 1):
                participacao = (row['Publico_Total'] / total_nacional) * 100
                print(f"   {i:2d}. {genero:<20} | {row['Publico_Total']:>10,} pessoas ({participacao:>5.1f}%)")
        
        # Salva resultado
        self.resultados['generos_geral'] = generos_publico
        self.resultados['generos_nacional'] = generos_nacionais if len(filmes_nacionais) > 0 else None
        
        # Visualização
        self._criar_graficos_generos(generos_publico, generos_nacionais if len(filmes_nacionais) > 0 else None)
        
        print(f"\n💡 RECOMENDAÇÃO DE INVESTIMENTO:")
        print(f"   🎯 Foco principal: {generos_publico.index[0]} (maior público)")
        if len(filmes_nacionais) > 0 and len(generos_nacionais) > 0:
            print(f"   🇧🇷 Oportunidade nacional: {generos_nacionais.index[0]}")
        print(f"   📈 Potencial de público: {generos_publico.iloc[0]['Publico_Total']:,} pessoas")
        
        return generos_publico
    
    def analise_pergunta2_quando_lancar(self):
        """
        PERGUNTA 2: QUANDO LANÇAR?
        Análise de sazonalidade
        """
        print("\n" + "="*60)
        print("🗓️ PERGUNTA 2: QUANDO LANÇAR?")
        print("="*60)
        
        # Análise mensal de público
        publico_mensal = self.df.groupby('MES_LANCAMENTO')['PUBLICO'].agg(['sum', 'count', 'mean']).round(0)
        publico_mensal.columns = ['Publico_Total', 'Sessoes', 'Publico_Medio']
        
        meses_nomes = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun',
                       'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
        
        print("📅 SAZONALIDADE DE PÚBLICO POR MÊS:")
        for mes in publico_mensal.index:
            row = publico_mensal.loc[mes]
            print(f"{meses_nomes[mes-1]:>3}: {row['Publico_Total']:>12,} pessoas | {row['Sessoes']:>8,} sessões | Média: {row['Publico_Medio']:>5.1f}")
        
        # Identifica melhores períodos
        melhor_mes = publico_mensal['Publico_Total'].idxmax()
        pior_mes = publico_mensal['Publico_Total'].idxmin()
        
        # Análise trimestral
        trimestres = {
            'Q1 (Jan-Mar)': [1, 2, 3],
            'Q2 (Abr-Jun)': [4, 5, 6],
            'Q3 (Jul-Set)': [7, 8, 9],
            'Q4 (Out-Dez)': [10, 11, 12]
        }
        
        print(f"\n📊 ANÁLISE TRIMESTRAL:")
        publico_trimestral = {}
        for nome_trimestre, meses in trimestres.items():
            publico_trim = publico_mensal.loc[publico_mensal.index.isin(meses), 'Publico_Total'].sum()
            publico_trimestral[nome_trimestre] = publico_trim
            print(f"   {nome_trimestre}: {publico_trim:>12,} pessoas")
        
        melhor_trimestre = max(publico_trimestral, key=publico_trimestral.get)
        
        # Análise específica para filmes nacionais
        print(f"\n🇧🇷 SAZONALIDADE - FILMES NACIONAIS:")
        filmes_nacionais = self.df[self.df['NACIONALIDADE'] == 'Nacional']
        
        if len(filmes_nacionais) > 0:
            publico_mensal_nacional = filmes_nacionais.groupby('MES_LANCAMENTO')['PUBLICO'].sum()
            melhor_mes_nacional = publico_mensal_nacional.idxmax()
            
            print(f"   Melhor mês para nacionais: {meses_nomes[melhor_mes_nacional-1]} ({publico_mensal_nacional.loc[melhor_mes_nacional]:,} pessoas)")
        
        # Salva resultados
        self.resultados['sazonalidade'] = publico_mensal
        self.resultados['trimestres'] = publico_trimestral
        
        # Visualização
        self._criar_graficos_sazonalidade(publico_mensal, meses_nomes)
        
        print(f"\n💡 RECOMENDAÇÃO DE TIMING:")
        print(f"   🏆 Melhor mês: {meses_nomes[melhor_mes-1]} ({publico_mensal.loc[melhor_mes, 'Publico_Total']:,} pessoas)")
        print(f"   📉 Evitar: {meses_nomes[pior_mes-1]} ({publico_mensal.loc[pior_mes, 'Publico_Total']:,} pessoas)")
        print(f"   🎯 Melhor trimestre: {melhor_trimestre}")
        print(f"   📈 Estratégia: Lançar em {meses_nomes[melhor_mes-1]} para maximizar audiência")
        
        return publico_mensal
    
    def analise_pergunta3_onde_divulgar(self):
        """
        PERGUNTA 3: ONDE DIVULGAR?
        Análise geográfica de público
        """
        print("\n" + "="*60)
        print("🗺️ PERGUNTA 3: ONDE DIVULGAR?")
        print("="*60)
        
        # Análise por estado
        publico_estado = self.df.groupby('UF_EXIBICAO')['PUBLICO'].agg(['sum', 'count', 'mean']).round(0)
        publico_estado.columns = ['Publico_Total', 'Sessoes', 'Publico_Medio']
        publico_estado = publico_estado.sort_values('Publico_Total', ascending=False)
        
        total_publico = publico_estado['Publico_Total'].sum()
        
        print("🏆 RANKING DE ESTADOS POR PÚBLICO:")
        for i, (estado, row) in enumerate(publico_estado.head(15).iterrows(), 1):
            participacao = (row['Publico_Total'] / total_publico) * 100
            print(f"{i:2d}. {estado} | {row['Publico_Total']:>12,} pessoas ({participacao:>5.1f}%) | {row['Sessoes']:>8,} sessões")
        
        # Análise regional
        regioes = {
            'Sudeste': ['SP', 'RJ', 'MG', 'ES'],
            'Sul': ['RS', 'SC', 'PR'],
            'Nordeste': ['BA', 'PE', 'CE', 'RN', 'PB', 'AL', 'SE', 'PI', 'MA'],
            'Centro-Oeste': ['GO', 'MT', 'MS', 'DF'],
            'Norte': ['AM', 'PA', 'RO', 'AC', 'RR', 'AP', 'TO']
        }
        
        print(f"\n🌎 ANÁLISE POR REGIÃO:")
        publico_regional = {}
        for regiao, estados in regioes.items():
            publico_regiao = publico_estado.loc[publico_estado.index.isin(estados), 'Publico_Total'].sum()
            publico_regional[regiao] = publico_regiao
            participacao = (publico_regiao / total_publico) * 100
            print(f"   {regiao:<15}: {publico_regiao:>12,} pessoas ({participacao:>5.1f}%)")
        
        # Concentração de mercado
        top_5_estados = publico_estado.head(5)['Publico_Total'].sum()
        concentracao_top5 = (top_5_estados / total_publico) * 100
        
        print(f"\n📊 CONCENTRAÇÃO DE MERCADO:")
        print(f"   Top 5 estados: {concentracao_top5:.1f}% do mercado total")
        print(f"   Valor absoluto: {top_5_estados:,} pessoas")
        
        # Análise de eficiência (público médio por sessão)
        print(f"\n⚡ EFICIÊNCIA POR ESTADO (Top 10 em público médio):")
        eficiencia_estado = publico_estado.sort_values('Publico_Medio', ascending=False).head(10)
        for i, (estado, row) in enumerate(eficiencia_estado.iterrows(), 1):
            print(f"   {i:2d}. {estado}: {row['Publico_Medio']:>5.1f} pessoas/sessão")
        
        # Salva resultados
        self.resultados['estados'] = publico_estado
        self.resultados['regioes'] = publico_regional
        
        # Visualização
        self._criar_graficos_geografia(publico_estado, publico_regional)
        
        print(f"\n💡 RECOMENDAÇÃO DE MARKETING:")
        print(f"   🎯 Foco primário: {publico_estado.index[0]} ({(publico_estado.iloc[0]['Publico_Total']/total_publico)*100:.1f}% do mercado)")
        print(f"   🥈 Foco secundário: {publico_estado.index[1]} ({(publico_estado.iloc[1]['Publico_Total']/total_publico)*100:.1f}% do mercado)")
        print(f"   🌎 Região prioritária: {max(publico_regional, key=publico_regional.get)}")
        print(f"   💰 Orçamento sugerido: 60% para top 5 estados, 40% para expansão")
        
        return publico_estado
    
    def analise_contexto_nacional_vs_estrangeiro(self):
        """
        ANÁLISE DE CONTEXTO: Filmes Nacionais vs Estrangeiros
        """
        print("\n" + "="*60)
        print("🇧🇷 ANÁLISE DE CONTEXTO: NACIONAL vs ESTRANGEIRO")
        print("="*60)
        
        # Comparação geral
        comparacao = self.df.groupby('NACIONALIDADE')['PUBLICO'].agg(['sum', 'count', 'mean']).round(0)
        comparacao.columns = ['Publico_Total', 'Sessoes', 'Publico_Medio']
        
        total_geral = comparacao['Publico_Total'].sum()
        
        print("📊 COMPARAÇÃO GERAL:")
        for nacionalidade, row in comparacao.iterrows():
            participacao = (row['Publico_Total'] / total_geral) * 100
            print(f"   {nacionalidade:<12}: {row['Publico_Total']:>12,} pessoas ({participacao:>5.1f}%) | {row['Sessoes']:>8,} sessões")
        
        # Análise do mercado nacional
        publico_nacional = comparacao.loc['Nacional', 'Publico_Total']
        market_share_nacional = (publico_nacional / total_geral) * 100
        
        print(f"\n🎯 OPORTUNIDADE DE MERCADO NACIONAL:")
        print(f"   Market Share Atual: {market_share_nacional:.1f}%")
        print(f"   Público Nacional 2024: {publico_nacional:,} pessoas")
        print(f"   Potencial de Crescimento: {100 - market_share_nacional:.1f}% do mercado")
        
        # Cálculo do potencial de ROI
        investimento = 200_000_000  # R$ 200 milhões
        ticket_medio_estimado = 20  # R$ 20 por ingresso (estimativa)
        
        publico_necessario_break_even = investimento / ticket_medio_estimado
        
        print(f"\n💰 ANÁLISE DE VIABILIDADE:")
        print(f"   Investimento: R$ {investimento:,}")
        print(f"   Ticket médio estimado: R$ {ticket_medio_estimado}")
        print(f"   Público necessário (break-even): {publico_necessario_break_even:,.0f} pessoas")
        print(f"   Percentual do mercado nacional: {(publico_necessario_break_even/publico_nacional)*100:.1f}%")
        
        if publico_necessario_break_even <= publico_nacional:
            print(f"   ✅ VIÁVEL: Mercado nacional tem capacidade suficiente")
        else:
            print(f"   ⚠️ DESAFIO: Necessário capturar {(publico_necessario_break_even/publico_nacional)*100:.1f}% do mercado nacional")
        
        # Salva resultado
        self.resultados['nacional_vs_estrangeiro'] = comparacao
        
        return comparacao
    
    def _criar_graficos_generos(self, generos_geral, generos_nacional=None):
        """Cria visualizações para análise de gêneros"""
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Gráfico 1: Top gêneros geral
        top_generos = generos_geral.head(8)
        top_generos['Publico_Total'].plot(kind='barh', ax=axes[0,0], color='skyblue')
        axes[0,0].set_title('Top 8 Gêneros por Público Total', fontsize=14, fontweight='bold')
        axes[0,0].set_xlabel('Público Total (milhões)')
        
        # Gráfico 2: Participação por gêneros
        generos_geral.head(6)['Publico_Total'].plot(kind='pie', ax=axes[0,1], autopct='%1.1f%%')
        axes[0,1].set_title('Participação dos Top 6 Gêneros', fontsize=14, fontweight='bold')
        axes[0,1].set_ylabel('')
        
        # Gráfico 3: Público médio por sessão
        generos_geral.head(8)['Publico_Medio'].plot(kind='bar', ax=axes[1,0], color='lightgreen')
        axes[1,0].set_title('Público Médio por Sessão - Por Gênero', fontsize=14, fontweight='bold')
        axes[1,0].set_ylabel('Público Médio')
        axes[1,0].tick_params(axis='x', rotation=45)
        
        # Gráfico 4: Filmes nacionais (se disponível)
        if generos_nacional is not None and len(generos_nacional) > 0:
            generos_nacional.head(6)['Publico_Total'].plot(kind='bar', ax=axes[1,1], color='orange')
            axes[1,1].set_title('Gêneros Populares - Filmes Nacionais', fontsize=14, fontweight='bold')
            axes[1,1].set_ylabel('Público Total')
            axes[1,1].tick_params(axis='x', rotation=45)
        else:
            axes[1,1].text(0.5, 0.5, 'Dados de filmes\nnacionais insuficientes', 
                          ha='center', va='center', transform=axes[1,1].transAxes, fontsize=12)
            axes[1,1].set_title('Filmes Nacionais por Gênero', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('analise_generos_crisp_dm.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("💾 Gráfico salvo: analise_generos_crisp_dm.png")
    
    def _criar_graficos_sazonalidade(self, publico_mensal, meses_nomes):
        """Cria visualizações para análise temporal"""
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Gráfico 1: Público por mês
        publico_mensal['Publico_Total'].plot(kind='bar', ax=axes[0,0], color='purple')
        axes[0,0].set_title('Público Total por Mês - 2024', fontsize=14, fontweight='bold')
        axes[0,0].set_ylabel('Público Total')
        axes[0,0].set_xticklabels([meses_nomes[i-1] for i in publico_mensal.index], rotation=45)
        
        # Gráfico 2: Tendência mensal
        publico_mensal['Publico_Total'].plot(kind='line', ax=axes[0,1], marker='o', color='red', linewidth=3)
        axes[0,1].set_title('Tendência Mensal de Público', fontsize=14, fontweight='bold')
        axes[0,1].set_ylabel('Público Total')
        axes[0,1].set_xticks(range(1, 13))
        axes[0,1].set_xticklabels(meses_nomes, rotation=45)
        axes[0,1].grid(True, alpha=0.3)
        
        # Gráfico 3: Número de sessões por mês
        publico_mensal['Sessoes'].plot(kind='bar', ax=axes[1,0], color='lightcoral')
        axes[1,0].set_title('Número de Sessões por Mês', fontsize=14, fontweight='bold')
        axes[1,0].set_ylabel('Número de Sessões')
        axes[1,0].set_xticklabels([meses_nomes[i-1] for i in publico_mensal.index], rotation=45)
        
        # Gráfico 4: Público médio por sessão
        publico_mensal['Publico_Medio'].plot(kind='line', ax=axes[1,1], marker='s', color='green', linewidth=2)
        axes[1,1].set_title('Público Médio por Sessão - Mensal', fontsize=14, fontweight='bold')
        axes[1,1].set_ylabel('Público Médio')
        axes[1,1].set_xticks(range(1, 13))
        axes[1,1].set_xticklabels(meses_nomes, rotation=45)
        axes[1,1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('analise_sazonalidade_crisp_dm.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("💾 Gráfico salvo: analise_sazonalidade_crisp_dm.png")
    
    def _criar_graficos_geografia(self, publico_estado, publico_regional):
        """Cria visualizações para análise geográfica"""
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Gráfico 1: Top 10 estados
        publico_estado.head(10)['Publico_Total'].plot(kind='barh', ax=axes[0,0])
        axes[0,0].set_title('Top 10 Estados por Público', fontsize=14, fontweight='bold')
        axes[0,0].set_xlabel('Público Total')
        
        # Gráfico 2: Distribuição regional
        publico_regional_series = pd.Series(publico_regional)
        publico_regional_series.plot(kind='pie', ax=axes[0,1], autopct='%1.1f%%')
        axes[0,1].set_title('Distribuição Regional de Público', fontsize=14, fontweight='bold')
        axes[0,1].set_ylabel('')
        
        # Gráfico 3: Público médio por estado (top 15)
        publico_estado.head(15)['Publico_Medio'].plot(kind='bar', ax=axes[1,0], color='lightgreen')
        axes[1,0].set_title('Público Médio por Sessão - Estados (Top 15)', fontsize=14, fontweight='bold')
        axes[1,0].set_ylabel('Público Médio')
        axes[1,0].tick_params(axis='x', rotation=45)
        
        # Gráfico 4: Concentração vs Dispersão
        estados_acumulado = publico_estado['Publico_Total'].cumsum() / publico_estado['Publico_Total'].sum() * 100
        estados_acumulado.head(15).plot(kind='line', ax=axes[1,1], marker='o', color='red')
        axes[1,1].set_title('Concentração de Mercado (% Acumulada)', fontsize=14, fontweight='bold')
        axes[1,1].set_ylabel('Participação Acumulada (%)')
        axes[1,1].set_xlabel('Ranking de Estados')
        axes[1,1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('analise_geografia_crisp_dm.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("💾 Gráfico salvo: analise_geografia_crisp_dm.png")
    
    def gerar_relatorio_executivo(self):
        """
        Gera relatório executivo com recomendações estratégicas
        """
        print("\n" + "="*60)
        print("📋 RELATÓRIO EXECUTIVO - ESTRATÉGIA DE INVESTIMENTO")
        print("="*60)
        
        # Recupera dados dos resultados
        top_genero = self.resultados['generos_geral'].index[0]
        publico_top_genero = self.resultados['generos_geral'].iloc[0]['Publico_Total']
        
        melhor_mes = self.resultados['sazonalidade']['Publico_Total'].idxmax()
        meses_nomes = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun',
                       'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
        
        top_estado = self.resultados['estados'].index[0]
        participacao_estado = (self.resultados['estados'].iloc[0]['Publico_Total'] / 
                              self.resultados['estados']['Publico_Total'].sum()) * 100
        
        top_regiao = max(self.resultados['regioes'], key=self.resultados['regioes'].get)
        
        # Análise de viabilidade
        market_share_nacional = (self.resultados['nacional_vs_estrangeiro'].loc['Nacional', 'Publico_Total'] / 
                                self.resultados['nacional_vs_estrangeiro']['Publico_Total'].sum()) * 100
        
        print("🎯 RESUMO EXECUTIVO:")
        print(f"   Investimento Total: R$ 200 milhões")
        print(f"   Market Share Nacional Atual: {market_share_nacional:.1f}%")
        print(f"   Público Total 2024: {self.resultados['nacional_vs_estrangeiro']['Publico_Total'].sum():,} pessoas")
        print()
        
        print("🏆 RECOMENDAÇÕES ESTRATÉGICAS:")
        print()
        print("1️⃣ O QUÊ PRODUZIR:")
        print(f"   • Gênero prioritário: {top_genero}")
        print(f"   • Potencial de público: {publico_top_genero:,} pessoas")
        print(f"   • Justificativa: Maior aderência do público brasileiro")
        print()
        
        print("2️⃣ QUANDO LANÇAR:")
        print(f"   • Mês ideal: {meses_nomes[melhor_mes-1]}")
        print(f"   • Público histórico: {self.resultados['sazonalidade'].loc[melhor_mes, 'Publico_Total']:,} pessoas")
        print(f"   • Estratégia: Aproveitar alta sazonalidade")
        print()
        
        print("3️⃣ ONDE DIVULGAR:")
        print(f"   • Estado prioritário: {top_estado} ({participacao_estado:.1f}% do mercado)")
        print(f"   • Região foco: {top_regiao}")
        print(f"   • Estratégia: 60% budget para top 5 estados")
        print()
        
        print("💰 DISTRIBUIÇÃO SUGERIDA DO INVESTIMENTO:")
        print("   • Produção: R$ 120 milhões (60%)")
        print("   • Marketing: R$ 60 milhões (30%)")
        print("   • Distribuição: R$ 20 milhões (10%)")
        print()
        
        print("📊 MÉTRICAS DE SUCESSO:")
        print("   • Meta de público: 10+ milhões de pessoas")
        print("   • Market share target: 15% do mercado nacional")
        print("   • ROI esperado: 3-5 anos")
        
        # Salva relatório em CSV
        relatorio_data = {
            'Métrica': [
                'Gênero Recomendado', 'Mês de Lançamento', 'Estado Prioritário',
                'Região Foco', 'Market Share Nacional Atual (%)', 'Investimento Total (R$)',
                'Meta de Público', 'Público Potencial Gênero'
            ],
            'Valor': [
                top_genero, meses_nomes[melhor_mes-1], top_estado,
                top_regiao, f"{market_share_nacional:.1f}%", "200,000,000",
                "10,000,000", f"{publico_top_genero:,}"
            ]
        }
        
        pd.DataFrame(relatorio_data).to_csv('relatorio_executivo_crisp_dm.csv', index=False, encoding='utf-8')
        print("\n💾 Relatório salvo: relatorio_executivo_crisp_dm.csv")
    
    def executar_analise_completa(self):
        """
        Executa análise completa seguindo metodologia CRISP-DM
        """
        inicio = datetime.now()
        
        # FASE 1: Compreensão do Negócio
        self.fase1_compreensao_negocio()
        
        # FASE 2: Compreensão dos Dados
        self.fase2_carregar_dados()
        self.fase2_preparar_dados()
        
        # Análises das perguntas de negócio
        self.analise_pergunta1_o_que_produzir()
        self.analise_pergunta2_quando_lancar()
        self.analise_pergunta3_onde_divulgar()
        self.analise_contexto_nacional_vs_estrangeiro()
        
        # Relatório final
        self.gerar_relatorio_executivo()
        
        fim = datetime.now()
        tempo_execucao = (fim - inicio).total_seconds()
        
        print(f"\n🎉 ANÁLISE CRISP-DM FINALIZADA!")
        print(f"⏱️ Tempo de execução: {tempo_execucao:.1f} segundos")
        print(f"📊 {len(self.df):,} registros analisados")
        print(f"📁 Arquivos gerados:")
        print("   • analise_generos_crisp_dm.png")
        print("   • analise_sazonalidade_crisp_dm.png") 
        print("   • analise_geografia_crisp_dm.png")
        print("   • relatorio_executivo_crisp_dm.csv")


def main():
    """
    Função principal para executar análise CRISP-DM
    """
    print("🎬 PROJETO: ESTRATÉGIA DE INVESTIMENTO EM CINEMA NACIONAL")
    print("📊 METODOLOGIA: CRISP-DM (Fases 1 e 2)")
    print("="*70)
    
    # Inicializa e executa análise
    analise = AnaliseInvestimentoCinema()
    analise.executar_analise_completa()


if __name__ == "__main__":
    main()

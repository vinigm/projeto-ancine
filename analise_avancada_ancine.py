#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Análises Avançadas e Visualizações Específicas - Dados ANCINE
===========================================================

Este script complementa a análise principal com visualizações avançadas
e análises estatísticas específicas dos dados de bilheteria.

Autor: Análise de Dados - KDD
Data: Setembro 2025
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from scipy import stats
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

class AnaliseAvancadaANCINE:
    def __init__(self, df):
        """
        Inicializa análises avançadas
        
        Args:
            df (DataFrame): DataFrame com os dados já carregados e processados
        """
        self.df = df
        
    def analise_sazonalidade(self):
        """Análise detalhada de sazonalidade"""
        print("\n" + "="*60)
        print("🌟 ANÁLISE DE SAZONALIDADE AVANÇADA")
        print("="*60)
        
        # Cria DataFrame mensal
        df_mensal = self.df.groupby(['ANO', 'MES']).agg({
            'PUBLICO': ['sum', 'count', 'mean'],
            'TITULO_ORIGINAL': 'nunique'
        }).round(2)
        
        df_mensal.columns = ['Publico_Total', 'Sessoes', 'Publico_Medio', 'Filmes_Unicos']
        df_mensal = df_mensal.reset_index()
        
        # Análise estatística por mês
        analise_mes = self.df.groupby('MES')['PUBLICO'].agg([
            'mean', 'median', 'std', 'min', 'max', 'count'
        ]).round(2)
        
        print("📊 Estatísticas por Mês:")
        print(analise_mes)
        
        # Teste de normalidade por mês
        print("\n🧪 Teste de Normalidade por Mês (Shapiro-Wilk p-value):")
        for mes in sorted(self.df['MES'].unique()):
            dados_mes = self.df[self.df['MES'] == mes]['PUBLICO'].dropna()
            if len(dados_mes) > 5000:  # Amostra para teste
                dados_mes = dados_mes.sample(5000)
            
            if len(dados_mes) >= 3:
                _, p_value = stats.shapiro(dados_mes)
                status = "Normal" if p_value > 0.05 else "Não-Normal"
                print(f"   Mês {mes:2d}: p = {p_value:.6f} ({status})")
        
        # Visualizações avançadas
        fig = plt.figure(figsize=(20, 15))
        
        # 1. Heatmap de público por ano e mês
        plt.subplot(3, 3, 1)
        pivot_ano_mes = self.df.groupby(['ANO', 'MES'])['PUBLICO'].sum().reset_index()
        pivot_table = pivot_ano_mes.pivot(index='ANO', columns='MES', values='PUBLICO')
        sns.heatmap(pivot_table, annot=False, cmap='YlOrRd', cbar_kws={'label': 'Público Total'})
        plt.title('Heatmap: Público por Ano e Mês')
        plt.xlabel('Mês')
        plt.ylabel('Ano')
        
        # 2. Boxplot por mês
        plt.subplot(3, 3, 2)
        meses_dados = [self.df[self.df['MES'] == mes]['PUBLICO'] for mes in range(1, 13)]
        plt.boxplot(meses_dados, labels=range(1, 13))
        plt.title('Distribuição de Público por Mês')
        plt.xlabel('Mês')
        plt.ylabel('Público')
        plt.ylim(0, 200)
        
        # 3. Tendência temporal com média móvel
        plt.subplot(3, 3, 3)
        df_temporal = self.df.groupby('DATA_EXIBICAO')['PUBLICO'].sum().reset_index()
        df_temporal['MA_30'] = df_temporal['PUBLICO'].rolling(window=30, center=True).mean()
        plt.plot(df_temporal['DATA_EXIBICAO'], df_temporal['PUBLICO'], alpha=0.3, color='lightblue')
        plt.plot(df_temporal['DATA_EXIBICAO'], df_temporal['MA_30'], color='red', linewidth=2)
        plt.title('Tendência Temporal com Média Móvel (30 dias)')
        plt.xlabel('Data')
        plt.ylabel('Público Diário')
        plt.xticks(rotation=45)
        
        # 4. Distribuição por trimestre
        plt.subplot(3, 3, 4)
        self.df['TRIMESTRE'] = ((self.df['MES'] - 1) // 3) + 1
        trimestre_publico = self.df.groupby('TRIMESTRE')['PUBLICO'].mean()
        trimestre_publico.plot(kind='bar', color=['spring', 'summer', 'autumn', 'winter'])
        plt.title('Público Médio por Trimestre')
        plt.xlabel('Trimestre')
        plt.ylabel('Público Médio')
        plt.xticks(rotation=0)
        
        # 5. Análise de fins de semana vs dias úteis
        plt.subplot(3, 3, 5)
        self.df['FIM_SEMANA'] = self.df['DIA_SEMANA'].isin(['Saturday', 'Sunday'])
        fds_comparison = self.df.groupby('FIM_SEMANA')['PUBLICO'].mean()
        fds_comparison.index = ['Dias Úteis', 'Fins de Semana']
        fds_comparison.plot(kind='bar', color=['lightcoral', 'lightgreen'])
        plt.title('Público Médio: Dias Úteis vs Fins de Semana')
        plt.ylabel('Público Médio')
        plt.xticks(rotation=0)
        
        # 6. Distribuição de horários por dia da semana
        plt.subplot(3, 3, 6)
        horario_dia = self.df.groupby(['DIA_SEMANA', 'HORA_SESSAO'])['PUBLICO'].mean().reset_index()
        horario_pivot = horario_dia.pivot(index='HORA_SESSAO', columns='DIA_SEMANA', values='PUBLICO')
        
        # Reordena colunas para ordem correta dos dias
        ordem_dias = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        horario_pivot = horario_pivot.reindex(columns=[d for d in ordem_dias if d in horario_pivot.columns])
        
        sns.heatmap(horario_pivot, cmap='viridis', cbar_kws={'label': 'Público Médio'})
        plt.title('Público Médio por Horário e Dia da Semana')
        plt.xlabel('Dia da Semana')
        plt.ylabel('Hora')
        
        # 7. Evolução anual com destaque para anos específicos
        plt.subplot(3, 3, 7)
        publico_anual = self.df.groupby('ANO')['PUBLICO'].sum()
        colors = ['red' if ano in [2020, 2021] else 'skyblue' for ano in publico_anual.index]
        publico_anual.plot(kind='bar', color=colors)
        plt.title('Público Total por Ano\n(Destaque: Anos COVID)')
        plt.xlabel('Ano')
        plt.ylabel('Público Total')
        plt.xticks(rotation=45)
        
        # 8. Correlação entre variáveis temporais
        plt.subplot(3, 3, 8)
        corr_data = self.df[['MES', 'HORA_SESSAO', 'PUBLICO']].corr()
        sns.heatmap(corr_data, annot=True, cmap='coolwarm', center=0)
        plt.title('Correlação: Variáveis Temporais')
        
        # 9. Decomposição de série temporal (simulada)
        plt.subplot(3, 3, 9)
        df_diario = self.df.groupby('DATA_EXIBICAO')['PUBLICO'].sum()
        # Média móvel simples para tendência
        tendencia = df_diario.rolling(window=365, center=True).mean()
        residuo = df_diario - tendencia
        
        plt.plot(df_diario.index, residuo.dropna(), alpha=0.7, color='purple')
        plt.title('Resíduos da Tendência Anual')
        plt.xlabel('Data')
        plt.ylabel('Resíduo')
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        plt.show()
        
        return analise_mes
    
    def clustering_filmes(self, n_clusters=5):
        """Clustering de filmes baseado em características de performance"""
        print("\n" + "="*60)
        print("🎯 CLUSTERING DE FILMES")
        print("="*60)
        
        # Prepara dados para clustering
        filmes_stats = self.df.groupby('TITULO_ORIGINAL').agg({
            'PUBLICO': ['sum', 'mean', 'std', 'count'],
            'NOME_SALA': 'nunique',
            'UF_SALA_COMPLEXO': 'nunique',
            'DATA_EXIBICAO': ['min', 'max']
        }).round(2)
        
        # Flatten column names
        filmes_stats.columns = ['_'.join(col).strip() for col in filmes_stats.columns]
        
        # Calcula duração em cartaz
        filmes_stats['DURACAO_CARTAZ'] = (
            pd.to_datetime(filmes_stats['DATA_EXIBICAO_max']) - 
            pd.to_datetime(filmes_stats['DATA_EXIBICAO_min'])
        ).dt.days
        
        # Seleciona features para clustering (filmes com pelo menos 10 sessões)
        filmes_filtrados = filmes_stats[filmes_stats['PUBLICO_count'] >= 10].copy()
        
        features = ['PUBLICO_sum', 'PUBLICO_mean', 'PUBLICO_count', 
                   'NOME_SALA_nunique', 'UF_SALA_nunique', 'DURACAO_CARTAZ']
        
        # Remove NaN e normaliza
        X = filmes_filtrados[features].fillna(0)
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Aplica K-means
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        clusters = kmeans.fit_predict(X_scaled)
        filmes_filtrados['CLUSTER'] = clusters
        
        # Analisa clusters
        print(f"📊 Análise de {n_clusters} Clusters:")
        cluster_summary = filmes_filtrados.groupby('CLUSTER')[features].mean().round(2)
        print(cluster_summary)
        
        # Interpreta clusters
        print("\n🎭 Interpretação dos Clusters:")
        for i in range(n_clusters):
            cluster_data = cluster_summary.iloc[i]
            filme_exemplo = filmes_filtrados[filmes_filtrados['CLUSTER'] == i].index[0]
            
            print(f"\nCluster {i}: {filme_exemplo}")
            print(f"   Público Total Médio: {cluster_data['PUBLICO_sum']:,.0f}")
            print(f"   Público por Sessão: {cluster_data['PUBLICO_mean']:.1f}")
            print(f"   Número de Sessões: {cluster_data['PUBLICO_count']:.0f}")
            print(f"   Salas Diferentes: {cluster_data['NOME_SALA_nunique']:.0f}")
            print(f"   Estados: {cluster_data['UF_SALA_nunique']:.0f}")
            print(f"   Dias em Cartaz: {cluster_data['DURACAO_CARTAZ']:.0f}")
        
        # Visualização
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        
        # Scatter plots dos clusters
        scatter_features = [
            ('PUBLICO_sum', 'PUBLICO_mean'),
            ('PUBLICO_count', 'PUBLICO_mean'),
            ('NOME_SALA_nunique', 'UF_SALA_nunique'),
            ('DURACAO_CARTAZ', 'PUBLICO_sum'),
            ('PUBLICO_count', 'DURACAO_CARTAZ'),
            ('NOME_SALA_nunique', 'PUBLICO_sum')
        ]
        
        colors = plt.cm.Set3(np.linspace(0, 1, n_clusters))
        
        for idx, (feat1, feat2) in enumerate(scatter_features):
            ax = axes[idx // 3, idx % 3]
            for cluster in range(n_clusters):
                cluster_data = filmes_filtrados[filmes_filtrados['CLUSTER'] == cluster]
                ax.scatter(cluster_data[feat1], cluster_data[feat2], 
                          c=[colors[cluster]], label=f'Cluster {cluster}', alpha=0.6)
            
            ax.set_xlabel(feat1.replace('_', ' ').title())
            ax.set_ylabel(feat2.replace('_', ' ').title())
            ax.set_title(f'Clusters: {feat1} vs {feat2}')
            ax.legend()
        
        plt.tight_layout()
        plt.show()
        
        return filmes_filtrados
    
    def analise_performance_exibidoras(self):
        """Análise avançada de performance das exibidoras"""
        print("\n" + "="*60)
        print("🏢 ANÁLISE AVANÇADA DE EXIBIDORAS")
        print("="*60)
        
        # Métricas por exibidora
        exib_metrics = self.df.groupby('RAZAO_SOCIAL_EXIBIDORA').agg({
            'PUBLICO': ['sum', 'mean', 'std', 'count'],
            'NOME_SALA': 'nunique',
            'UF_SALA_COMPLEXO': 'nunique',
            'MUNICIPIO_SALA_COMPLEXO': 'nunique',
            'TITULO_ORIGINAL': 'nunique'
        }).round(2)
        
        exib_metrics.columns = ['_'.join(col).strip() for col in exib_metrics.columns]
        
        # Calcula eficiência (público por sala)
        exib_metrics['EFICIENCIA_SALA'] = exib_metrics['PUBLICO_sum'] / exib_metrics['NOME_SALA_nunique']
        exib_metrics['EFICIENCIA_SESSAO'] = exib_metrics['PUBLICO_mean']
        exib_metrics['DIVERSIDADE_GEOGRAFICA'] = exib_metrics['UF_SALA_nunique']
        exib_metrics['DIVERSIDADE_FILMES'] = exib_metrics['TITULO_ORIGINAL_nunique']
        
        # Filtra exibidoras significativas (mais de 100 sessões)
        exib_significativas = exib_metrics[exib_metrics['PUBLICO_count'] > 100].copy()
        
        # Rankings
        print("🏆 Top 10 Exibidoras por Eficiência de Sala:")
        top_eficiencia = exib_significativas.nlargest(10, 'EFICIENCIA_SALA')[
            ['PUBLICO_sum', 'NOME_SALA_nunique', 'EFICIENCIA_SALA']
        ]
        print(top_eficiencia)
        
        print("\n🌟 Top 10 Exibidoras por Diversidade Geográfica:")
        top_diversidade = exib_significativas.nlargest(10, 'DIVERSIDADE_GEOGRAFICA')[
            ['PUBLICO_sum', 'UF_SALA_nunique', 'MUNICIPIO_SALA_COMPLEXO_nunique']
        ]
        print(top_diversidade)
        
        # Análise de correlações
        correlacoes = exib_significativas[[
            'PUBLICO_sum', 'PUBLICO_mean', 'NOME_SALA_nunique', 
            'DIVERSIDADE_GEOGRAFICA', 'DIVERSIDADE_FILMES', 'EFICIENCIA_SALA'
        ]].corr()
        
        # Visualização
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        
        # 1. Correlação entre métricas
        sns.heatmap(correlacoes, annot=True, cmap='coolwarm', center=0, ax=axes[0,0])
        axes[0,0].set_title('Correlação entre Métricas de Exibidoras')
        
        # 2. Distribuição de eficiência
        axes[0,1].hist(exib_significativas['EFICIENCIA_SALA'], bins=50, alpha=0.7, color='skyblue')
        axes[0,1].set_title('Distribuição de Eficiência por Sala')
        axes[0,1].set_xlabel('Público Total / Número de Salas')
        axes[0,1].set_ylabel('Frequência')
        
        # 3. Scatter: Salas vs Público Total
        axes[0,2].scatter(exib_significativas['NOME_SALA_nunique'], 
                         exib_significativas['PUBLICO_sum'], alpha=0.6)
        axes[0,2].set_xlabel('Número de Salas')
        axes[0,2].set_ylabel('Público Total')
        axes[0,2].set_title('Salas vs Público Total')
        
        # 4. Diversidade Geográfica vs Performance
        axes[1,0].scatter(exib_significativas['DIVERSIDADE_GEOGRAFICA'], 
                         exib_significativas['PUBLICO_mean'], alpha=0.6, color='green')
        axes[1,0].set_xlabel('Estados Atendidos')
        axes[1,0].set_ylabel('Público Médio por Sessão')
        axes[1,0].set_title('Diversidade Geográfica vs Performance')
        
        # 5. Top 15 por público total
        top_15_publico = exib_significativas.nlargest(15, 'PUBLICO_sum')
        top_15_publico['PUBLICO_sum'].plot(kind='barh', ax=axes[1,1])
        axes[1,1].set_title('Top 15 Exibidoras por Público Total')
        axes[1,1].set_xlabel('Público Total')
        
        # 6. Eficiência vs Diversidade de Filmes
        axes[1,2].scatter(exib_significativas['DIVERSIDADE_FILMES'], 
                         exib_significativas['EFICIENCIA_SALA'], alpha=0.6, color='purple')
        axes[1,2].set_xlabel('Filmes Únicos Exibidos')
        axes[1,2].set_ylabel('Eficiência por Sala')
        axes[1,2].set_title('Diversidade de Filmes vs Eficiência')
        
        plt.tight_layout()
        plt.show()
        
        return exib_significativas
    
    def analise_mercado_cinema(self):
        """Análise do mercado de cinema brasileiro"""
        print("\n" + "="*60)
        print("🎪 ANÁLISE DO MERCADO DE CINEMA BRASILEIRO")
        print("="*60)
        
        # Concentração do mercado (HHI - Herfindahl-Hirschman Index)
        publico_por_exibidora = self.df.groupby('RAZAO_SOCIAL_EXIBIDORA')['PUBLICO'].sum()
        market_share = publico_por_exibidora / publico_por_exibidora.sum()
        hhi = (market_share ** 2).sum()
        
        print(f"📊 Índice de Concentração do Mercado (HHI): {hhi:.4f}")
        if hhi < 0.15:
            print("   🟢 Mercado Competitivo")
        elif hhi < 0.25:
            print("   🟡 Mercado Moderadamente Concentrado")
        else:
            print("   🔴 Mercado Altamente Concentrado")
        
        # Top 5 e participação de mercado
        top_5_market = market_share.nlargest(5) * 100
        print(f"\n🏆 Top 5 Exibidoras - Participação de Mercado:")
        for exib, share in top_5_market.items():
            print(f"   {exib[:40]:<40}: {share:.2f}%")
        
        # Análise de filmes nacionais vs estrangeiros
        filmes_nacionais = self.df[self.df['PAIS_OBRA'] == 'BRASIL']
        filmes_estrangeiros = self.df[self.df['PAIS_OBRA'] != 'BRASIL']
        
        publico_nacional = filmes_nacionais['PUBLICO'].sum()
        publico_estrangeiro = filmes_estrangeiros['PUBLICO'].sum()
        
        print(f"\n🇧🇷 Cinema Nacional vs Internacional:")
        print(f"   Nacional: {publico_nacional:,} pessoas ({publico_nacional/(publico_nacional+publico_estrangeiro)*100:.1f}%)")
        print(f"   Internacional: {publico_estrangeiro:,} pessoas ({publico_estrangeiro/(publico_nacional+publico_estrangeiro)*100:.1f}%)")
        
        # Análise regional
        publico_por_regiao = self._classificar_regioes()
        
        # Visualizações do mercado
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        
        # 1. Market Share das Top 10
        top_10_market = market_share.nlargest(10) * 100
        top_10_market.plot(kind='pie', ax=axes[0,0], autopct='%1.1f%%')
        axes[0,0].set_title('Market Share - Top 10 Exibidoras')
        axes[0,0].set_ylabel('')
        
        # 2. Nacional vs Internacional por ano
        comparacao_anual = self.df.groupby(['ANO', 'PAIS_OBRA'])['PUBLICO'].sum().reset_index()
        comparacao_anual['ORIGEM'] = comparacao_anual['PAIS_OBRA'].apply(
            lambda x: 'Nacional' if x == 'BRASIL' else 'Internacional'
        )
        comp_pivot = comparacao_anual.groupby(['ANO', 'ORIGEM'])['PUBLICO'].sum().reset_index()
        comp_pivot = comp_pivot.pivot(index='ANO', columns='ORIGEM', values='PUBLICO').fillna(0)
        
        comp_pivot.plot(kind='bar', stacked=True, ax=axes[0,1], color=['green', 'orange'])
        axes[0,1].set_title('Público: Nacional vs Internacional por Ano')
        axes[0,1].set_xlabel('Ano')
        axes[0,1].set_ylabel('Público')
        axes[0,1].tick_params(axis='x', rotation=45)
        axes[0,1].legend()
        
        # 3. Distribuição regional
        if publico_por_regiao is not None:
            publico_por_regiao.plot(kind='bar', ax=axes[0,2], color='lightblue')
            axes[0,2].set_title('Público por Região')
            axes[0,2].set_ylabel('Público Total')
            axes[0,2].tick_params(axis='x', rotation=45)
        
        # 4. Evolução da concentração do mercado
        hhi_por_ano = []
        anos = sorted(self.df['ANO'].unique())
        for ano in anos:
            df_ano = self.df[self.df['ANO'] == ano]
            publico_ano = df_ano.groupby('RAZAO_SOCIAL_EXIBIDORA')['PUBLICO'].sum()
            share_ano = publico_ano / publico_ano.sum()
            hhi_ano = (share_ano ** 2).sum()
            hhi_por_ano.append(hhi_ano)
        
        axes[1,0].plot(anos, hhi_por_ano, marker='o', linewidth=2, color='red')
        axes[1,0].set_title('Evolução da Concentração do Mercado (HHI)')
        axes[1,0].set_xlabel('Ano')
        axes[1,0].set_ylabel('Índice HHI')
        axes[1,0].axhline(y=0.15, color='green', linestyle='--', alpha=0.7, label='Competitivo')
        axes[1,0].axhline(y=0.25, color='orange', linestyle='--', alpha=0.7, label='Moderado')
        axes[1,0].legend()
        
        # 5. Top países produtores (exceto Brasil)
        paises_estrangeiros = self.df[self.df['PAIS_OBRA'] != 'BRASIL']
        top_paises = paises_estrangeiros.groupby('PAIS_OBRA')['PUBLICO'].sum().nlargest(10)
        top_paises.plot(kind='barh', ax=axes[1,1], color='coral')
        axes[1,1].set_title('Top 10 Países Estrangeiros por Público')
        axes[1,1].set_xlabel('Público Total')
        
        # 6. Diversidade de filmes por ano
        diversidade_anual = self.df.groupby('ANO')['TITULO_ORIGINAL'].nunique()
        diversidade_anual.plot(kind='line', ax=axes[1,2], marker='s', color='purple')
        axes[1,2].set_title('Diversidade de Filmes por Ano')
        axes[1,2].set_xlabel('Ano')
        axes[1,2].set_ylabel('Filmes Únicos')
        
        plt.tight_layout()
        plt.show()
        
        return {
            'hhi': hhi,
            'market_share': market_share,
            'publico_nacional_pct': publico_nacional/(publico_nacional+publico_estrangeiro)*100
        }
    
    def _classificar_regioes(self):
        """Classifica estados por região geográfica"""
        regioes = {
            'Norte': ['AC', 'AP', 'AM', 'PA', 'RO', 'RR', 'TO'],
            'Nordeste': ['AL', 'BA', 'CE', 'MA', 'PB', 'PE', 'PI', 'RN', 'SE'],
            'Centro-Oeste': ['DF', 'GO', 'MT', 'MS'],
            'Sudeste': ['ES', 'MG', 'RJ', 'SP'],
            'Sul': ['PR', 'RS', 'SC']
        }
        
        # Mapeia estados para regiões
        estado_regiao = {}
        for regiao, estados in regioes.items():
            for estado in estados:
                estado_regiao[estado] = regiao
        
        # Adiciona coluna de região
        self.df['REGIAO'] = self.df['UF_SALA_COMPLEXO'].map(estado_regiao)
        
        # Calcula público por região
        publico_por_regiao = self.df.groupby('REGIAO')['PUBLICO'].sum().sort_values(ascending=False)
        
        return publico_por_regiao
    
    def relatorio_insights(self):
        """Gera relatório com insights principais"""
        print("\n" + "="*80)
        print("💡 PRINCIPAIS INSIGHTS DA ANÁLISE")
        print("="*80)
        
        # Coleta estatísticas importantes
        total_publico = self.df['PUBLICO'].sum()
        anos_periodo = f"{self.df['ANO'].min()}-{self.df['ANO'].max()}"
        filme_mais_popular = self.df.groupby('TITULO_BRASIL')['PUBLICO'].sum().idxmax()
        publico_filme_popular = self.df.groupby('TITULO_BRASIL')['PUBLICO'].sum().max()
        
        exibidora_lider = self.df.groupby('RAZAO_SOCIAL_EXIBIDORA')['PUBLICO'].sum().idxmax()
        
        publico_medio_sessao = self.df['PUBLICO'].mean()
        sessoes_vazias_pct = (self.df['PUBLICO'] == 0).mean() * 100
        
        horario_pico = self.df.groupby('HORA_SESSAO')['PUBLICO'].mean().idxmax()
        dia_semana_pico = self.df.groupby('DIA_SEMANA')['PUBLICO'].mean().idxmax()
        
        insights = [
            f"🎬 No período de {anos_periodo}, o cinema brasileiro movimentou {total_publico:,} espectadores",
            f"🏆 O filme mais popular foi '{filme_mais_popular}' com {publico_filme_popular:,} espectadores",
            f"🏢 A rede exibidora líder em público foi '{exibidora_lider[:50]}...'",
            f"👥 O público médio por sessão foi de {publico_medio_sessao:.1f} pessoas",
            f"🚫 {sessoes_vazias_pct:.1f}% das sessões não tiveram público",
            f"⏰ O horário de pico é às {horario_pico}h",
            f"📅 O melhor dia da semana é {dia_semana_pico}",
            f"🌎 {self.df['UF_SALA_COMPLEXO'].nunique()} estados têm cinemas representados nos dados",
            f"🎭 {self.df['TITULO_ORIGINAL'].nunique():,} filmes únicos foram exibidos",
            f"🏪 {self.df['NOME_SALA'].nunique():,} salas de cinema diferentes registraram sessões"
        ]
        
        for insight in insights:
            print(f"   {insight}")
        
        # Recomendações
        print(f"\n📋 RECOMENDAÇÕES BASEADAS NOS DADOS:")
        print(f"   1. Focar em horários entre 19h-22h para maximizar público")
        print(f"   2. Programação especial para fins de semana")
        print(f"   3. Análise específica de filmes nacionais vs internacionais")
        print(f"   4. Estratégias regionais para diferentes mercados")
        print(f"   5. Otimização de salas com alta taxa de sessões vazias")
        
        return insights

def main_analise_avancada():
    """Executa análises avançadas (requer dados já carregados)"""
    print("🚀 Para executar as análises avançadas:")
    print("1. Execute primeiro o script principal (analise_bilheteria_ancine.py)")
    print("2. Use o DataFrame carregado como input para esta classe")
    print("3. Exemplo de uso:")
    print("   analise_avancada = AnaliseAvancadaANCINE(df)")
    print("   analise_avancada.analise_sazonalidade()")
    print("   analise_avancada.clustering_filmes()")
    print("   analise_avancada.analise_performance_exibidoras()")
    print("   analise_avancada.analise_mercado_cinema()")
    print("   analise_avancada.relatorio_insights()")

if __name__ == "__main__":
    main_analise_avancada()

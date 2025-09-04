#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Análise Exploratória dos Dados de Bilheteria ANCINE (2014-2025)
=============================================================

Este script realiza uma análise completa dos dados de bilheteria diária 
de obras cinematográficas por exibidoras no Brasil, disponibilizados pela ANCINE.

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

# Configuração de visualização
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

class AnaliseBilheteriaANCINE:
    def __init__(self, caminho_dados):
        """
        Inicializa a classe de análise dos dados ANCINE
        
        Args:
            caminho_dados (str): Caminho para o diretório com os arquivos CSV
        """
        self.caminho_dados = caminho_dados
        self.df = None
        self.df_resumo = None
        
    def carregar_dados(self, amostra=False, n_arquivos=10):
        """
        Carrega e concatena todos os arquivos CSV
        
        Args:
            amostra (bool): Se True, carrega apenas uma amostra dos dados
            n_arquivos (int): Número de arquivos a carregar se amostra=True
        """
        print("🔄 Carregando dados dos arquivos CSV...")
        
        # Lista todos os arquivos CSV
        arquivos_csv = glob.glob(os.path.join(self.caminho_dados, "*.csv"))
        print(f"📁 Encontrados {len(arquivos_csv)} arquivos CSV")
        
        if amostra:
            arquivos_csv = arquivos_csv[:n_arquivos]
            print(f"📝 Carregando amostra de {len(arquivos_csv)} arquivos...")
        
        dataframes = []
        
        for i, arquivo in enumerate(arquivos_csv):
            try:
                df_temp = pd.read_csv(arquivo, sep=';', encoding='utf-8')
                dataframes.append(df_temp)
                
                if (i + 1) % 50 == 0:
                    print(f"   ✅ Processados {i + 1}/{len(arquivos_csv)} arquivos")
                    
            except Exception as e:
                print(f"   ❌ Erro ao carregar {arquivo}: {e}")
        
        # Concatena todos os DataFrames
        self.df = pd.concat(dataframes, ignore_index=True)
        print(f"✅ Dados carregados: {len(self.df):,} registros")
        
        # Converte tipos de dados
        self._converter_tipos()
        
    def _converter_tipos(self):
        """Converte os tipos de dados das colunas"""
        print("🔧 Convertendo tipos de dados...")
        
        # Converte datas
        self.df['DATA_EXIBICAO'] = pd.to_datetime(self.df['DATA_EXIBICAO'], format='%d/%m/%Y', errors='coerce')
        self.df['SESSAO'] = pd.to_datetime(self.df['SESSAO'], format='%d/%m/%Y %H:%M:%S', errors='coerce')
        
        # Converte numéricos
        self.df['PUBLICO'] = pd.to_numeric(self.df['PUBLICO'], errors='coerce')
        
        # Extrai informações temporais
        self.df['ANO'] = self.df['DATA_EXIBICAO'].dt.year
        self.df['MES'] = self.df['DATA_EXIBICAO'].dt.month
        self.df['DIA_SEMANA'] = self.df['DATA_EXIBICAO'].dt.day_name()
        self.df['HORA_SESSAO'] = self.df['SESSAO'].dt.hour
        
        print("✅ Tipos de dados convertidos")
    
    def informacoes_gerais(self):
        """Exibe informações gerais sobre o dataset"""
        print("\n" + "="*60)
        print("📊 INFORMAÇÕES GERAIS DO DATASET")
        print("="*60)
        
        print(f"📈 Total de registros: {len(self.df):,}")
        print(f"📅 Período: {self.df['ANO'].min()} - {self.df['ANO'].max()}")
        print(f"🎬 Filmes únicos: {self.df['TITULO_ORIGINAL'].nunique():,}")
        print(f"🏢 Exibidoras únicas: {self.df['RAZAO_SOCIAL_EXIBIDORA'].nunique():,}")
        print(f"🎭 Salas únicas: {self.df['NOME_SALA'].nunique():,}")
        print(f"🌎 Países de origem: {self.df['PAIS_OBRA'].nunique():,}")
        print(f"🏙️ Municípios: {self.df['MUNICIPIO_SALA_COMPLEXO'].nunique():,}")
        print(f"🗺️ Estados: {self.df['UF_SALA_COMPLEXO'].nunique():,}")
        
        # Público total
        publico_total = self.df['PUBLICO'].sum()
        print(f"👥 Público total: {publico_total:,} pessoas")
        
        # Sessões com público zero
        sessoes_zero = (self.df['PUBLICO'] == 0).sum()
        print(f"🚫 Sessões sem público: {sessoes_zero:,} ({sessoes_zero/len(self.df)*100:.1f}%)")
    
    def analise_temporal(self):
        """Análise temporal dos dados"""
        print("\n" + "="*60)
        print("📅 ANÁLISE TEMPORAL")
        print("="*60)
        
        # Público por ano
        publico_por_ano = self.df.groupby('ANO')['PUBLICO'].agg(['sum', 'count', 'mean']).round(2)
        publico_por_ano.columns = ['Público Total', 'Sessões', 'Público Médio por Sessão']
        print("\n📊 Público por Ano:")
        print(publico_por_ano)
        
        # Visualização: Evolução anual
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Público total por ano
        publico_por_ano['Público Total'].plot(kind='bar', ax=axes[0,0], color='skyblue')
        axes[0,0].set_title('Público Total por Ano')
        axes[0,0].set_ylabel('Público')
        axes[0,0].tick_params(axis='x', rotation=45)
        
        # Número de sessões por ano
        publico_por_ano['Sessões'].plot(kind='bar', ax=axes[0,1], color='lightcoral')
        axes[0,1].set_title('Número de Sessões por Ano')
        axes[0,1].set_ylabel('Sessões')
        axes[0,1].tick_params(axis='x', rotation=45)
        
        # Público por mês (médio)
        publico_por_mes = self.df.groupby('MES')['PUBLICO'].mean()
        publico_por_mes.plot(kind='line', ax=axes[1,0], marker='o', color='green')
        axes[1,0].set_title('Público Médio por Mês')
        axes[1,0].set_ylabel('Público Médio')
        axes[1,0].set_xlabel('Mês')
        axes[1,0].set_xticks(range(1, 13))
        
        # Público por dia da semana
        publico_por_dia = self.df.groupby('DIA_SEMANA')['PUBLICO'].mean()
        ordem_dias = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        publico_por_dia = publico_por_dia.reindex(ordem_dias)
        publico_por_dia.plot(kind='bar', ax=axes[1,1], color='orange')
        axes[1,1].set_title('Público Médio por Dia da Semana')
        axes[1,1].set_ylabel('Público Médio')
        axes[1,1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.show()
    
    def analise_filmes(self, top_n=20):
        """Análise dos filmes mais populares"""
        print("\n" + "="*60)
        print("🎬 ANÁLISE DE FILMES")
        print("="*60)
        
        # Top filmes por público total
        top_filmes_publico = self.df.groupby(['TITULO_ORIGINAL', 'TITULO_BRASIL'])['PUBLICO'].agg(['sum', 'count']).reset_index()
        top_filmes_publico.columns = ['Título Original', 'Título Brasil', 'Público Total', 'Sessões']
        top_filmes_publico = top_filmes_publico.sort_values('Público Total', ascending=False).head(top_n)
        
        print(f"\n🏆 Top {top_n} Filmes por Público Total:")
        for i, filme in top_filmes_publico.iterrows():
            print(f"{i+1:2d}. {filme['Título Brasil']:<40} - {filme['Público Total']:>8,} pessoas")
        
        # Análise por país de origem
        publico_por_pais = self.df.groupby('PAIS_OBRA')['PUBLICO'].agg(['sum', 'count']).sort_values('sum', ascending=False).head(10)
        publico_por_pais.columns = ['Público Total', 'Sessões']
        print(f"\n🌍 Top 10 Países por Público:")
        print(publico_por_pais)
        
        # Visualização
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Top 10 filmes
        top_10_filmes = top_filmes_publico.head(10)
        top_10_filmes.set_index('Título Brasil')['Público Total'].plot(kind='barh', ax=axes[0,0])
        axes[0,0].set_title('Top 10 Filmes por Público Total')
        axes[0,0].set_xlabel('Público')
        
        # Top países
        publico_por_pais.head(8)['Público Total'].plot(kind='pie', ax=axes[0,1], autopct='%1.1f%%')
        axes[0,1].set_title('Distribuição de Público por País')
        
        # Distribuição por tipo de áudio
        audio_dist = self.df['AUDIO'].value_counts()
        audio_dist.plot(kind='bar', ax=axes[1,0], color=['lightblue', 'lightcoral'])
        axes[1,0].set_title('Distribuição por Tipo de Áudio')
        axes[1,0].set_ylabel('Número de Sessões')
        axes[1,0].tick_params(axis='x', rotation=45)
        
        # Legendas
        legendas_dist = self.df['LEGENDADA'].value_counts()
        legendas_dist.plot(kind='pie', ax=axes[1,1], autopct='%1.1f%%', colors=['lightgreen', 'lightcoral'])
        axes[1,1].set_title('Distribuição de Filmes com Legendas')
        
        plt.tight_layout()
        plt.show()
        
        return top_filmes_publico
    
    def analise_exibidoras(self, top_n=15):
        """Análise das redes exibidoras"""
        print("\n" + "="*60)
        print("🏢 ANÁLISE DE EXIBIDORAS")
        print("="*60)
        
        # Top exibidoras por público
        top_exibidoras = self.df.groupby('RAZAO_SOCIAL_EXIBIDORA')['PUBLICO'].agg(['sum', 'count', 'mean']).sort_values('sum', ascending=False).head(top_n)
        top_exibidoras.columns = ['Público Total', 'Sessões', 'Público Médio']
        top_exibidoras['Público Médio'] = top_exibidoras['Público Médio'].round(1)
        
        print(f"\n🏆 Top {top_n} Exibidoras por Público Total:")
        print(top_exibidoras)
        
        # Visualização
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Top 10 exibidoras por público
        top_10_exib = top_exibidoras.head(10)
        top_10_exib['Público Total'].plot(kind='barh', ax=axes[0,0])
        axes[0,0].set_title('Top 10 Exibidoras por Público Total')
        axes[0,0].set_xlabel('Público Total')
        
        # Top 10 por número de sessões
        top_10_exib['Sessões'].plot(kind='barh', ax=axes[0,1], color='lightcoral')
        axes[0,1].set_title('Top 10 Exibidoras por Número de Sessões')
        axes[0,1].set_xlabel('Número de Sessões')
        
        # Top 10 por público médio (apenas exibidoras com mais de 1000 sessões)
        exib_filtradas = top_exibidoras[top_exibidoras['Sessões'] > 1000].head(10)
        if not exib_filtradas.empty:
            exib_filtradas['Público Médio'].plot(kind='barh', ax=axes[1,0], color='lightgreen')
            axes[1,0].set_title('Top 10 Exibidoras por Público Médio\n(min. 1000 sessões)')
            axes[1,0].set_xlabel('Público Médio por Sessão')
        
        # Distribuição do número de sessões por exibidora
        sessoes_por_exib = self.df.groupby('RAZAO_SOCIAL_EXIBIDORA')['PUBLICO'].count()
        sessoes_por_exib.hist(bins=50, ax=axes[1,1], alpha=0.7, color='purple')
        axes[1,1].set_title('Distribuição: Número de Sessões por Exibidora')
        axes[1,1].set_xlabel('Número de Sessões')
        axes[1,1].set_ylabel('Número de Exibidoras')
        
        plt.tight_layout()
        plt.show()
        
        return top_exibidoras
    
    def analise_geografica(self, top_n=15):
        """Análise geográfica dos dados"""
        print("\n" + "="*60)
        print("🗺️ ANÁLISE GEOGRÁFICA")
        print("="*60)
        
        # Por estado
        publico_por_estado = self.df.groupby('UF_SALA_COMPLEXO')['PUBLICO'].agg(['sum', 'count', 'mean']).sort_values('sum', ascending=False).head(top_n)
        publico_por_estado.columns = ['Público Total', 'Sessões', 'Público Médio']
        publico_por_estado['Público Médio'] = publico_por_estado['Público Médio'].round(1)
        
        print(f"\n🏆 Top {top_n} Estados por Público Total:")
        print(publico_por_estado)
        
        # Por município
        publico_por_municipio = self.df.groupby(['MUNICIPIO_SALA_COMPLEXO', 'UF_SALA_COMPLEXO'])['PUBLICO'].agg(['sum', 'count']).reset_index()
        publico_por_municipio.columns = ['Município', 'UF', 'Público Total', 'Sessões']
        publico_por_municipio = publico_por_municipio.sort_values('Público Total', ascending=False).head(top_n)
        
        print(f"\n🏙️ Top {top_n} Municípios por Público Total:")
        for i, row in publico_por_municipio.iterrows():
            print(f"{i+1:2d}. {row['Município']:<25} ({row['UF']}) - {row['Público Total']:>8,} pessoas")
        
        # Visualização
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Top estados
        publico_por_estado.head(10)['Público Total'].plot(kind='barh', ax=axes[0,0])
        axes[0,0].set_title('Top 10 Estados por Público Total')
        axes[0,0].set_xlabel('Público Total')
        
        # Top municípios
        top_mun = publico_por_municipio.head(10)
        municipios_labels = [f"{row['Município']} ({row['UF']})" for _, row in top_mun.iterrows()]
        ax1 = axes[0,1]
        ax1.barh(range(len(municipios_labels)), top_mun['Público Total'])
        ax1.set_yticks(range(len(municipios_labels)))
        ax1.set_yticklabels(municipios_labels)
        ax1.set_title('Top 10 Municípios por Público Total')
        ax1.set_xlabel('Público Total')
        
        # Sessões por estado
        publico_por_estado.head(10)['Sessões'].plot(kind='barh', ax=axes[1,0], color='lightcoral')
        axes[1,0].set_title('Top 10 Estados por Número de Sessões')
        axes[1,0].set_xlabel('Número de Sessões')
        
        # Público médio por estado (estados com mais de 10k sessões)
        estados_filtrados = publico_por_estado[publico_por_estado['Sessões'] > 10000].head(10)
        if not estados_filtrados.empty:
            estados_filtrados['Público Médio'].plot(kind='barh', ax=axes[1,1], color='lightgreen')
            axes[1,1].set_title('Público Médio por Estado\n(min. 10k sessões)')
            axes[1,1].set_xlabel('Público Médio por Sessão')
        
        plt.tight_layout()
        plt.show()
        
        return publico_por_estado, publico_por_municipio
    
    def analise_sessoes(self):
        """Análise das características das sessões"""
        print("\n" + "="*60)
        print("🎭 ANÁLISE DE SESSÕES")
        print("="*60)
        
        # Público por horário
        publico_por_horario = self.df.groupby('HORA_SESSAO')['PUBLICO'].agg(['count', 'sum', 'mean']).round(2)
        publico_por_horario.columns = ['Número de Sessões', 'Público Total', 'Público Médio']
        
        print("\n⏰ Público por Horário de Sessão:")
        print(publico_por_horario)
        
        # Estatísticas de público
        print(f"\n📊 Estatísticas de Público por Sessão:")
        print(f"   Médio: {self.df['PUBLICO'].mean():.1f} pessoas")
        print(f"   Mediano: {self.df['PUBLICO'].median():.1f} pessoas")
        print(f"   Máximo: {self.df['PUBLICO'].max():,} pessoas")
        print(f"   Desvio Padrão: {self.df['PUBLICO'].std():.1f}")
        
        # Visualização
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Distribuição de público por sessão
        self.df['PUBLICO'].hist(bins=50, ax=axes[0,0], alpha=0.7, color='skyblue')
        axes[0,0].set_title('Distribuição de Público por Sessão')
        axes[0,0].set_xlabel('Público')
        axes[0,0].set_ylabel('Frequência')
        axes[0,0].set_xlim(0, 500)  # Limita para melhor visualização
        
        # Público por horário
        publico_por_horario['Público Médio'].plot(kind='line', ax=axes[0,1], marker='o', color='red')
        axes[0,1].set_title('Público Médio por Horário')
        axes[0,1].set_xlabel('Hora')
        axes[0,1].set_ylabel('Público Médio')
        axes[0,1].set_xticks(range(0, 24, 2))
        
        # Número de sessões por horário
        publico_por_horario['Número de Sessões'].plot(kind='bar', ax=axes[1,0], color='green', alpha=0.7)
        axes[1,0].set_title('Número de Sessões por Horário')
        axes[1,0].set_xlabel('Hora')
        axes[1,0].set_ylabel('Número de Sessões')
        axes[1,0].tick_params(axis='x', rotation=45)
        
        # Boxplot de público por dia da semana
        ordem_dias = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        dados_boxplot = [self.df[self.df['DIA_SEMANA'] == dia]['PUBLICO'] for dia in ordem_dias if dia in self.df['DIA_SEMANA'].values]
        dias_presentes = [dia for dia in ordem_dias if dia in self.df['DIA_SEMANA'].values]
        
        if dados_boxplot:
            axes[1,1].boxplot(dados_boxplot, labels=[d[:3] for d in dias_presentes])
            axes[1,1].set_title('Distribuição de Público por Dia da Semana')
            axes[1,1].set_ylabel('Público')
            axes[1,1].set_ylim(0, 200)  # Limita para melhor visualização
        
        plt.tight_layout()
        plt.show()
    
    def analise_covid_impacto(self):
        """Análise do impacto da COVID-19 no cinema (2020-2021)"""
        if self.df['ANO'].min() > 2019 or self.df['ANO'].max() < 2021:
            print("❌ Dados insuficientes para análise do impacto da COVID-19")
            return
            
        print("\n" + "="*60)
        print("🦠 ANÁLISE DO IMPACTO DA COVID-19")
        print("="*60)
        
        # Compara períodos pré, durante e pós pandemia
        publico_por_ano_mes = self.df.groupby(['ANO', 'MES'])['PUBLICO'].agg(['sum', 'count']).reset_index()
        publico_por_ano_mes.columns = ['Ano', 'Mês', 'Público Total', 'Sessões']
        
        # Filtra períodos relevantes
        pre_covid = publico_por_ano_mes[publico_por_ano_mes['Ano'].isin([2018, 2019])]
        covid = publico_por_ano_mes[publico_por_ano_mes['Ano'].isin([2020, 2021])]
        pos_covid = publico_por_ano_mes[publico_por_ano_mes['Ano'].isin([2022, 2023])]
        
        print("📊 Comparação de Períodos:")
        if not pre_covid.empty:
            print(f"   Pré-COVID (2018-2019): {pre_covid['Público Total'].sum():,} pessoas")
        if not covid.empty:
            print(f"   Durante COVID (2020-2021): {covid['Público Total'].sum():,} pessoas")
        if not pos_covid.empty:
            print(f"   Pós-COVID (2022-2023): {pos_covid['Público Total'].sum():,} pessoas")
        
        # Visualização
        fig, axes = plt.subplots(2, 1, figsize=(15, 10))
        
        # Evolução mensal 2019-2022
        df_covid = self.df[(self.df['ANO'] >= 2019) & (self.df['ANO'] <= 2022)]
        if not df_covid.empty:
            publico_mensal = df_covid.groupby(['ANO', 'MES'])['PUBLICO'].sum().reset_index()
            publico_mensal['Data'] = pd.to_datetime(publico_mensal[['ANO', 'MES']].assign(day=1))
            
            axes[0].plot(publico_mensal['Data'], publico_mensal['PUBLICO'], marker='o', linewidth=2)
            axes[0].set_title('Evolução Mensal do Público (2019-2022)')
            axes[0].set_ylabel('Público Total')
            axes[0].axvline(pd.to_datetime('2020-03-01'), color='red', linestyle='--', alpha=0.7, label='Início Pandemia')
            axes[0].legend()
            axes[0].grid(True, alpha=0.3)
        
        # Comparação anual
        publico_anual_covid = self.df[self.df['ANO'].isin([2019, 2020, 2021, 2022])].groupby('ANO')['PUBLICO'].sum()
        if not publico_anual_covid.empty:
            colors = ['green', 'red', 'orange', 'blue']
            publico_anual_covid.plot(kind='bar', ax=axes[1], color=colors, alpha=0.7)
            axes[1].set_title('Público Total por Ano (Impacto COVID-19)')
            axes[1].set_ylabel('Público Total')
            axes[1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.show()
    
    def gerar_relatorio_completo(self):
        """Gera um relatório completo da análise"""
        print("\n" + "="*80)
        print("📋 RELATÓRIO COMPLETO - ANÁLISE BILHETERIA ANCINE")
        print("="*80)
        
        # Executa todas as análises
        self.informacoes_gerais()
        self.analise_temporal()
        top_filmes = self.analise_filmes()
        top_exibidoras = self.analise_exibidoras()
        dados_geograficos = self.analise_geografica()
        self.analise_sessoes()
        self.analise_covid_impacto()
        
        # Salva resumos em CSV
        print("\n💾 Salvando relatórios em CSV...")
        
        # Top filmes
        top_filmes.to_csv('top_filmes_bilheteria.csv', index=False, encoding='utf-8')
        print("   ✅ top_filmes_bilheteria.csv")
        
        # Top exibidoras
        top_exibidoras.to_csv('top_exibidoras_bilheteria.csv', encoding='utf-8')
        print("   ✅ top_exibidoras_bilheteria.csv")
        
        # Dados geográficos
        dados_geograficos[0].to_csv('publico_por_estado.csv', encoding='utf-8')
        dados_geograficos[1].to_csv('publico_por_municipio.csv', index=False, encoding='utf-8')
        print("   ✅ publico_por_estado.csv")
        print("   ✅ publico_por_municipio.csv")
        
        # Resumo estatístico
        resumo = {
            'Métrica': [
                'Total de Registros',
                'Período Analisado',
                'Público Total',
                'Filmes Únicos',
                'Exibidoras Únicas',
                'Salas Únicas',
                'Municípios',
                'Estados',
                'Público Médio por Sessão',
                'Sessões sem Público (%)'
            ],
            'Valor': [
                f"{len(self.df):,}",
                f"{self.df['ANO'].min()} - {self.df['ANO'].max()}",
                f"{self.df['PUBLICO'].sum():,}",
                f"{self.df['TITULO_ORIGINAL'].nunique():,}",
                f"{self.df['RAZAO_SOCIAL_EXIBIDORA'].nunique():,}",
                f"{self.df['NOME_SALA'].nunique():,}",
                f"{self.df['MUNICIPIO_SALA_COMPLEXO'].nunique():,}",
                f"{self.df['UF_SALA_COMPLEXO'].nunique():,}",
                f"{self.df['PUBLICO'].mean():.1f}",
                f"{(self.df['PUBLICO'] == 0).sum() / len(self.df) * 100:.1f}%"
            ]
        }
        
        pd.DataFrame(resumo).to_csv('resumo_estatistico.csv', index=False, encoding='utf-8')
        print("   ✅ resumo_estatistico.csv")
        
        print("\n🎉 Análise completa finalizada!")
        print("📊 Todos os gráficos foram exibidos e arquivos CSV foram salvos no diretório atual.")

def main():
    """Função principal"""
    # Caminho para os dados
    caminho_dados = r"c:\Users\Vinicius Mello\OneDrive\Mestrado\KDD\dinamica da aula 05-09\dataset ANCINE\bilheteria-diaria-obras-por-exibidoras-csv"
    
    print("🎬 ANÁLISE DE DADOS DA BILHETERIA ANCINE")
    print("="*50)
    print("Este script realiza uma análise exploratória completa dos dados")
    print("de bilheteria diária de obras cinematográficas por exibidoras.")
    print("="*50)
    
    # Pergunta se o usuário quer carregar todos os dados ou uma amostra
    resposta = input("\n❓ Carregar todos os dados? (s/n) [Recomendado: n para primeira execução]: ").lower().strip()
    
    # Inicializa a análise
    analise = AnaliseBilheteriaANCINE(caminho_dados)
    
    if resposta == 's':
        # Carrega todos os dados
        analise.carregar_dados(amostra=False)
    else:
        # Carrega uma amostra
        try:
            n_arquivos = int(input("📁 Quantos arquivos carregar para amostra? [padrão: 20]: ") or "20")
            analise.carregar_dados(amostra=True, n_arquivos=n_arquivos)
        except ValueError:
            print("⚠️ Número inválido. Carregando 20 arquivos...")
            analise.carregar_dados(amostra=True, n_arquivos=20)
    
    # Executa análise completa
    analise.gerar_relatorio_completo()

if __name__ == "__main__":
    main()

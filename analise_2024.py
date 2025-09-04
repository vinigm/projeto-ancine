#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Análise Otimizada - Dados ANCINE 2024
====================================

Script otimizado para análise rápida dos dados de bilheteria de 2024.
Foca em performance e visualizações claras.

Autor: Análise de Dados - KDD
Data: Setembro 2025
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import glob
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configuração de visualização
plt.style.use('default')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

def carregar_dados_2024():
    """Carrega todos os dados de 2024 de forma otimizada"""
    print("🔄 Carregando dados de 2024...")
    
    # Lista todos os arquivos da pasta dados
    arquivos_csv = glob.glob(os.path.join("dados", "*.csv"))
    print(f"📁 Encontrados {len(arquivos_csv)} arquivos")
    
    # Carrega e concatena com otimizações
    dataframes = []
    for i, arquivo in enumerate(arquivos_csv):
        try:
            # Carrega apenas as colunas necessárias para otimizar
            df_temp = pd.read_csv(arquivo, sep=';', encoding='utf-8')
            dataframes.append(df_temp)
            
            if (i + 1) % 10 == 0:
                print(f"   ✅ Processados {i + 1}/{len(arquivos_csv)} arquivos")
                
        except Exception as e:
            print(f"   ❌ Erro ao carregar {arquivo}: {e}")
    
    # Concatena todos os DataFrames
    df = pd.concat(dataframes, ignore_index=True)
    print(f"✅ Dados carregados: {len(df):,} registros")
    
    return df

def processar_dados(df):
    """Processa e limpa os dados"""
    print("🔧 Processando dados...")
    
    # Converte datas
    df['DATA_EXIBICAO'] = pd.to_datetime(df['DATA_EXIBICAO'], format='%d/%m/%Y', errors='coerce')
    df['PUBLICO'] = pd.to_numeric(df['PUBLICO'], errors='coerce')
    
    # Remove registros com dados inválidos
    df = df.dropna(subset=['DATA_EXIBICAO', 'PUBLICO'])
    
    # Cria colunas auxiliares
    df['ANO'] = df['DATA_EXIBICAO'].dt.year
    df['MES'] = df['DATA_EXIBICAO'].dt.month
    df['DIA_SEMANA'] = df['DATA_EXIBICAO'].dt.day_name()
    df['TRIMESTRE'] = ((df['MES'] - 1) // 3) + 1
    
    # Converte hora da sessão
    df['SESSAO'] = pd.to_datetime(df['SESSAO'], format='%d/%m/%Y %H:%M:%S', errors='coerce')
    df['HORA_SESSAO'] = df['SESSAO'].dt.hour
    
    print(f"✅ Dados processados: {len(df):,} registros válidos")
    return df

def estatisticas_gerais(df):
    """Mostra estatísticas gerais"""
    print("\n" + "="*60)
    print("📊 ESTATÍSTICAS GERAIS - ANO 2024")
    print("="*60)
    
    publico_total = df['PUBLICO'].sum()
    sessoes_total = len(df)
    filmes_unicos = df['TITULO_ORIGINAL'].nunique()
    exibidoras_unicas = df['RAZAO_SOCIAL_EXIBIDORA'].nunique()
    salas_unicas = df['NOME_SALA'].nunique()
    estados = df['UF_SALA_COMPLEXO'].nunique()
    municipios = df['MUNICIPIO_SALA_COMPLEXO'].nunique()
    
    print(f"👥 Público total: {publico_total:,} pessoas")
    print(f"🎭 Total de sessões: {sessoes_total:,}")
    print(f"🎬 Filmes únicos: {filmes_unicos:,}")
    print(f"🏢 Exibidoras: {exibidoras_unicas:,}")
    print(f"🎪 Salas de cinema: {salas_unicas:,}")
    print(f"🗺️ Estados: {estados}")
    print(f"🏙️ Municípios: {municipios:,}")
    print(f"📈 Público médio por sessão: {df['PUBLICO'].mean():.1f}")
    print(f"🚫 Sessões vazias: {(df['PUBLICO'] == 0).sum():,} ({(df['PUBLICO'] == 0).mean()*100:.1f}%)")

def analise_temporal_2024(df):
    """Análise temporal focada em 2024"""
    print("\n" + "="*60)
    print("📅 ANÁLISE TEMPORAL 2024")
    print("="*60)
    
    # Público por mês
    publico_mensal = df.groupby('MES')['PUBLICO'].agg(['sum', 'count', 'mean']).round(1)
    publico_mensal.columns = ['Público Total', 'Sessões', 'Público Médio']
    
    print("\n📊 Público por Mês (2024):")
    meses_nomes = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 
                   'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
    
    for mes in publico_mensal.index:
        row = publico_mensal.loc[mes]
        print(f"{meses_nomes[mes-1]:>3}: {row['Público Total']:>10,.0f} pessoas | {row['Sessões']:>8,.0f} sessões | Média: {row['Público Médio']:>5.1f}")
    
    # Visualizações
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # 1. Público por mês
    publico_mensal['Público Total'].plot(kind='bar', ax=axes[0,0], color='skyblue')
    axes[0,0].set_title('Público Total por Mês - 2024')
    axes[0,0].set_xlabel('Mês')
    axes[0,0].set_ylabel('Público')
    axes[0,0].set_xticklabels([meses_nomes[i-1] for i in publico_mensal.index], rotation=45)
    
    # 2. Público por dia da semana
    publico_dia_semana = df.groupby('DIA_SEMANA')['PUBLICO'].mean()
    ordem_dias = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    publico_dia_semana = publico_dia_semana.reindex([d for d in ordem_dias if d in publico_dia_semana.index])
    
    publico_dia_semana.plot(kind='bar', ax=axes[0,1], color='lightcoral')
    axes[0,1].set_title('Público Médio por Dia da Semana')
    axes[0,1].set_ylabel('Público Médio')
    axes[0,1].set_xticklabels(['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sab', 'Dom'], rotation=45)
    
    # 3. Público por trimestre
    publico_trimestre = df.groupby('TRIMESTRE')['PUBLICO'].sum()
    publico_trimestre.plot(kind='bar', ax=axes[1,0], color='lightgreen')
    axes[1,0].set_title('Público Total por Trimestre - 2024')
    axes[1,0].set_xlabel('Trimestre')
    axes[1,0].set_ylabel('Público Total')
    axes[1,0].set_xticklabels(['Q1', 'Q2', 'Q3', 'Q4'], rotation=0)
    
    # 4. Evolução mensal com linha de tendência
    publico_mensal['Público Total'].plot(kind='line', ax=axes[1,1], marker='o', color='purple', linewidth=2)
    axes[1,1].set_title('Tendência Mensal de Público - 2024')
    axes[1,1].set_xlabel('Mês')
    axes[1,1].set_ylabel('Público Total')
    axes[1,1].set_xticks(range(1, 13))
    axes[1,1].set_xticklabels(meses_nomes, rotation=45)
    axes[1,1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()

def top_filmes_2024(df, top_n=15):
    """Análise dos filmes mais populares em 2024"""
    print("\n" + "="*60)
    print("🎬 TOP FILMES 2024")
    print("="*60)
    
    # Top filmes por público
    top_filmes = df.groupby('TITULO_BRASIL')['PUBLICO'].agg(['sum', 'count']).round(0)
    top_filmes.columns = ['Público Total', 'Sessões']
    top_filmes = top_filmes.sort_values('Público Total', ascending=False).head(top_n)
    
    print(f"\n🏆 Top {top_n} Filmes por Público Total:")
    for i, (filme, row) in enumerate(top_filmes.iterrows(), 1):
        print(f"{i:2d}. {filme[:50]:<50} | {row['Público Total']:>8,.0f} pessoas | {row['Sessões']:>6,.0f} sessões")
    
    # Análise por país de origem
    print(f"\n🌍 Público por País de Origem:")
    publico_pais = df.groupby('PAIS_OBRA')['PUBLICO'].sum().sort_values(ascending=False).head(8)
    for pais, publico in publico_pais.items():
        print(f"   {pais:<20}: {publico:>10,} pessoas")
    
    # Visualização
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # Top 10 filmes
    top_10_filmes = top_filmes.head(10)
    top_10_filmes['Público Total'].plot(kind='barh', ax=axes[0,0])
    axes[0,0].set_title('Top 10 Filmes por Público - 2024')
    axes[0,0].set_xlabel('Público Total')
    
    # Países de origem
    publico_pais.plot(kind='pie', ax=axes[0,1], autopct='%1.1f%%')
    axes[0,1].set_title('Público por País de Origem')
    axes[0,1].set_ylabel('')
    
    # Distribuição de público por sessão
    df['PUBLICO'].hist(bins=50, ax=axes[1,0], alpha=0.7, color='orange')
    axes[1,0].set_title('Distribuição de Público por Sessão')
    axes[1,0].set_xlabel('Público por Sessão')
    axes[1,0].set_ylabel('Frequência')
    axes[1,0].set_xlim(0, 300)
    
    # Top exibidoras
    top_exibidoras = df.groupby('RAZAO_SOCIAL_EXIBIDORA')['PUBLICO'].sum().nlargest(8)
    top_exibidoras.plot(kind='bar', ax=axes[1,1], color='lightblue')
    axes[1,1].set_title('Top 8 Exibidoras por Público - 2024')
    axes[1,1].set_ylabel('Público Total')
    axes[1,1].tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.show()
    
    return top_filmes

def analise_geografica_2024(df):
    """Análise geográfica dos dados de 2024"""
    print("\n" + "="*60)
    print("🗺️ ANÁLISE GEOGRÁFICA 2024")
    print("="*60)
    
    # Top estados
    publico_estado = df.groupby('UF_SALA_COMPLEXO')['PUBLICO'].agg(['sum', 'count']).round(0)
    publico_estado.columns = ['Público Total', 'Sessões']
    publico_estado = publico_estado.sort_values('Público Total', ascending=False)
    
    print(f"\n🏆 Público por Estado (Top 10):")
    for i, (estado, row) in enumerate(publico_estado.head(10).iterrows(), 1):
        print(f"{i:2d}. {estado} | {row['Público Total']:>10,} pessoas | {row['Sessões']:>8,} sessões")
    
    # Top municípios
    publico_municipio = df.groupby(['MUNICIPIO_SALA_COMPLEXO', 'UF_SALA_COMPLEXO'])['PUBLICO'].sum().reset_index()
    publico_municipio.columns = ['Município', 'UF', 'Público Total']
    publico_municipio = publico_municipio.sort_values('Público Total', ascending=False).head(10)
    
    print(f"\n🏙️ Top 10 Municípios:")
    for i, row in publico_municipio.iterrows():
        print(f"{i+1:2d}. {row['Município']:<25} ({row['UF']}) | {row['Público Total']:>10,} pessoas")
    
    # Visualização
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    
    # Estados
    publico_estado.head(10)['Público Total'].plot(kind='barh', ax=axes[0])
    axes[0].set_title('Top 10 Estados por Público - 2024')
    axes[0].set_xlabel('Público Total')
    
    # Distribuição regional (aproximada)
    regioes_aproximadas = {
        'SP': 'Sudeste', 'RJ': 'Sudeste', 'MG': 'Sudeste', 'ES': 'Sudeste',
        'RS': 'Sul', 'SC': 'Sul', 'PR': 'Sul',
        'GO': 'Centro-Oeste', 'MT': 'Centro-Oeste', 'MS': 'Centro-Oeste', 'DF': 'Centro-Oeste',
        'BA': 'Nordeste', 'PE': 'Nordeste', 'CE': 'Nordeste', 'RN': 'Nordeste', 
        'PB': 'Nordeste', 'AL': 'Nordeste', 'SE': 'Nordeste', 'PI': 'Nordeste', 'MA': 'Nordeste',
        'AM': 'Norte', 'PA': 'Norte', 'RO': 'Norte', 'AC': 'Norte', 'RR': 'Norte', 'AP': 'Norte', 'TO': 'Norte'
    }
    
    df['REGIAO'] = df['UF_SALA_COMPLEXO'].map(regioes_aproximadas)
    publico_regiao = df.groupby('REGIAO')['PUBLICO'].sum().sort_values(ascending=False)
    
    publico_regiao.plot(kind='pie', ax=axes[1], autopct='%1.1f%%')
    axes[1].set_title('Distribuição de Público por Região - 2024')
    axes[1].set_ylabel('')
    
    plt.tight_layout()
    plt.show()

def salvar_relatorios(df, top_filmes):
    """Salva relatórios em CSV"""
    print("\n💾 Salvando relatórios...")
    
    # Resumo geral
    resumo = {
        'Métrica': [
            'Período Analisado',
            'Total de Registros',
            'Público Total',
            'Filmes Únicos',
            'Exibidoras Únicas',
            'Salas Únicas',
            'Estados',
            'Municípios',
            'Público Médio/Sessão',
            'Sessões Vazias (%)',
            'Filme Mais Popular'
        ],
        'Valor': [
            '2024',
            f"{len(df):,}",
            f"{df['PUBLICO'].sum():,}",
            f"{df['TITULO_ORIGINAL'].nunique():,}",
            f"{df['RAZAO_SOCIAL_EXIBIDORA'].nunique():,}",
            f"{df['NOME_SALA'].nunique():,}",
            f"{df['UF_SALA_COMPLEXO'].nunique():,}",
            f"{df['MUNICIPIO_SALA_COMPLEXO'].nunique():,}",
            f"{df['PUBLICO'].mean():.1f}",
            f"{(df['PUBLICO'] == 0).mean()*100:.1f}%",
            top_filmes.index[0] if len(top_filmes) > 0 else 'N/A'
        ]
    }
    
    pd.DataFrame(resumo).to_csv('resumo_2024.csv', index=False, encoding='utf-8')
    
    # Top filmes
    top_filmes.to_csv('top_filmes_2024.csv', encoding='utf-8')
    
    # Público mensal
    publico_mensal = df.groupby('MES')['PUBLICO'].agg(['sum', 'count', 'mean'])
    publico_mensal.to_csv('publico_mensal_2024.csv', encoding='utf-8')
    
    # Top exibidoras
    top_exibidoras = df.groupby('RAZAO_SOCIAL_EXIBIDORA')['PUBLICO'].agg(['sum', 'count', 'mean']).sort_values('sum', ascending=False)
    top_exibidoras.to_csv('top_exibidoras_2024.csv', encoding='utf-8')
    
    print("   ✅ resumo_2024.csv")
    print("   ✅ top_filmes_2024.csv")
    print("   ✅ publico_mensal_2024.csv")
    print("   ✅ top_exibidoras_2024.csv")

def main():
    """Função principal"""
    print("🎬 ANÁLISE OTIMIZADA - DADOS ANCINE 2024")
    print("="*50)
    print("Análise focada nos dados de bilheteria de 2024")
    print("Otimizada para performance e clareza")
    print("="*50)
    
    # Carrega e processa dados
    df = carregar_dados_2024()
    df = processar_dados(df)
    
    # Executa análises
    estatisticas_gerais(df)
    analise_temporal_2024(df)
    top_filmes = top_filmes_2024(df)
    analise_geografica_2024(df)
    
    # Salva relatórios
    salvar_relatorios(df, top_filmes)
    
    print(f"\n🎉 Análise completa finalizada!")
    print(f"📊 {len(df):,} registros de 2024 analisados")
    print(f"📁 Relatórios salvos no diretório atual")

if __name__ == "__main__":
    main()

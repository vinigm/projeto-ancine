#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Análise Completa - Dados ANCINE 2024
===================================

Análise completa dos dados de bilheteria de 2024 salvando gráficos em arquivos.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import glob
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configuração para salvar gráficos sem exibir
import matplotlib
matplotlib.use('Agg')  # Backend não-interativo

# Configuração de visualização
plt.style.use('default')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

def carregar_dados_2024():
    """Carrega todos os dados de 2024 de forma otimizada"""
    print("🔄 Carregando dados de 2024...")
    
    arquivos_csv = glob.glob(os.path.join("dados", "*.csv"))
    print(f"📁 Encontrados {len(arquivos_csv)} arquivos")
    
    dataframes = []
    for i, arquivo in enumerate(arquivos_csv):
        try:
            df_temp = pd.read_csv(arquivo, sep=';', encoding='utf-8')
            dataframes.append(df_temp)
            
            if (i + 1) % 10 == 0:
                print(f"   ✅ Processados {i + 1}/{len(arquivos_csv)} arquivos")
                
        except Exception as e:
            print(f"   ❌ Erro ao carregar {arquivo}: {e}")
    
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
    
    print(f"✅ Dados processados: {len(df):,} registros válidos")
    return df

def estatisticas_gerais(df):
    """Gera estatísticas gerais e salva relatório"""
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
    
    stats = {
        'Público total': f"{publico_total:,} pessoas",
        'Total de sessões': f"{sessoes_total:,}",
        'Filmes únicos': f"{filmes_unicos:,}",
        'Exibidoras': f"{exibidoras_unicas:,}",
        'Salas de cinema': f"{salas_unicas:,}",
        'Estados': f"{estados}",
        'Municípios': f"{municipios:,}",
        'Público médio por sessão': f"{df['PUBLICO'].mean():.1f}",
        'Sessões vazias (%)': f"{(df['PUBLICO'] == 0).mean()*100:.1f}%"
    }
    
    for key, value in stats.items():
        print(f"📈 {key}: {value}")
    
    return stats

def analise_temporal_2024(df):
    """Análise temporal com gráficos salvos"""
    print("\n" + "="*60)
    print("📅 ANÁLISE TEMPORAL 2024")
    print("="*60)
    
    # Público por mês
    publico_mensal = df.groupby('MES')['PUBLICO'].agg(['sum', 'count', 'mean']).round(1)
    publico_mensal.columns = ['Público Total', 'Sessões', 'Público Médio']
    
    meses_nomes = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 
                   'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
    
    print("\n📊 Público por Mês (2024):")
    for mes in publico_mensal.index:
        row = publico_mensal.loc[mes]
        print(f"{meses_nomes[mes-1]:>3}: {row['Público Total']:>12,.0f} pessoas | {row['Sessões']:>8,.0f} sessões | Média: {row['Público Médio']:>5.1f}")
    
    # Identifica melhores e piores meses
    melhor_mes = publico_mensal['Público Total'].idxmax()
    pior_mes = publico_mensal['Público Total'].idxmin()
    
    print(f"\n🏆 Melhor mês: {meses_nomes[melhor_mes-1]} ({publico_mensal.loc[melhor_mes, 'Público Total']:,.0f} pessoas)")
    print(f"📉 Pior mês: {meses_nomes[pior_mes-1]} ({publico_mensal.loc[pior_mes, 'Público Total']:,.0f} pessoas)")
    
    # Cria visualizações
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # 1. Público por mês
    publico_mensal['Público Total'].plot(kind='bar', ax=axes[0,0], color='skyblue')
    axes[0,0].set_title('Público Total por Mês - 2024', fontsize=14, fontweight='bold')
    axes[0,0].set_xlabel('Mês')
    axes[0,0].set_ylabel('Público (milhões)')
    axes[0,0].set_xticklabels([meses_nomes[i-1] for i in publico_mensal.index], rotation=45)
    
    # 2. Público por trimestre
    publico_trimestre = df.groupby('TRIMESTRE')['PUBLICO'].sum()
    publico_trimestre.plot(kind='bar', ax=axes[0,1], color='lightgreen')
    axes[0,1].set_title('Público Total por Trimestre - 2024', fontsize=14, fontweight='bold')
    axes[0,1].set_xlabel('Trimestre')
    axes[0,1].set_ylabel('Público')
    axes[0,1].set_xticklabels(['Q1', 'Q2', 'Q3', 'Q4'], rotation=0)
    
    # 3. Evolução mensal
    publico_mensal['Público Total'].plot(kind='line', ax=axes[1,0], marker='o', color='purple', linewidth=2)
    axes[1,0].set_title('Tendência Mensal de Público - 2024', fontsize=14, fontweight='bold')
    axes[1,0].set_xlabel('Mês')
    axes[1,0].set_ylabel('Público Total')
    axes[1,0].set_xticks(range(1, 13))
    axes[1,0].set_xticklabels(meses_nomes, rotation=45)
    axes[1,0].grid(True, alpha=0.3)
    
    # 4. Público médio por sessão
    publico_mensal['Público Médio'].plot(kind='bar', ax=axes[1,1], color='orange')
    axes[1,1].set_title('Público Médio por Sessão - Mensal', fontsize=14, fontweight='bold')
    axes[1,1].set_xlabel('Mês')
    axes[1,1].set_ylabel('Público Médio')
    axes[1,1].set_xticklabels([meses_nomes[i-1] for i in publico_mensal.index], rotation=45)
    
    plt.tight_layout()
    plt.savefig('analise_temporal_2024.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print("💾 Gráfico salvo: analise_temporal_2024.png")
    return publico_mensal

def top_filmes_2024(df, top_n=20):
    """Análise dos filmes mais populares"""
    print(f"\n🎬 TOP {top_n} FILMES 2024")
    print("="*60)
    
    # Top filmes por público
    top_filmes = df.groupby('TITULO_BRASIL')['PUBLICO'].agg(['sum', 'count']).round(0)
    top_filmes.columns = ['Público Total', 'Sessões']
    top_filmes = top_filmes.sort_values('Público Total', ascending=False).head(top_n)
    
    print(f"\n🏆 Top {top_n} Filmes por Público Total:")
    for i, (filme, row) in enumerate(top_filmes.iterrows(), 1):
        filme_truncado = filme[:45] + "..." if len(filme) > 45 else filme
        print(f"{i:2d}. {filme_truncado:<48} | {row['Público Total']:>10,.0f} | {row['Sessões']:>7,.0f} sessões")
    
    # Análise por país de origem
    publico_pais = df.groupby('PAIS_OBRA')['PUBLICO'].sum().sort_values(ascending=False).head(10)
    print(f"\n🌍 Público por País de Origem (Top 10):")
    for i, (pais, publico) in enumerate(publico_pais.items(), 1):
        participacao = (publico / df['PUBLICO'].sum()) * 100
        print(f"{i:2d}. {pais:<20}: {publico:>12,} pessoas ({participacao:>5.1f}%)")
    
    # Cria visualizações
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Top 15 filmes
    top_15_filmes = top_filmes.head(15)
    top_15_filmes['Público Total'].plot(kind='barh', ax=axes[0,0])
    axes[0,0].set_title('Top 15 Filmes por Público - 2024', fontsize=14, fontweight='bold')
    axes[0,0].set_xlabel('Público Total (milhões)')
    
    # Países de origem
    publico_pais_top8 = publico_pais.head(8)
    publico_pais_top8.plot(kind='pie', ax=axes[0,1], autopct='%1.1f%%')
    axes[0,1].set_title('Público por País de Origem', fontsize=14, fontweight='bold')
    axes[0,1].set_ylabel('')
    
    # Distribuição de público por sessão
    df_sample = df.sample(n=min(50000, len(df)))  # Amostra para melhor performance
    df_sample['PUBLICO'].hist(bins=50, ax=axes[1,0], alpha=0.7, color='orange')
    axes[1,0].set_title('Distribuição de Público por Sessão', fontsize=14, fontweight='bold')
    axes[1,0].set_xlabel('Público por Sessão')
    axes[1,0].set_ylabel('Frequência')
    axes[1,0].set_xlim(0, 200)
    
    # Filmes por mês
    filmes_mes = df.groupby('MES')['TITULO_ORIGINAL'].nunique()
    meses_nomes = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 
                   'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
    
    filmes_mes.plot(kind='bar', ax=axes[1,1], color='lightcoral')
    axes[1,1].set_title('Número de Filmes Únicos por Mês', fontsize=14, fontweight='bold')
    axes[1,1].set_ylabel('Filmes Únicos')
    axes[1,1].set_xticklabels([meses_nomes[i-1] for i in filmes_mes.index], rotation=45)
    
    plt.tight_layout()
    plt.savefig('analise_filmes_2024.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print("💾 Gráfico salvo: analise_filmes_2024.png")
    return top_filmes

def analise_geografica_2024(df):
    """Análise geográfica com visualizações"""
    print("\n🗺️ ANÁLISE GEOGRÁFICA 2024")
    print("="*60)
    
    # Top estados
    publico_estado = df.groupby('UF_SALA_COMPLEXO')['PUBLICO'].agg(['sum', 'count']).round(0)
    publico_estado.columns = ['Público Total', 'Sessões']
    publico_estado = publico_estado.sort_values('Público Total', ascending=False)
    
    print(f"\n🏆 Público por Estado (Top 15):")
    for i, (estado, row) in enumerate(publico_estado.head(15).iterrows(), 1):
        participacao = (row['Público Total'] / df['PUBLICO'].sum()) * 100
        print(f"{i:2d}. {estado} | {row['Público Total']:>12,} pessoas ({participacao:>5.1f}%) | {row['Sessões']:>8,} sessões")
    
    # Top municípios
    publico_municipio = df.groupby(['MUNICIPIO_SALA_COMPLEXO', 'UF_SALA_COMPLEXO'])['PUBLICO'].sum().reset_index()
    publico_municipio.columns = ['Município', 'UF', 'Público Total']
    publico_municipio = publico_municipio.sort_values('Público Total', ascending=False).head(15)
    
    print(f"\n🏙️ Top 15 Municípios:")
    for i, row in publico_municipio.iterrows():
        participacao = (row['Público Total'] / df['PUBLICO'].sum()) * 100
        print(f"{i+1:2d}. {row['Município']:<25} ({row['UF']}) | {row['Público Total']:>10,} ({participacao:>5.1f}%)")
    
    # Análise regional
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
    
    print(f"\n🌎 Público por Região:")
    for regiao, publico in publico_regiao.items():
        participacao = (publico / df['PUBLICO'].sum()) * 100
        print(f"   {regiao:<15}: {publico:>12,} pessoas ({participacao:>5.1f}%)")
    
    # Visualizações
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Top 10 estados
    publico_estado.head(10)['Público Total'].plot(kind='barh', ax=axes[0,0])
    axes[0,0].set_title('Top 10 Estados por Público - 2024', fontsize=14, fontweight='bold')
    axes[0,0].set_xlabel('Público Total (milhões)')
    
    # Distribuição regional
    publico_regiao.plot(kind='pie', ax=axes[0,1], autopct='%1.1f%%')
    axes[0,1].set_title('Distribuição de Público por Região - 2024', fontsize=14, fontweight='bold')
    axes[0,1].set_ylabel('')
    
    # Top 15 municípios
    publico_municipio_chart = publico_municipio.head(10)
    publico_municipio_chart['Público Total'].plot(kind='bar', ax=axes[1,0])
    axes[1,0].set_title('Top 10 Municípios por Público', fontsize=14, fontweight='bold')
    axes[1,0].set_ylabel('Público Total')
    axes[1,0].set_xticklabels([f"{row['Município'][:15]}\n({row['UF']})" for _, row in publico_municipio_chart.iterrows()], rotation=45)
    
    # Público médio por estado (top 15)
    publico_medio_estado = df.groupby('UF_SALA_COMPLEXO')['PUBLICO'].mean().sort_values(ascending=False).head(15)
    publico_medio_estado.plot(kind='bar', ax=axes[1,1], color='lightgreen')
    axes[1,1].set_title('Público Médio por Sessão - Estados (Top 15)', fontsize=14, fontweight='bold')
    axes[1,1].set_ylabel('Público Médio por Sessão')
    axes[1,1].tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig('analise_geografica_2024.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print("💾 Gráfico salvo: analise_geografica_2024.png")
    return publico_estado, publico_regiao

def analise_exibidoras(df):
    """Análise das principais exibidoras"""
    print("\n🏢 ANÁLISE DE EXIBIDORAS")
    print("="*60)
    
    # Top exibidoras
    top_exibidoras = df.groupby('RAZAO_SOCIAL_EXIBIDORA')['PUBLICO'].agg(['sum', 'count', 'mean']).round(1)
    top_exibidoras.columns = ['Público Total', 'Sessões', 'Público Médio']
    top_exibidoras = top_exibidoras.sort_values('Público Total', ascending=False).head(15)
    
    print(f"\n🏆 Top 15 Exibidoras por Público:")
    for i, (exibidora, row) in enumerate(top_exibidoras.iterrows(), 1):
        exibidora_truncada = exibidora[:40] + "..." if len(exibidora) > 40 else exibidora
        participacao = (row['Público Total'] / df['PUBLICO'].sum()) * 100
        print(f"{i:2d}. {exibidora_truncada:<43} | {row['Público Total']:>10,.0f} ({participacao:>4.1f}%) | {row['Sessões']:>8,.0f} sessões")
    
    # Concentração de mercado
    total_publico = df['PUBLICO'].sum()
    top_5_participacao = (top_exibidoras.head(5)['Público Total'].sum() / total_publico) * 100
    top_10_participacao = (top_exibidoras.head(10)['Público Total'].sum() / total_publico) * 100
    
    print(f"\n📊 Concentração de Mercado:")
    print(f"   Top 5 exibidoras: {top_5_participacao:.1f}% do mercado")
    print(f"   Top 10 exibidoras: {top_10_participacao:.1f}% do mercado")
    
    return top_exibidoras

def salvar_relatorios_completos(df, publico_mensal, top_filmes, publico_estado, publico_regiao, top_exibidoras):
    """Salva relatórios detalhados em CSV"""
    print("\n💾 Salvando relatórios completos...")
    
    # 1. Resumo executivo
    resumo = {
        'Métrica': [
            'Período Analisado', 'Total de Registros', 'Público Total', 'Filmes Únicos',
            'Exibidoras Únicas', 'Salas Únicas', 'Estados', 'Municípios',
            'Público Médio/Sessão', 'Sessões Vazias (%)', 'Melhor Mês', 'Pior Mês',
            'Filme Mais Popular', 'Exibidora Líder', 'Estado Líder', 'Região Líder'
        ],
        'Valor': [
            '2024 (Janeiro a Dezembro)',
            f"{len(df):,}",
            f"{df['PUBLICO'].sum():,}",
            f"{df['TITULO_ORIGINAL'].nunique():,}",
            f"{df['RAZAO_SOCIAL_EXIBIDORA'].nunique():,}",
            f"{df['NOME_SALA'].nunique():,}",
            f"{df['UF_SALA_COMPLEXO'].nunique():,}",
            f"{df['MUNICIPIO_SALA_COMPLEXO'].nunique():,}",
            f"{df['PUBLICO'].mean():.1f}",
            f"{(df['PUBLICO'] == 0).mean()*100:.1f}%",
            publico_mensal['Público Total'].idxmax(),
            publico_mensal['Público Total'].idxmin(),
            top_filmes.index[0] if len(top_filmes) > 0 else 'N/A',
            top_exibidoras.index[0] if len(top_exibidoras) > 0 else 'N/A',
            publico_estado.index[0] if len(publico_estado) > 0 else 'N/A',
            publico_regiao.index[0] if len(publico_regiao) > 0 else 'N/A'
        ]
    }
    
    pd.DataFrame(resumo).to_csv('resumo_executivo_2024.csv', index=False, encoding='utf-8')
    
    # 2. Dados mensais
    publico_mensal.to_csv('publico_mensal_detalhado_2024.csv', encoding='utf-8')
    
    # 3. Top filmes
    top_filmes.to_csv('top_filmes_completo_2024.csv', encoding='utf-8')
    
    # 4. Dados geográficos
    publico_estado.to_csv('publico_por_estado_2024.csv', encoding='utf-8')
    publico_regiao.to_csv('publico_por_regiao_2024.csv', encoding='utf-8')
    
    # 5. Top exibidoras
    top_exibidoras.to_csv('top_exibidoras_completo_2024.csv', encoding='utf-8')
    
    # 6. Análise de municípios
    publico_municipio = df.groupby(['MUNICIPIO_SALA_COMPLEXO', 'UF_SALA_COMPLEXO'])['PUBLICO'].agg(['sum', 'count', 'mean']).reset_index()
    publico_municipio.columns = ['Município', 'UF', 'Público Total', 'Sessões', 'Público Médio']
    publico_municipio = publico_municipio.sort_values('Público Total', ascending=False)
    publico_municipio.to_csv('publico_por_municipio_2024.csv', index=False, encoding='utf-8')
    
    arquivos_salvos = [
        'resumo_executivo_2024.csv',
        'publico_mensal_detalhado_2024.csv', 
        'top_filmes_completo_2024.csv',
        'publico_por_estado_2024.csv',
        'publico_por_regiao_2024.csv',
        'top_exibidoras_completo_2024.csv',
        'publico_por_municipio_2024.csv'
    ]
    
    for arquivo in arquivos_salvos:
        print(f"   ✅ {arquivo}")

def main():
    """Função principal da análise"""
    print("🎬 ANÁLISE COMPLETA - DADOS ANCINE 2024")
    print("="*50)
    print("Análise abrangente dos dados de bilheteria de cinema")
    print("Dados: Janeiro a Dezembro de 2024")
    print("="*50)
    
    inicio = datetime.now()
    
    # Carrega e processa dados
    df = carregar_dados_2024()
    df = processar_dados(df)
    
    # Executa todas as análises
    stats = estatisticas_gerais(df)
    publico_mensal = analise_temporal_2024(df)
    top_filmes = top_filmes_2024(df)
    publico_estado, publico_regiao = analise_geografica_2024(df)
    top_exibidoras = analise_exibidoras(df)
    
    # Salva relatórios
    salvar_relatorios_completos(df, publico_mensal, top_filmes, publico_estado, publico_regiao, top_exibidoras)
    
    fim = datetime.now()
    tempo_execucao = (fim - inicio).total_seconds()
    
    print(f"\n🎉 ANÁLISE COMPLETA FINALIZADA!")
    print(f"⏱️ Tempo de execução: {tempo_execucao:.1f} segundos")
    print(f"📊 {len(df):,} registros analisados")
    print(f"📁 Gráficos e relatórios salvos no diretório atual")
    print(f"📈 Análise de {df['PUBLICO'].sum():,} pessoas em {len(df):,} sessões")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PROJETO: Estratégia de Investimento em Cinema Nacional - CRISP-DM
===============================================================

FASE 1: COMPREENSÃO DO NEGÓCIO
- Objetivo: Estratégia para investir R$ 200 milhões em filmes nacionais
- Perguntas: O quê produzir? Quando lançar? Onde divulgar?

FASE 2: COMPREENSÃO DOS DADOS
- Análise dos dados ANCINE 2024 para responder às perguntas de negócio
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import glob
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configuração para salvar gráficos
import matplotlib
matplotlib.use('Agg')
plt.style.use('default')
plt.rcParams['figure.figsize'] = (12, 8)

def carregar_e_preparar_dados():
    """Carrega e prepara dados para análise CRISP-DM"""
    print("🔄 FASE 2: Carregando e preparando dados...")
    
    # Carrega dados
    arquivos = glob.glob(os.path.join("dados", "*.csv"))
    print(f"📁 Encontrados {len(arquivos)} arquivos")
    
    # Carrega amostra para teste rápido (primeiros 10 arquivos)
    dataframes = []
    for arquivo in arquivos[:10]:  # Apenas primeiros 10 para teste
        try:
            df_temp = pd.read_csv(arquivo, sep=';', encoding='utf-8')
            dataframes.append(df_temp)
        except Exception as e:
            print(f"Erro: {e}")
    
    df = pd.concat(dataframes, ignore_index=True)
    print(f"✅ Dados carregados: {len(df):,} registros")
    
    # Prepara dados conforme suas especificações
    df['Data de Lançamento'] = pd.to_datetime(df['DATA_EXIBICAO'], format='%d/%m/%Y', errors='coerce')
    df['Público Total'] = pd.to_numeric(df['PUBLICO'], errors='coerce')
    df['UF de Exibição'] = df['UF_SALA_COMPLEXO']
    
    # Classifica nacionalidade
    df['Nacionalidade'] = df['PAIS_OBRA'].apply(
        lambda x: 'Brasileira' if x == 'BRASIL' else 'Estrangeira'
    )
    
    # Classifica gêneros de forma simplificada
    def classificar_genero(titulo):
        titulo = str(titulo).upper()
        if any(word in titulo for word in ['DIVERTIDA MENTE', 'MOANA', 'MALVADO FAVORITO', 'PATOS', 'GARFIELD']):
            return 'Animação'
        elif any(word in titulo for word in ['DEADPOOL', 'AQUAMAN', 'VENOM', 'GODZILLA']):
            return 'Ação'
        elif any(word in titulo for word in ['FORJA', 'ASSIM QUE ACABA']):
            return 'Drama'
        elif 'BRASIL' in df[df['TITULO_BRASIL'] == titulo]['PAIS_OBRA'].iloc[0] if len(df[df['TITULO_BRASIL'] == titulo]) > 0 else False:
            return 'Nacional'
        else:
            return 'Outros'
    
    df['Gênero'] = df['TITULO_BRASIL'].apply(classificar_genero)
    
    # Remove dados inválidos
    df = df.dropna(subset=['Data de Lançamento', 'Público Total'])
    print(f"✅ Dados preparados: {len(df):,} registros válidos")
    
    return df

def pergunta1_o_que_produzir(df):
    """PERGUNTA 1: O quê produzir? - Análise de gêneros"""
    print("\n" + "="*60)
    print("🎯 PERGUNTA 1: O QUÊ PRODUZIR?")
    print("="*60)
    
    # Agrupa por gênero e calcula público total
    generos_publico = df.groupby('Gênero')['Público Total'].agg(['sum', 'count']).round(0)
    generos_publico.columns = ['Público Total', 'Sessões']
    generos_publico = generos_publico.sort_values('Público Total', ascending=False)
    
    print("🏆 RANKING DE GÊNEROS POR PÚBLICO:")
    total_geral = generos_publico['Público Total'].sum()
    
    for i, (genero, row) in enumerate(generos_publico.iterrows(), 1):
        participacao = (row['Público Total'] / total_geral) * 100
        print(f"{i}. {genero:<15} | {row['Público Total']:>10,} pessoas ({participacao:>5.1f}%) | {row['Sessões']:>6,} sessões")
    
    # Análise específica de filmes brasileiros
    filmes_brasileiros = df[df['Nacionalidade'] == 'Brasileira']
    if len(filmes_brasileiros) > 0:
        print(f"\n🇧🇷 FILMES BRASILEIROS:")
        generos_br = filmes_brasileiros.groupby('Gênero')['Público Total'].sum().sort_values(ascending=False)
        total_br = generos_br.sum()
        print(f"   Total público brasileiro: {total_br:,} pessoas")
        
        for genero, publico in generos_br.head(5).items():
            participacao = (publico / total_br) * 100
            print(f"   • {genero}: {publico:,} pessoas ({participacao:.1f}%)")
    
    # Visualização
    plt.figure(figsize=(12, 6))
    generos_publico.head(8)['Público Total'].plot(kind='bar', color='skyblue')
    plt.title('Público Total por Gênero - Top 8', fontsize=14, fontweight='bold')
    plt.ylabel('Público Total')
    plt.xlabel('Gênero')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('generos_publico.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("💾 Gráfico salvo: generos_publico.png")
    
    # Recomendação
    top_genero = generos_publico.index[0]
    print(f"\n💡 RECOMENDAÇÃO:")
    print(f"   🎯 Investir em: {top_genero}")
    print(f"   📈 Potencial: {generos_publico.iloc[0]['Público Total']:,} pessoas")
    
    return generos_publico

def pergunta2_quando_lancar(df):
    """PERGUNTA 2: Quando lançar? - Análise de sazonalidade"""
    print("\n" + "="*60)
    print("🗓️ PERGUNTA 2: QUANDO LANÇAR?")
    print("="*60)
    
    # Extrai mês da data de lançamento
    df['Mês'] = df['Data de Lançamento'].dt.month
    
    # Agrega público por mês
    publico_mensal = df.groupby('Mês')['Público Total'].agg(['sum', 'count']).round(0)
    publico_mensal.columns = ['Público Total', 'Sessões']
    
    meses_nomes = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun',
                   'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
    
    print("📅 PÚBLICO POR MÊS:")
    for mes in publico_mensal.index:
        row = publico_mensal.loc[mes]
        print(f"{meses_nomes[mes-1]:>3}: {row['Público Total']:>10,} pessoas | {row['Sessões']:>6,} sessões")
    
    # Identifica melhor e pior mês
    melhor_mes = publico_mensal['Público Total'].idxmax()
    pior_mes = publico_mensal['Público Total'].idxmin()
    
    print(f"\n🏆 Melhor mês: {meses_nomes[melhor_mes-1]} ({publico_mensal.loc[melhor_mes, 'Público Total']:,} pessoas)")
    print(f"📉 Pior mês: {meses_nomes[pior_mes-1]} ({publico_mensal.loc[pior_mes, 'Público Total']:,} pessoas)")
    
    # Visualização
    plt.figure(figsize=(12, 6))
    publico_mensal['Público Total'].plot(kind='bar', color='purple')
    plt.title('Sazonalidade - Público por Mês', fontsize=14, fontweight='bold')
    plt.ylabel('Público Total')
    plt.xlabel('Mês')
    plt.xticks(range(len(publico_mensal)), [meses_nomes[i-1] for i in publico_mensal.index], rotation=45)
    plt.tight_layout()
    plt.savefig('sazonalidade_mensal.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("💾 Gráfico salvo: sazonalidade_mensal.png")
    
    # Recomendação
    print(f"\n💡 RECOMENDAÇÃO:")
    print(f"   🎯 Lançar em: {meses_nomes[melhor_mes-1]}")
    print(f"   📈 Aproveitar pico de: {publico_mensal.loc[melhor_mes, 'Público Total']:,} pessoas")
    print(f"   ⚠️ Evitar: {meses_nomes[pior_mes-1]}")
    
    return publico_mensal

def pergunta3_onde_divulgar(df):
    """PERGUNTA 3: Onde divulgar? - Análise geográfica"""
    print("\n" + "="*60)
    print("🗺️ PERGUNTA 3: ONDE DIVULGAR?")
    print("="*60)
    
    # Agrega por UF de exibição
    publico_uf = df.groupby('UF de Exibição')['Público Total'].agg(['sum', 'count']).round(0)
    publico_uf.columns = ['Público Total', 'Sessões']
    publico_uf = publico_uf.sort_values('Público Total', ascending=False)
    
    total_publico = publico_uf['Público Total'].sum()
    
    print("🏆 RANKING DE ESTADOS:")
    for i, (uf, row) in enumerate(publico_uf.head(15).iterrows(), 1):
        participacao = (row['Público Total'] / total_publico) * 100
        print(f"{i:2d}. {uf} | {row['Público Total']:>10,} pessoas ({participacao:>5.1f}%) | {row['Sessões']:>6,} sessões")
    
    # Concentração de mercado
    top5_publico = publico_uf.head(5)['Público Total'].sum()
    concentracao = (top5_publico / total_publico) * 100
    
    print(f"\n📊 CONCENTRAÇÃO:")
    print(f"   Top 5 estados: {concentracao:.1f}% do mercado")
    print(f"   Valor: {top5_publico:,} pessoas")
    
    # Visualização
    plt.figure(figsize=(12, 8))
    publico_uf.head(10)['Público Total'].plot(kind='barh', color='lightgreen')
    plt.title('Top 10 Estados por Público Total', fontsize=14, fontweight='bold')
    plt.xlabel('Público Total')
    plt.ylabel('Estado')
    plt.tight_layout()
    plt.savefig('ranking_estados.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("💾 Gráfico salvo: ranking_estados.png")
    
    # Recomendação
    print(f"\n💡 RECOMENDAÇÃO:")
    print(f"   🎯 Foco primário: {publico_uf.index[0]} ({(publico_uf.iloc[0]['Público Total']/total_publico)*100:.1f}% do mercado)")
    print(f"   🥈 Foco secundário: {publico_uf.index[1]}")
    print(f"   💰 Estratégia: 70% do budget nos top 5 estados")
    
    return publico_uf

def analise_nacional_vs_estrangeiro(df):
    """Análise comparativa: filmes brasileiros vs estrangeiros"""
    print("\n" + "="*60)
    print("🇧🇷 NACIONAL vs ESTRANGEIRO")
    print("="*60)
    
    # Comparação por nacionalidade
    comparacao = df.groupby('Nacionalidade')['Público Total'].agg(['sum', 'count']).round(0)
    comparacao.columns = ['Público Total', 'Sessões']
    
    total_geral = comparacao['Público Total'].sum()
    
    print("📊 COMPARAÇÃO:")
    for nacionalidade, row in comparacao.iterrows():
        participacao = (row['Público Total'] / total_geral) * 100
        print(f"   {nacionalidade:<12}: {row['Público Total']:>10,} pessoas ({participacao:>5.1f}%) | {row['Sessões']:>6,} sessões")
    
    # Análise de oportunidade
    if 'Brasileira' in comparacao.index:
        market_share_br = (comparacao.loc['Brasileira', 'Público Total'] / total_geral) * 100
        print(f"\n💰 OPORTUNIDADE:")
        print(f"   Market share nacional: {market_share_br:.1f}%")
        print(f"   Potencial de crescimento: {100 - market_share_br:.1f}%")
        
        # Análise de viabilidade do investimento
        investimento = 200_000_000  # R$ 200 milhões
        ticket_medio = 20  # R$ 20 por ingresso
        publico_necessario = investimento / ticket_medio
        
        publico_nacional = comparacao.loc['Brasileira', 'Público Total']
        percentual_necessario = (publico_necessario / publico_nacional) * 100
        
        print(f"\n🎯 VIABILIDADE:")
        print(f"   Investimento: R$ {investimento:,}")
        print(f"   Público necessário: {publico_necessario:,.0f} pessoas")
        print(f"   % do mercado nacional: {percentual_necessario:.1f}%")
        
        if percentual_necessario <= 100:
            print(f"   ✅ VIÁVEL: Mercado tem capacidade")
        else:
            print(f"   ⚠️ DESAFIO: Necessário expandir mercado")
    
    return comparacao

def gerar_relatorio_final(generos, sazonalidade, geografia, comparacao):
    """Gera relatório executivo final"""
    print("\n" + "="*60)
    print("📋 RELATÓRIO EXECUTIVO")
    print("="*60)
    
    # Extrai insights principais
    top_genero = generos.index[0]
    melhor_mes = sazonalidade['Público Total'].idxmax()
    top_estado = geografia.index[0]
    
    meses_nomes = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun',
                   'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
    
    if 'Brasileira' in comparacao.index:
        market_share = (comparacao.loc['Brasileira', 'Público Total'] / comparacao['Público Total'].sum()) * 100
    else:
        market_share = 0
    
    print("🎯 ESTRATÉGIA DE INVESTIMENTO - R$ 200 MILHÕES")
    print()
    print("1️⃣ O QUÊ PRODUZIR:")
    print(f"   • Gênero: {top_genero}")
    print(f"   • Potencial: {generos.iloc[0]['Público Total']:,} pessoas")
    print()
    
    print("2️⃣ QUANDO LANÇAR:")
    print(f"   • Mês ideal: {meses_nomes[melhor_mes-1]}")
    print(f"   • Público histórico: {sazonalidade.loc[melhor_mes, 'Público Total']:,}")
    print()
    
    print("3️⃣ ONDE DIVULGAR:")
    print(f"   • Estado prioritário: {top_estado}")
    print(f"   • Participação: {(geografia.iloc[0]['Público Total']/geografia['Público Total'].sum())*100:.1f}%")
    print()
    
    print("📊 CONTEXTO DE MERCADO:")
    print(f"   • Market share nacional: {market_share:.1f}%")
    print(f"   • Público total analisado: {comparacao['Público Total'].sum():,}")
    
    # Salva relatório
    relatorio = {
        'Pergunta': ['O quê produzir?', 'Quando lançar?', 'Onde divulgar?', 'Market Share Nacional'],
        'Resposta': [top_genero, meses_nomes[melhor_mes-1], top_estado, f"{market_share:.1f}%"],
        'Métrica': [
            f"{generos.iloc[0]['Público Total']:,} pessoas",
            f"{sazonalidade.loc[melhor_mes, 'Público Total']:,} pessoas",
            f"{(geografia.iloc[0]['Público Total']/geografia['Público Total'].sum())*100:.1f}% do mercado",
            f"{comparacao.loc['Brasileira', 'Público Total'] if 'Brasileira' in comparacao.index else 0:,} pessoas"
        ]
    }
    
    pd.DataFrame(relatorio).to_csv('relatorio_crisp_dm.csv', index=False, encoding='utf-8')
    print("\n💾 Relatório salvo: relatorio_crisp_dm.csv")

def main():
    """Função principal - Executa análise CRISP-DM completa"""
    print("🎬 PROJETO: ESTRATÉGIA DE INVESTIMENTO EM CINEMA NACIONAL")
    print("📊 METODOLOGIA: CRISP-DM (Fases 1 e 2)")
    print("="*65)
    print()
    print("🎯 FASE 1 - COMPREENSÃO DO NEGÓCIO:")
    print("   • Objetivo: Investir R$ 200 milhões em filmes nacionais")
    print("   • Perguntas: O quê? Quando? Onde?")
    print("   • Base: Dados ANCINE 2024")
    
    inicio = datetime.now()
    
    # Executa análises
    df = carregar_e_preparar_dados()
    generos = pergunta1_o_que_produzir(df)
    sazonalidade = pergunta2_quando_lancar(df)
    geografia = pergunta3_onde_divulgar(df)
    comparacao = analise_nacional_vs_estrangeiro(df)
    gerar_relatorio_final(generos, sazonalidade, geografia, comparacao)
    
    fim = datetime.now()
    tempo = (fim - inicio).total_seconds()
    
    print(f"\n🎉 ANÁLISE CONCLUÍDA!")
    print(f"⏱️ Tempo: {tempo:.1f} segundos")
    print(f"📊 Registros analisados: {len(df):,}")
    print(f"📁 Arquivos gerados:")
    print("   • generos_publico.png")
    print("   • sazonalidade_mensal.png")
    print("   • ranking_estados.png")
    print("   • relatorio_crisp_dm.csv")

if __name__ == "__main__":
    main()

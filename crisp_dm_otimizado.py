#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PROJETO: Estratégia de Investimento em Cinema Nacional - CRISP-DM OTIMIZADO
========================================================================

OTIMIZAÇÃO: Amostragem estratificada por mês (100k registros/mês)
- Total: ~1.2M registros (vs 4.3M originais)
- Mantém representatividade temporal
- Execução ~70% mais rápida

FASE 1: COMPREENSÃO DO NEGÓCIO
- Objetivo: Estratégia para investir R$ 200 milhões em filmes nacionais
- Perguntas: O quê produzir? Quando lançar? Onde divulgar?

FASE 2: COMPREENSÃO DOS DADOS
- Análise dos dados ANCINE 2024 com amostragem otimizada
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

def carregar_dados_otimizado():
    """Carrega dados com amostragem estratificada por mês"""
    print("🚀 CARREGAMENTO OTIMIZADO - Amostragem por Mês")
    print("="*60)
    print("📊 Estratégia: 100k registros por mês para manter representatividade")
    
    # Carrega todos os arquivos
    arquivos = glob.glob(os.path.join("dados", "*.csv"))
    print(f"📁 Encontrados {len(arquivos)} arquivos")
    
    # Organiza arquivos por mês
    arquivos_por_mes = {}
    for arquivo in arquivos:
        # Extrai ano-mês do nome do arquivo (ex: 2024-01)
        nome = os.path.basename(arquivo)
        if '2024' in nome:
            try:
                # Formato: bilheteria-diaria-obras-por-exibidoras-2024-01-s01.csv
                partes = nome.split('-')
                ano_mes = f"{partes[5]}-{partes[6]}"  # 2024-01
                
                if ano_mes not in arquivos_por_mes:
                    arquivos_por_mes[ano_mes] = []
                arquivos_por_mes[ano_mes].append(arquivo)
            except:
                continue
    
    print(f"📅 Meses identificados: {len(arquivos_por_mes)}")
    
    # Carrega amostra de cada mês
    amostras_mensais = []
    total_registros = 0
    
    for mes, arquivos_mes in sorted(arquivos_por_mes.items()):
        print(f"   📊 Processando {mes}...")
        
        # Carrega todos os arquivos do mês
        df_mes = []
        for arquivo in arquivos_mes:
            try:
                df_temp = pd.read_csv(arquivo, sep=';', encoding='utf-8')
                df_mes.append(df_temp)
            except Exception as e:
                print(f"      ❌ Erro em {arquivo}: {e}")
        
        if df_mes:
            # Concatena dados do mês
            df_mes_completo = pd.concat(df_mes, ignore_index=True)
            registros_mes = len(df_mes_completo)
            
            # Amostra 100k registros (ou todos se for menor)
            amostra_size = min(100000, registros_mes)
            df_amostra = df_mes_completo.sample(n=amostra_size, random_state=42)
            
            amostras_mensais.append(df_amostra)
            total_registros += len(df_amostra)
            
            print(f"      ✅ {registros_mes:,} → {len(df_amostra):,} registros")
    
    # Concatena todas as amostras
    df_final = pd.concat(amostras_mensais, ignore_index=True)
    
    print(f"🎯 RESULTADO DA OTIMIZAÇÃO:")
    print(f"   📊 Total de registros: {total_registros:,}")
    print(f"   ⚡ Redução: ~{((4_300_000 - total_registros) / 4_300_000) * 100:.0f}%")
    print(f"   🗓️ Distribuição: ~{total_registros // 12:,} registros/mês")
    
    return df_final

def preparar_dados_rapido(df):
    """Preparação otimizada dos dados"""
    print("\n🔧 PREPARAÇÃO RÁPIDA DOS DADOS")
    print("="*40)
    
    # Conversões essenciais
    df['Data de Lançamento'] = pd.to_datetime(df['DATA_EXIBICAO'], format='%d/%m/%Y', errors='coerce')
    df['Público Total'] = pd.to_numeric(df['PUBLICO'], errors='coerce')
    df['UF de Exibição'] = df['UF_SALA_COMPLEXO']
    
    # Nacionalidade
    df['Nacionalidade'] = df['PAIS_OBRA'].apply(
        lambda x: 'Brasileira' if x == 'BRASIL' else 'Estrangeira'
    )
    
    # Gênero simplificado (baseado em títulos populares)
    def classificar_genero_rapido(titulo):
        titulo = str(titulo).upper()
        # Animação (filmes de maior sucesso)
        if any(word in titulo for word in ['DIVERTIDA MENTE', 'MOANA', 'MALVADO FAVORITO', 'PATOS', 'GARFIELD', 'KUNG FU PANDA']):
            return 'Animação'
        # Ação/Aventura
        elif any(word in titulo for word in ['DEADPOOL', 'AQUAMAN', 'VENOM', 'GODZILLA', 'KONG', 'GLADIADOR']):
            return 'Ação/Aventura'
        # Drama
        elif any(word in titulo for word in ['FORJA', 'ASSIM QUE ACABA', 'CORINGA']):
            return 'Drama'
        # Comédia
        elif any(word in titulo for word in ['TODOS MENOS VOCÊ', 'BAD BOY']):
            return 'Comédia'
        else:
            return 'Outros'
    
    df['Gênero'] = df['TITULO_BRASIL'].apply(classificar_genero_rapido)
    
    # Remove dados inválidos
    df_limpo = df.dropna(subset=['Data de Lançamento', 'Público Total'])
    
    print(f"✅ Dados preparados: {len(df_limpo):,} registros válidos")
    print(f"   📅 Período: {df_limpo['Data de Lançamento'].min().strftime('%d/%m/%Y')} a {df_limpo['Data de Lançamento'].max().strftime('%d/%m/%Y')}")
    
    return df_limpo

def pergunta1_generos_otimizada(df):
    """PERGUNTA 1: O quê produzir? - Análise otimizada de gêneros"""
    print("\n" + "="*50)
    print("🎯 PERGUNTA 1: O QUÊ PRODUZIR?")
    print("="*50)
    
    # Análise por gênero
    generos = df.groupby('Gênero').agg({
        'Público Total': ['sum', 'count', 'mean']
    }).round(0)
    
    generos.columns = ['Público Total', 'Sessões', 'Público Médio']
    generos = generos.sort_values('Público Total', ascending=False)
    
    total_publico = generos['Público Total'].sum()
    
    print("🏆 RANKING DE GÊNEROS:")
    for i, (genero, row) in enumerate(generos.iterrows(), 1):
        participacao = (row['Público Total'] / total_publico) * 100
        print(f"{i}. {genero:<15} | {row['Público Total']:>8,} pessoas ({participacao:>4.1f}%) | {row['Sessões']:>5,} sessões")
    
    # Análise específica de filmes brasileiros
    filmes_br = df[df['Nacionalidade'] == 'Brasileira']
    
    if len(filmes_br) > 0:
        print(f"\n🇧🇷 FILMES BRASILEIROS:")
        generos_br = filmes_br.groupby('Gênero')['Público Total'].sum().sort_values(ascending=False)
        total_br = generos_br.sum()
        
        print(f"   Total: {total_br:,} pessoas ({(total_br/total_publico)*100:.1f}% do mercado)")
        
        for genero, publico in generos_br.head(3).items():
            print(f"   • {genero}: {publico:,} pessoas")
    
    # Gráfico rápido
    plt.figure(figsize=(10, 6))
    generos['Público Total'].plot(kind='bar', color='skyblue')
    plt.title('Público por Gênero (Amostra 2024)', fontsize=14, fontweight='bold')
    plt.ylabel('Público Total')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('generos_otimizado.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"\n💡 RECOMENDAÇÃO:")
    print(f"   🎯 Gênero prioritário: {generos.index[0]}")
    print(f"   📈 Potencial estimado: {generos.iloc[0]['Público Total']:,} pessoas (na amostra)")
    print("💾 Gráfico salvo: generos_otimizado.png")
    
    return generos

def pergunta2_sazonalidade_otimizada(df):
    """PERGUNTA 2: Quando lançar? - Análise otimizada de sazonalidade"""
    print("\n" + "="*50)
    print("🗓️ PERGUNTA 2: QUANDO LANÇAR?")
    print("="*50)
    
    # Extrai mês
    df['Mês'] = df['Data de Lançamento'].dt.month
    
    # Análise mensal
    mensal = df.groupby('Mês').agg({
        'Público Total': ['sum', 'count', 'mean']
    }).round(0)
    
    mensal.columns = ['Público Total', 'Sessões', 'Público Médio']
    
    meses = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun',
             'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
    
    print("📅 SAZONALIDADE MENSAL:")
    for mes_num in mensal.index:
        row = mensal.loc[mes_num]
        print(f"{meses[mes_num-1]:>3}: {row['Público Total']:>8,} pessoas | {row['Sessões']:>5,} sessões | Média: {row['Público Médio']:>4.0f}")
    
    # Identifica picos
    melhor_mes = mensal['Público Total'].idxmax()
    pior_mes = mensal['Público Total'].idxmin()
    
    print(f"\n🏆 PICO: {meses[melhor_mes-1]} ({mensal.loc[melhor_mes, 'Público Total']:,} pessoas)")
    print(f"📉 VALE: {meses[pior_mes-1]} ({mensal.loc[pior_mes, 'Público Total']:,} pessoas)")
    
    # Análise trimestral rápida
    q1 = mensal.loc[[1,2,3], 'Público Total'].sum()
    q2 = mensal.loc[[4,5,6], 'Público Total'].sum()
    q3 = mensal.loc[[7,8,9], 'Público Total'].sum()
    q4 = mensal.loc[[10,11,12], 'Público Total'].sum()
    
    print(f"\n📊 TRIMESTRES:")
    print(f"   Q1: {q1:,} | Q2: {q2:,} | Q3: {q3:,} | Q4: {q4:,}")
    
    # Gráfico
    plt.figure(figsize=(10, 6))
    mensal['Público Total'].plot(kind='bar', color='purple')
    plt.title('Sazonalidade Mensal (Amostra 2024)', fontsize=14, fontweight='bold')
    plt.ylabel('Público Total')
    plt.xticks(range(len(mensal)), [meses[i-1] for i in mensal.index], rotation=45)
    plt.tight_layout()
    plt.savefig('sazonalidade_otimizada.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"\n💡 RECOMENDAÇÃO:")
    print(f"   🎯 Melhor época: {meses[melhor_mes-1]}")
    print(f"   ⚠️ Evitar: {meses[pior_mes-1]}")
    print("💾 Gráfico salvo: sazonalidade_otimizada.png")
    
    return mensal

def pergunta3_geografia_otimizada(df):
    """PERGUNTA 3: Onde divulgar? - Análise otimizada geográfica"""
    print("\n" + "="*50)
    print("🗺️ PERGUNTA 3: ONDE DIVULGAR?")
    print("="*50)
    
    # Análise por UF
    geografia = df.groupby('UF de Exibição').agg({
        'Público Total': ['sum', 'count']
    }).round(0)
    
    geografia.columns = ['Público Total', 'Sessões']
    geografia = geografia.sort_values('Público Total', ascending=False)
    
    total_nacional = geografia['Público Total'].sum()
    
    print("🏆 TOP 10 ESTADOS:")
    for i, (uf, row) in enumerate(geografia.head(10).iterrows(), 1):
        participacao = (row['Público Total'] / total_nacional) * 100
        print(f"{i:2d}. {uf} | {row['Público Total']:>8,} pessoas ({participacao:>4.1f}%) | {row['Sessões']:>5,} sessões")
    
    # Concentração
    top5 = geografia.head(5)['Público Total'].sum()
    concentracao = (top5 / total_nacional) * 100
    
    print(f"\n📊 CONCENTRAÇÃO:")
    print(f"   Top 5: {concentracao:.1f}% do mercado ({top5:,} pessoas)")
    
    # Análise regional simplificada
    sudeste = geografia.loc[geografia.index.isin(['SP', 'RJ', 'MG', 'ES']), 'Público Total'].sum()
    sul = geografia.loc[geografia.index.isin(['RS', 'SC', 'PR']), 'Público Total'].sum()
    nordeste = geografia.loc[geografia.index.isin(['BA', 'PE', 'CE', 'RN', 'PB', 'AL']), 'Público Total'].sum()
    
    print(f"\n🌎 REGIÕES PRINCIPAIS:")
    print(f"   Sudeste: {sudeste:,} ({(sudeste/total_nacional)*100:.1f}%)")
    print(f"   Sul: {sul:,} ({(sul/total_nacional)*100:.1f}%)")
    print(f"   Nordeste: {nordeste:,} ({(nordeste/total_nacional)*100:.1f}%)")
    
    # Gráfico
    plt.figure(figsize=(10, 6))
    geografia.head(8)['Público Total'].plot(kind='barh', color='lightgreen')
    plt.title('Top 8 Estados por Público (Amostra 2024)', fontsize=14, fontweight='bold')
    plt.xlabel('Público Total')
    plt.tight_layout()
    plt.savefig('geografia_otimizada.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"\n💡 RECOMENDAÇÃO:")
    print(f"   🎯 Foco principal: {geografia.index[0]} ({(geografia.iloc[0]['Público Total']/total_nacional)*100:.1f}%)")
    print(f"   💰 Estratégia: 70% budget nos top 5 estados")
    print("💾 Gráfico salvo: geografia_otimizada.png")
    
    return geografia

def contexto_nacional_otimizado(df):
    """Análise otimizada: Nacional vs Estrangeiro"""
    print("\n" + "="*50)
    print("🇧🇷 CONTEXTO: NACIONAL vs ESTRANGEIRO")
    print("="*50)
    
    # Comparação rápida
    comparacao = df.groupby('Nacionalidade')['Público Total'].agg(['sum', 'count'])
    comparacao.columns = ['Público Total', 'Sessões']
    
    total = comparacao['Público Total'].sum()
    
    print("📊 MARKET SHARE:")
    for nacionalidade, row in comparacao.iterrows():
        participacao = (row['Público Total'] / total) * 100
        print(f"   {nacionalidade:<12}: {row['Público Total']:>8,} ({participacao:>4.1f}%) | {row['Sessões']:>5,} sessões")
    
    # Análise de investimento
    if 'Brasileira' in comparacao.index:
        publico_br = comparacao.loc['Brasileira', 'Público Total']
        share_br = (publico_br / total) * 100
        
        # Extrapolação para dados completos (ajuste proporcional)
        fator_extrapolacao = 4_300_000 / len(df)  # Aproximação baseada nos 4.3M registros totais
        publico_br_estimado = publico_br * fator_extrapolacao
        
        print(f"\n💰 VIABILIDADE DO INVESTIMENTO:")
        print(f"   Market share atual: {share_br:.1f}%")
        print(f"   Público brasileiro (estimado): {publico_br_estimado:,.0f} pessoas")
        
        # Análise ROI simplificada
        investimento = 200_000_000
        ticket_medio = 20
        publico_necessario = investimento / ticket_medio
        percentual_necessario = (publico_necessario / publico_br_estimado) * 100
        
        print(f"   Público necessário (break-even): {publico_necessario:,.0f}")
        print(f"   % do mercado nacional: {percentual_necessario:.1f}%")
        
        if percentual_necessario <= 50:
            print("   ✅ VIÁVEL: Baixo risco")
        elif percentual_necessario <= 100:
            print("   ⚠️ MODERADO: Risco médio")
        else:
            print("   🚨 ALTO RISCO: Necessário expandir mercado")
    
    return comparacao

def relatorio_final_otimizado(generos, sazonalidade, geografia, comparacao):
    """Gera relatório executivo otimizado"""
    print("\n" + "="*60)
    print("📋 RELATÓRIO EXECUTIVO - ESTRATÉGIA R$ 200 MILHÕES")
    print("="*60)
    
    # Dados principais
    top_genero = generos.index[0]
    melhor_mes = sazonalidade['Público Total'].idxmax()
    top_estado = geografia.index[0]
    
    meses = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun',
             'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
    
    if 'Brasileira' in comparacao.index:
        share_nacional = (comparacao.loc['Brasileira', 'Público Total'] / comparacao['Público Total'].sum()) * 100
    else:
        share_nacional = 0
    
    print("🎯 DECISÕES ESTRATÉGICAS:")
    print()
    print(f"1️⃣ O QUÊ PRODUZIR: {top_genero}")
    print(f"   • Justificativa: Gênero de maior público na amostra")
    print(f"   • Potencial: {generos.iloc[0]['Público Total']:,} pessoas (amostra)")
    print()
    
    print(f"2️⃣ QUANDO LANÇAR: {meses[melhor_mes-1]}")
    print(f"   • Justificativa: Pico de sazonalidade")
    print(f"   • Público histórico: {sazonalidade.loc[melhor_mes, 'Público Total']:,} (amostra)")
    print()
    
    print(f"3️⃣ ONDE DIVULGAR: {top_estado}")
    print(f"   • Participação: {(geografia.iloc[0]['Público Total']/geografia['Público Total'].sum())*100:.1f}% da amostra")
    print(f"   • Estratégia: Foco nos top 5 estados")
    print()
    
    print("📊 RESUMO DO MERCADO:")
    print(f"   • Market share nacional: {share_nacional:.1f}% (na amostra)")
    print(f"   • Base de análise: {comparacao['Público Total'].sum():,} pessoas (amostra)")
    print(f"   • Metodologia: Amostragem estratificada por mês")
    
    # Salva relatório resumido
    relatorio = {
        'Pergunta': ['O quê produzir?', 'Quando lançar?', 'Onde divulgar?', 'Market Share Nacional (amostra)'],
        'Resposta': [top_genero, meses[melhor_mes-1], top_estado, f"{share_nacional:.1f}%"],
        'Observacao': [
            'Gênero de maior público',
            'Pico de sazonalidade',
            'Estado de maior concentração',
            'Baseado em amostra estratificada'
        ]
    }
    
    pd.DataFrame(relatorio).to_csv('relatorio_otimizado.csv', index=False, encoding='utf-8')
    print("\n💾 Relatório salvo: relatorio_otimizado.csv")

def main():
    """Execução principal otimizada"""
    print("🚀 ANÁLISE CRISP-DM OTIMIZADA")
    print("="*50)
    print("📊 Estratégia: Amostragem de 100k registros/mês")
    print("⚡ Objetivo: Máxima velocidade com representatividade")
    print()
    
    inicio = datetime.now()
    
    # Execução otimizada
    df = carregar_dados_otimizado()
    df = preparar_dados_rapido(df)
    
    generos = pergunta1_generos_otimizada(df)
    sazonalidade = pergunta2_sazonalidade_otimizada(df)
    geografia = pergunta3_geografia_otimizada(df)
    comparacao = contexto_nacional_otimizado(df)
    
    relatorio_final_otimizado(generos, sazonalidade, geografia, comparacao)
    
    fim = datetime.now()
    tempo = (fim - inicio).total_seconds()
    
    print(f"\n🎉 ANÁLISE CONCLUÍDA!")
    print(f"⚡ Tempo de execução: {tempo:.1f} segundos")
    print(f"📊 Amostra analisada: {len(df):,} registros")
    print(f"🎯 Representatividade: ~{(len(df)/4_300_000)*100:.0f}% dos dados originais")
    print(f"📁 Arquivos gerados:")
    print("   • generos_otimizado.png")
    print("   • sazonalidade_otimizada.png")
    print("   • geografia_otimizada.png")
    print("   • relatorio_otimizado.csv")

if __name__ == "__main__":
    main()

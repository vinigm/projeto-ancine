#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Execução Rápida - Análise ANCINE
==========================================

Este script executa uma análise rápida dos dados ANCINE para demonstração.
Carrega uma amostra dos dados e gera análises básicas.

Autor: Análise de Dados - KDD
Data: Setembro 2025
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import glob
import os
from datetime import datetime

def analise_rapida_ancine():
    """Executa uma análise rápida dos dados ANCINE"""
    
    print("🎬 ANÁLISE RÁPIDA - DADOS BILHETERIA ANCINE")
    print("="*50)
    
    # Caminho dos dados
    caminho = "dados"
    
    # Carrega uma amostra (primeiros 5 arquivos)
    arquivos = glob.glob(os.path.join(caminho, "*.csv"))[:5]
    
    print(f"📁 Carregando {len(arquivos)} arquivos para amostra rápida...")
    
    dataframes = []
    for arquivo in arquivos:
        try:
            df_temp = pd.read_csv(arquivo, sep=';', encoding='utf-8')
            dataframes.append(df_temp)
            print(f"   ✅ {os.path.basename(arquivo)}")
        except Exception as e:
            print(f"   ❌ Erro em {arquivo}: {e}")
    
    # Concatena dados
    df = pd.concat(dataframes, ignore_index=True)
    
    # Converte tipos
    df['DATA_EXIBICAO'] = pd.to_datetime(df['DATA_EXIBICAO'], format='%d/%m/%Y', errors='coerce')
    df['PUBLICO'] = pd.to_numeric(df['PUBLICO'], errors='coerce')
    df['ANO'] = df['DATA_EXIBICAO'].dt.year
    df['MES'] = df['DATA_EXIBICAO'].dt.month
    
    print(f"\n📊 DADOS CARREGADOS:")
    print(f"   Total de registros: {len(df):,}")
    print(f"   Período: {df['ANO'].min()} - {df['ANO'].max()}")
    print(f"   Público total: {df['PUBLICO'].sum():,} pessoas")
    print(f"   Filmes únicos: {df['TITULO_ORIGINAL'].nunique():,}")
    print(f"   Exibidoras: {df['RAZAO_SOCIAL_EXIBIDORA'].nunique():,}")
    
    # Análises rápidas
    print(f"\n🎯 TOP 10 FILMES (por público total):")
    top_filmes = df.groupby('TITULO_BRASIL')['PUBLICO'].sum().nlargest(10)
    for i, (filme, publico) in enumerate(top_filmes.items(), 1):
        print(f"   {i:2d}. {filme[:40]:<40} - {publico:>6,} pessoas")
    
    print(f"\n🏢 TOP 5 EXIBIDORAS (por público total):")
    top_exibidoras = df.groupby('RAZAO_SOCIAL_EXIBIDORA')['PUBLICO'].sum().nlargest(5)
    for i, (exibidora, publico) in enumerate(top_exibidoras.items(), 1):
        print(f"   {i}. {exibidora[:40]:<40} - {publico:>8,} pessoas")
    
    print(f"\n🗺️ TOP 5 ESTADOS (por público total):")
    top_estados = df.groupby('UF_SALA_COMPLEXO')['PUBLICO'].sum().nlargest(5)
    for i, (estado, publico) in enumerate(top_estados.items(), 1):
        print(f"   {i}. {estado:<3} - {publico:>8,} pessoas")
    
    # Gráficos simples
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # 1. Top 10 filmes
    top_filmes.plot(kind='barh', ax=axes[0,0], color='skyblue')
    axes[0,0].set_title('Top 10 Filmes por Público')
    axes[0,0].set_xlabel('Público Total')
    
    # 2. Público por mês
    publico_mes = df.groupby('MES')['PUBLICO'].sum()
    publico_mes.plot(kind='bar', ax=axes[0,1], color='lightcoral')
    axes[0,1].set_title('Público por Mês')
    axes[0,1].set_ylabel('Público Total')
    axes[0,1].tick_params(axis='x', rotation=0)
    
    # 3. Top 5 exibidoras
    top_exibidoras.plot(kind='bar', ax=axes[1,0], color='lightgreen')
    axes[1,0].set_title('Top 5 Exibidoras')
    axes[1,0].set_ylabel('Público Total')
    axes[1,0].tick_params(axis='x', rotation=45)
    
    # 4. Distribuição de público por sessão
    df['PUBLICO'].hist(bins=30, ax=axes[1,1], alpha=0.7, color='orange')
    axes[1,1].set_title('Distribuição de Público por Sessão')
    axes[1,1].set_xlabel('Público por Sessão')
    axes[1,1].set_ylabel('Frequência')
    axes[1,1].set_xlim(0, 200)
    
    plt.tight_layout()
    plt.show()
    
    print(f"\n📈 ESTATÍSTICAS BÁSICAS:")
    print(f"   Público médio por sessão: {df['PUBLICO'].mean():.1f}")
    print(f"   Mediana de público: {df['PUBLICO'].median():.1f}")
    print(f"   Sessões sem público: {(df['PUBLICO'] == 0).sum():,} ({(df['PUBLICO'] == 0).mean()*100:.1f}%)")
    print(f"   Maior público em uma sessão: {df['PUBLICO'].max():,} pessoas")
    
    # Salva resumo
    resumo = {
        'Métrica': [
            'Total de Registros',
            'Público Total',
            'Filmes Únicos',
            'Exibidoras',
            'Estados',
            'Público Médio/Sessão',
            'Filme Mais Popular',
            'Exibidora Líder'
        ],
        'Valor': [
            f"{len(df):,}",
            f"{df['PUBLICO'].sum():,}",
            f"{df['TITULO_ORIGINAL'].nunique():,}",
            f"{df['RAZAO_SOCIAL_EXIBIDORA'].nunique():,}",
            f"{df['UF_SALA_COMPLEXO'].nunique():,}",
            f"{df['PUBLICO'].mean():.1f}",
            top_filmes.index[0],
            top_exibidoras.index[0][:30]
        ]
    }
    
    pd.DataFrame(resumo).to_csv('resumo_rapido_ancine.csv', index=False, encoding='utf-8')
    
    print(f"\n💾 Arquivo salvo: resumo_rapido_ancine.csv")
    print(f"✅ Análise rápida concluída!")
    
    return df

if __name__ == "__main__":
    df_amostra = analise_rapida_ancine()

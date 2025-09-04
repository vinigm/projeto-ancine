#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
INVESTIGAÇÃO COMPLETA: Análise detalhada dos gêneros de cinema
"""

import pandas as pd
import glob
import os

def analisar_generos_detalhado():
    """Análise detalhada dos gêneros com base nos títulos reais"""
    print("🔍 ANÁLISE DETALHADA DE GÊNEROS")
    print("="*50)
    
    # Carrega dados de janeiro e julho (meses representativos)
    arquivos_jan = [f for f in glob.glob(os.path.join("dados", "*.csv")) if "2024-01" in f]
    arquivos_jul = [f for f in glob.glob(os.path.join("dados", "*.csv")) if "2024-07" in f]
    
    # Carrega janeiro
    df_jan = []
    for arquivo in arquivos_jan[:2]:  # Apenas 2 arquivos para ser rápido
        df_temp = pd.read_csv(arquivo, sep=';', encoding='utf-8')
        df_jan.append(df_temp)
    
    df_jan = pd.concat(df_jan, ignore_index=True)
    df_jan['PUBLICO'] = pd.to_numeric(df_jan['PUBLICO'], errors='coerce')
    
    # Carrega julho
    df_jul = []
    for arquivo in arquivos_jul[:2]:
        df_temp = pd.read_csv(arquivo, sep=';', encoding='utf-8')
        df_jul.append(df_temp)
    
    df_jul = pd.concat(df_jul, ignore_index=True)
    df_jul['PUBLICO'] = pd.to_numeric(df_jul['PUBLICO'], errors='coerce')
    
    print("📅 TOP 15 FILMES - JANEIRO 2024:")
    jan_top = df_jan.groupby('TITULO_BRASIL')['PUBLICO'].sum().sort_values(ascending=False)
    for i, (titulo, publico) in enumerate(jan_top.head(15).items(), 1):
        pais = df_jan[df_jan['TITULO_BRASIL'] == titulo]['PAIS_OBRA'].iloc[0]
        print(f"{i:2d}. {titulo:<40} | {publico:>8,} | {pais}")
    
    print(f"\n📅 TOP 15 FILMES - JULHO 2024:")
    jul_top = df_jul.groupby('TITULO_BRASIL')['PUBLICO'].sum().sort_values(ascending=False)
    for i, (titulo, publico) in enumerate(jul_top.head(15).items(), 1):
        pais = df_jul[df_jul['TITULO_BRASIL'] == titulo]['PAIS_OBRA'].iloc[0]
        print(f"{i:2d}. {titulo:<40} | {publico:>8,} | {pais}")

def classificar_genero_melhorado(titulo, pais):
    """Classificação melhorada de gêneros"""
    titulo = str(titulo).upper()
    
    # Animação
    if any(word in titulo for word in ['DIVERTIDA MENTE', 'MOANA', 'MALVADO FAVORITO', 'PATOS', 
                                       'GARFIELD', 'KUNG FU PANDA', 'ROBÔ SELVAGEM', 'WISH',
                                       'MIGRATION', 'MUFASA']):
        return 'Animação'
    
    # Ação/Aventura/Ficção Científica
    elif any(word in titulo for word in ['DEADPOOL', 'AQUAMAN', 'VENOM', 'GODZILLA', 'KONG', 
                                        'GLADIADOR', 'PLANETA DOS MACACOS', 'DUNA', 'BAD BOY',
                                        'BEEKEEPER', 'VINGANÇA']):
        return 'Ação/Aventura'
    
    # Drama
    elif any(word in titulo for word in ['FORJA', 'ASSIM QUE ACABA', 'CORINGA', 'OPPENHEIMER',
                                        'ANATOMIA', 'NAPOLEÃO', 'ASSASSINOS', 'PRISCILLA',
                                        'VIDAS PASSADAS', 'QUEDA']):
        return 'Drama'
    
    # Comédia/Romance
    elif any(word in titulo for word in ['TODOS MENOS VOCÊ', 'MENINAS MALVADAS', 'WONKA']):
        return 'Comédia/Romance'
    
    # Terror/Suspense
    elif any(word in titulo for word in ['TERROR', 'MEDO', 'SUSPENSE', 'HORROR', 'MAL QUE NOS HABITA',
                                        'MERGULHO NOTURNO']):
        return 'Terror/Suspense'
    
    # Filmes Brasileiros - categoria própria
    elif pais == 'BRASIL':
        return 'Cinema Nacional'
    
    # Documentário/Musical
    elif any(word in titulo for word in ['RENAISSANCE', 'BEYONCÉ', 'QUEEN', 'ROCK']):
        return 'Musical/Documentário'
    
    else:
        return 'Outros'

def testar_nova_classificacao():
    """Testa a nova classificação"""
    print(f"\n🧪 TESTANDO NOVA CLASSIFICAÇÃO:")
    
    # Lista de filmes populares para teste
    filmes_teste = [
        ('DIVERTIDA MENTE 2', 'ESTADOS UNIDOS'),
        ('AQUAMAN 2: O REINO PERDIDO', 'ESTADOS UNIDOS'),
        ('A FORJA', 'BRASIL'),
        ('DEADPOOL & WOLVERINE', 'ESTADOS UNIDOS'),
        ('TODOS MENOS VOCÊ', 'ESTADOS UNIDOS'),
        ('WONKA', 'ESTADOS UNIDOS'),
        ('OPPENHEIMER', 'ESTADOS UNIDOS'),
        ('RENAISSANCE: A FILM BY BEYONCÉ', 'ESTADOS UNIDOS')
    ]
    
    for titulo, pais in filmes_teste:
        genero = classificar_genero_melhorado(titulo, pais)
        print(f"   {titulo:<35} | {pais:<15} | {genero}")

if __name__ == "__main__":
    analisar_generos_detalhado()
    testar_nova_classificacao()

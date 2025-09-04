#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
INVESTIGAÇÃO: Análise dos títulos mais populares para classificação de gêneros
"""

import pandas as pd
import glob
import os

def investigar_titulos():
    """Investiga os títulos mais populares para melhor classificação"""
    print("🔍 INVESTIGANDO TÍTULOS MAIS POPULARES")
    print("="*50)
    
    # Carrega uma amostra dos dados
    arquivos = glob.glob(os.path.join("dados", "*.csv"))[:5]  # Apenas 5 arquivos para teste rápido
    
    dataframes = []
    for arquivo in arquivos:
        df_temp = pd.read_csv(arquivo, sep=';', encoding='utf-8')
        dataframes.append(df_temp)
    
    df = pd.concat(dataframes, ignore_index=True)
    df['PUBLICO'] = pd.to_numeric(df['PUBLICO'], errors='coerce')
    
    # Agrupa por título e calcula público total
    titulos_populares = df.groupby('TITULO_BRASIL')['PUBLICO'].sum().sort_values(ascending=False)
    
    print("🏆 TOP 30 TÍTULOS MAIS POPULARES:")
    for i, (titulo, publico) in enumerate(titulos_populares.head(30).items(), 1):
        print(f"{i:2d}. {titulo:<50} | {publico:>8,} pessoas")
    
    # Também vamos ver alguns títulos brasileiros
    filmes_brasileiros = df[df['PAIS_OBRA'] == 'BRASIL']
    if len(filmes_brasileiros) > 0:
        print(f"\n🇧🇷 TOP 10 FILMES BRASILEIROS:")
        titulos_br = filmes_brasileiros.groupby('TITULO_BRASIL')['PUBLICO'].sum().sort_values(ascending=False)
        
        for i, (titulo, publico) in enumerate(titulos_br.head(10).items(), 1):
            print(f"{i:2d}. {titulo:<50} | {publico:>8,} pessoas")
    
    return titulos_populares

if __name__ == "__main__":
    investigar_titulos()

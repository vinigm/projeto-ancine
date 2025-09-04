#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste Simples - Dados ANCINE 2024
=================================

Teste básico para verificar se os dados estão sendo carregados corretamente.
"""

import pandas as pd
import glob
import os

def teste_carregamento():
    """Teste básico de carregamento"""
    print("🔄 Testando carregamento dos dados...")
    
    # Lista arquivos
    arquivos_csv = glob.glob(os.path.join("dados", "*.csv"))
    print(f"📁 Encontrados {len(arquivos_csv)} arquivos")
    
    # Carrega apenas o primeiro arquivo para teste
    if arquivos_csv:
        primeiro_arquivo = arquivos_csv[0]
        print(f"📄 Testando: {primeiro_arquivo}")
        
        df = pd.read_csv(primeiro_arquivo, sep=';', encoding='utf-8')
        print(f"✅ Arquivo carregado com sucesso!")
        print(f"   - Linhas: {len(df):,}")
        print(f"   - Colunas: {len(df.columns)}")
        print(f"   - Público total neste arquivo: {df['PUBLICO'].sum():,}")
        
        print(f"\n📊 Primeiras 3 linhas:")
        print(df[['DATA_EXIBICAO', 'TITULO_BRASIL', 'PUBLICO', 'UF_SALA_COMPLEXO']].head(3))
        
        return True
    else:
        print("❌ Nenhum arquivo CSV encontrado na pasta 'dados'")
        return False

if __name__ == "__main__":
    print("🧪 TESTE SIMPLES - DADOS ANCINE")
    print("="*40)
    sucesso = teste_carregamento()
    
    if sucesso:
        print("\n✅ Teste concluído com sucesso!")
        print("🚀 Pronto para executar análise completa")
    else:
        print("\n❌ Erro no teste - verifique a estrutura dos dados")

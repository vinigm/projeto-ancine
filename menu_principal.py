#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Menu Principal - Análise de Dados ANCINE
=======================================

Interface principal para executar diferentes tipos de análise
dos dados de bilheteria da ANCINE.

Autor: Análise de Dados - KDD
Data: Setembro 2025
"""

import os
import sys

def exibir_menu():
    """Exibe o menu principal"""
    print("\n" + "="*60)
    print("🎬 SISTEMA DE ANÁLISE DE DADOS ANCINE")
    print("   Análise de Bilheteria Diária de Cinema Brasileiro")
    print("="*60)
    print()
    print("Escolha o tipo de análise:")
    print()
    print("1. 🚀 Análise Rápida (Recomendada)")
    print("   - Carrega amostra de 5 arquivos")
    print("   - Execução rápida (~2-3 minutos)")
    print("   - Ideal para primeira visualização")
    print()
    print("2. 📊 Análise Completa")
    print("   - Carrega todos os dados disponíveis")
    print("   - Análise detalhada e abrangente")
    print("   - Pode demorar 30+ minutos")
    print()
    print("3. 🔬 Análise Avançada")
    print("   - Clustering, correlações, métricas de mercado")
    print("   - Requer dados já carregados")
    print("   - Para usuários experientes")
    print()
    print("4. 📋 Informações sobre os Dados")
    print("   - Estrutura dos arquivos")
    print("   - Período coberto")
    print("   - Documentação")
    print()
    print("5. ❌ Sair")
    print()

def mostrar_informacoes():
    """Mostra informações sobre os dados"""
    print("\n" + "="*60)
    print("📋 INFORMAÇÕES SOBRE OS DADOS ANCINE")
    print("="*60)
    
    # Conta arquivos
    import glob
    caminho_dados = "dados"
    arquivos_csv = glob.glob(os.path.join(caminho_dados, "*.csv"))
    
    print(f"📁 Localização: {os.path.join(os.getcwd(), caminho_dados)}")
    print(f"📊 Total de arquivos CSV: {len(arquivos_csv)}")
    
    # Analisa nomes dos arquivos para extrair período
    anos = set()
    for arquivo in arquivos_csv:
        nome = os.path.basename(arquivo)
        if "bilheteria-diaria-obras-por-exibidoras-" in nome:
            try:
                ano = nome.split("-")[4]
                if ano.isdigit():
                    anos.add(int(ano))
            except:
                pass
    
    if anos:
        print(f"📅 Período: {min(anos)} - {max(anos)}")
        print(f"⏱️ Anos disponíveis: {len(anos)}")
    
    # Estima tamanho total
    tamanho_total = sum(os.path.getsize(arquivo) for arquivo in arquivos_csv)
    tamanho_gb = tamanho_total / (1024**3)
    
    print(f"💾 Tamanho total: {tamanho_gb:.1f} GB")
    print(f"📈 Estimativa de registros: {len(arquivos_csv) * 1000:,} (aprox.)")
    
    print(f"\n🗂️ Estrutura dos Dados:")
    print("   - DATA_EXIBICAO: Data da sessão")
    print("   - TITULO_BRASIL: Nome do filme")
    print("   - PUBLICO: Número de espectadores")
    print("   - RAZAO_SOCIAL_EXIBIDORA: Nome da rede de cinema")
    print("   - UF_SALA_COMPLEXO: Estado")
    print("   - MUNICIPIO_SALA_COMPLEXO: Cidade")
    print("   - PAIS_OBRA: País de origem do filme")
    print("   - E mais 11 campos...")
    
    print(f"\n💡 Recomendações:")
    print("   - Primeira vez: Execute a Análise Rápida")
    print("   - Para estudo completo: Análise Completa")
    print("   - Para pesquisa avançada: Análise Avançada")

def executar_analise_rapida():
    """Executa a análise rápida"""
    print("\n🚀 Iniciando Análise Rápida...")
    print("Esta análise carrega uma amostra dos dados para visualização rápida.")
    
    input("\nPressione ENTER para continuar...")
    
    try:
        os.system("python analise_rapida.py")
        print("\n✅ Análise Rápida concluída!")
        print("📁 Arquivo gerado: resumo_rapido_ancine.csv")
    except Exception as e:
        print(f"\n❌ Erro ao executar análise rápida: {e}")

def executar_analise_completa():
    """Executa a análise completa"""
    print("\n📊 Análise Completa dos Dados")
    print("="*40)
    print("⚠️  ATENÇÃO:")
    print("   - Esta análise carrega TODOS os dados")
    print("   - Pode demorar 30+ minutos")
    print("   - Requer pelo menos 8GB de RAM")
    print("   - Gerará múltiplos gráficos e relatórios")
    
    confirma = input("\nDeseja continuar? (s/N): ").lower().strip()
    
    if confirma == 's':
        print("\n🔄 Iniciando Análise Completa...")
        print("Por favor, aguarde. O processo pode demorar bastante...")
        
        try:
            os.system("python analise_bilheteria_ancine.py")
            print("\n✅ Análise Completa concluída!")
            print("📁 Vários arquivos CSV foram gerados")
        except Exception as e:
            print(f"\n❌ Erro ao executar análise completa: {e}")
    else:
        print("❌ Análise cancelada.")

def executar_analise_avancada():
    """Instruções para análise avançada"""
    print("\n🔬 Análise Avançada")
    print("="*30)
    print("A análise avançada requer conhecimento em Python e dados já carregados.")
    print()
    print("📋 Para executar:")
    print("1. Execute primeiro a Análise Completa")
    print("2. Use o Python interativo:")
    print()
    print("```python")
    print("from analise_bilheteria_ancine import AnaliseBilheteriaANCINE")
    print("from analise_avancada_ancine import AnaliseAvancadaANCINE")
    print()
    print("# Carregue os dados")
    print("analise = AnaliseBilheteriaANCINE('.')")
    print("analise.carregar_dados()")
    print()
    print("# Execute análises avançadas")
    print("avancada = AnaliseAvancadaANCINE(analise.df)")
    print("avancada.analise_sazonalidade()")
    print("avancada.clustering_filmes()")
    print("avancada.analise_performance_exibidoras()")
    print("avancada.analise_mercado_cinema()")
    print("```")
    print()
    print("📚 Para mais detalhes, consulte o README.md")

def main():
    """Função principal do menu"""
    while True:
        exibir_menu()
        
        try:
            opcao = input("Escolha uma opção (1-5): ").strip()
            
            if opcao == "1":
                executar_analise_rapida()
            elif opcao == "2":
                executar_analise_completa()
            elif opcao == "3":
                executar_analise_avancada()
            elif opcao == "4":
                mostrar_informacoes()
            elif opcao == "5":
                print("\n👋 Obrigado por usar o Sistema de Análise ANCINE!")
                print("📊 Para mais informações, consulte o README.md")
                break
            else:
                print("\n❌ Opção inválida. Escolha entre 1 e 5.")
            
            input("\nPressione ENTER para voltar ao menu...")
            
        except KeyboardInterrupt:
            print("\n\n👋 Saindo do sistema...")
            break
        except Exception as e:
            print(f"\n❌ Erro inesperado: {e}")
            input("Pressione ENTER para continuar...")

if __name__ == "__main__":
    # Verifica se está no diretório correto
    if not os.path.exists('dados') or not any(f.endswith('.csv') for f in os.listdir('dados') if 'bilheteria-diaria' in f):
        print("❌ Erro: Pasta 'dados' não encontrada ou não contém arquivos ANCINE.")
        print("📁 Diretório atual:", os.getcwd())
        print("💡 Certifique-se de que os arquivos CSV estão na pasta 'dados'")
        sys.exit(1)
    
    main()

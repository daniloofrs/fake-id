"""
build.py — Script de Automação de Empacotamento Standalone para McLovin: Multiverso 8-Bit (Fake ID).
Gera executável otimizado com PyInstaller contendo todos os assets e níveis empacotados.

Uso:
  python build.py               # Executa checagens de integridade e exibe o comando de build
  python build.py --executar    # Dispara a compilação do executável com PyInstaller
  python build.py --onedir      # Compila em pasta distribuível rápida (ideal para testes rápidos)
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
NOME_EXECUTAVEL = "FakeID_McLovin"
ARQUIVO_PRINCIPAL = "main.py"


def verificar_pre_requisitos() -> bool:
    """Verifica se arquivos vitais do projeto estão presentes."""
    print("=== [BUILD] 1. Verificando integridade dos arquivos essenciais ===")

    # 1. Main
    caminho_main = os.path.join(BASE_DIR, ARQUIVO_PRINCIPAL)
    if not os.path.isfile(caminho_main):
        print(f"[ERRO] Arquivo principal '{ARQUIVO_PRINCIPAL}' não encontrado.")
        return False
    print(f"  [OK] Arquivo principal: {ARQUIVO_PRINCIPAL}")

    # 2. 11 Fases canônicas
    for i in range(1, 12):
        fase_nome = f"levels/level_{i:02d}.py"
        caminho_fase = os.path.join(BASE_DIR, fase_nome)
        if not os.path.isfile(caminho_fase):
            print(f"[ERRO] Arquivo de fase '{fase_nome}' não encontrado.")
            return False
    print("  [OK] Todas as 11 fases canônicas verificadas em levels/")

    # 3. Assets
    caminho_assets = os.path.join(BASE_DIR, "assets")
    if os.path.isdir(caminho_assets):
        total_assets = len(os.listdir(caminho_assets))
        print(f"  [OK] Pasta assets/ verificada ({total_assets} itens)")
    else:
        print("  [AVISO] Pasta assets/ não encontrada (jogo usará placeholders procedurais)")

    # 4. Módulos satélites vitais
    modulos = [
        "player.py",
        "enemy.py",
        "ui.py",
        "audio.py",
        "recursos.py",
        "efeitos.py",
        "save.py",
        "codice.py",
        "conquistas.py",
        "rankings.py",
        "idiomas.py",
    ]
    for mod in modulos:
        if not os.path.isfile(os.path.join(BASE_DIR, mod)):
            print(f"[ERRO] Módulo vital '{mod}' não encontrado.")
            return False
    print(f"  [OK] Todos os {len(modulos)} módulos satélites verificados com sucesso.")
    return True


def construir_comando(onefile: bool = True, console: bool = False) -> list[str]:
    """Monta a lista de argumentos para invocação do PyInstaller."""
    sep = ";" if sys.platform == "win32" else ":"

    comando = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--name",
        NOME_EXECUTAVEL,
        "--clean",
        "--noconfirm",
    ]

    if onefile:
        comando.append("--onefile")
    else:
        comando.append("--onedir")

    if not console:
        comando.append("--noconsole")

    # Mapeamento de dados (--add-data)
    # 1. levels/
    comando.extend(["--add-data", f"levels{sep}levels"])

    # 2. assets/ (se existir)
    if os.path.isdir(os.path.join(BASE_DIR, "assets")):
        comando.extend(["--add-data", f"assets{sep}assets"])

    # 3. Hidden imports para as 11 fases importadas via importlib
    for i in range(1, 12):
        comando.extend(["--hidden-import", f"levels.level_{i:02d}"])

    # 4. Arquivo de entrada
    comando.append(ARQUIVO_PRINCIPAL)
    return comando


def main() -> int:
    parser = argparse.ArgumentParser(description="Automação de Build do McLovin: Multiverso 8-Bit")
    parser.add_argument("--executar", action="store_true", help="Executa o PyInstaller imediatamente")
    parser.add_argument("--onedir", action="store_true", help="Gera compilação desempacotada em pasta")
    parser.add_argument("--console", action="store_true", help="Mantém janela do console ativa para debug")
    args = parser.parse_args()

    print("==============================================================")
    print("  McLovin: Multiverso 8-Bit — Suíte de Empacotamento Standalone")
    print("==============================================================\n")

    if not verificar_pre_requisitos():
        print("\n[FALHA] Pré-requisitos não atendidos. Abortando.")
        return 1

    onefile = not args.onedir
    cmd = construir_comando(onefile=onefile, console=args.console)
    cmd_str = " ".join(cmd)

    print("\n=== [BUILD] 2. Configuração de Build Gerada ===")
    print(f"Modo: {'Onefile (Arquivo Único Executável)' if onefile else 'Onedir (Pasta Distribuível)'}")
    print(f"Console: {'Ativado' if args.console else 'Oculto (Janela de Jogo Nativa)'}")
    print(f"Comando PyInstaller:\n  {cmd_str}\n")

    if not args.executar:
        print("DICA: Para disparar a compilação agora, execute:")
        print(f"  python build.py --executar{' --onedir' if args.onedir else ''}")
        return 0

    print("=== [BUILD] 3. Verificando instalação do PyInstaller ===")
    try:
        import PyInstaller
        print(f"  [OK] PyInstaller versão {PyInstaller.__version__} detectado.")
    except ImportError:
        print("[AVISO] PyInstaller não está instalado no ambiente Python atual.")
        print("Instale executando: pip install pyinstaller")
        return 1

    print("=== [BUILD] 4. Compilando Executável... ===")
    try:
        resultado = subprocess.run(cmd, cwd=BASE_DIR)
        if resultado.returncode == 0:
            print("\n==============================================================")
            print("  [SUCESSO] Build concluído com êxito!")
            print(f"  Executável gerado na pasta: {os.path.join(BASE_DIR, 'dist')}")
            print("==============================================================")
            return 0
        else:
            print(f"\n[ERRO] Processo do PyInstaller encerrou com código {resultado.returncode}.")
            return resultado.returncode
    except Exception as e:
        print(f"\n[ERRO] Falha ao invocar PyInstaller: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

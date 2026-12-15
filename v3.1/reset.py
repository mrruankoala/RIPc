import os
import json
from rich.console import Console
from rich.panel import Panel

console = Console()

def resetar_sistema():
    console.print(Panel("[bold red]⚠️  AVISO: RESET DE SISTEMA[/bold red]\n"
                        "Isso apagará a memória de calibragem e as métricas aprendidas."))
    
    confirmar = input("\nTem certeza que deseja resetar? (s/n): ").lower()
    
    if confirmar == 's':
        # 1. Caminhos dos arquivos de memória
        config_path = os.path.join("data", "config_calibragem.json")
        log_path = os.path.join("data", "log_mestre.json")

        # 2. Remover arquivo de calibragem (DNA dos parâmetros)
        if os.path.exists(config_path):
            os.remove(config_path)
            console.print("[green]✅ Parâmetros de calibragem removidos.[/green]")
        
        # 3. Limpar Log Mestre (Histórico de Experimentos)
        if os.path.exists(log_path):
            with open(log_path, 'w') as f:
                json.dump([], f)
            console.print("[green]✅ Histórico de aprendizado limpo.[/green]")
        
        console.print("\n[bold blue]SISTEMA PRONTO PARA NOVO ENSINO![/bold blue]")
    else:
        console.print("[yellow]Operação cancelada.[/yellow]")

if __name__ == "__main__":
    resetar_sistema()
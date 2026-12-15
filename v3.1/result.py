import json
import os
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()

def analisar_historico():
    log_path = os.path.join("data", "log_mestre.json")
    
    if not os.path.exists(log_path):
        console.print("[bold red]❌ Log mestre não encontrado. Processe alguns vídeos primeiro.[/bold red]")
        return

    with open(log_path, 'r', encoding='utf-8') as f:
        logs = json.load(f)

    if not logs:
        console.print("[yellow]O log está vazio.[/yellow]")
        return

    console.print(Panel.fit(
        "[bold green]RELATÓRIO DE APRENDIZADO - RIP CURRENT[/bold green]\n"
        f"Total de Experimentos: {len(logs)}",
        border_style="green"
    ))

    # Tabela de Comparação Rápida
    table = Table(title="Histórico de Riscos Detectados")
    table.add_column("Data/Hora", style="dim")
    table.add_column("Vídeo", style="cyan")
    table.add_column("Análise", style="bold")
    table.add_column("Área de Risco", justify="right")
    table.add_column("Intensidade", justify="right")
    table.add_column("Avaliação", justify="center")

    total_risco = 0
    contagem = 0

    for exp in logs:
        data = exp.get("data_processamento", "N/A")
        video = exp.get("video_original", "N/A")
        
        for analise in exp.get("analises", []):
            tipo = analise.get("tipo", "N/A")
            # Ignoramos o "fundido" da média de risco pois é apenas referência visual
            if tipo == "FUNDIDO": continue

            intel = analise.get("inteligencia_extraida", {})
            area = intel.get("area_ativa_percentual", 0)
            intens = intel.get("intensidade_max", 0)

            # Lógica de Avaliação
            if area < 5: aval = "[green]Seguro[/green]"
            elif area < 15: aval = "[yellow]Atenção[/yellow]"
            else: aval = "[red]⚠️ PERIGO[/red]"

            table.add_row(data, video, tipo, f"{area}%", str(intens), aval)
            
            total_risco += area
            contagem += 1

    console.print(table)

    # Cálculo da Média para "Aprendizado"
    if contagem > 0:
        media_historica = total_risco / contagem
        console.print(f"\n[bold]Média de Risco Histórica:[/bold] [cyan]{media_historica:.2f}%[/cyan]")
        
        # O "Cérebro" do script: Comparação com o último vídeo
        ultimo_risco = logs[0]["analises"][0]["inteligencia_extraida"]["area_ativa_percentual"]
        
        if ultimo_risco > media_historica * 1.2:
            console.print(Panel("[bold red]ALERTA:[/bold red] O risco do último vídeo está [bold]20% ACIMA[/bold] da média histórica!", border_style="red"))
        else:
            console.print(Panel("[bold green]ESTÁVEL:[/bold green] As condições atuais estão dentro do padrão histórico.", border_style="green"))

if __name__ == "__main__":
    analisar_historico()
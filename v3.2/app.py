from math import e
import os
import processor
import random
from rich.console import Console
from colorsys import hsv_to_rgb
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

console = Console()
rstep = random.random()
def rainbow(name: str, step: float) -> Text:
    text = Text()
    for i, char in enumerate(name):
        hue = (step + (i / len(name))) % 1.0
        r, g, b = [int(x * 255) for x in hsv_to_rgb(hue, 1.0, 1.0)]
        text.append(char, style=f"rgb({r},{g},{b})")
    return text
rgbd = rainbow("Mr Koala", rstep)

def main():
    # Path config
    base_dir = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.join(base_dir, 'data', 'input')
    output_base = os.path.join(base_dir, 'data', 'output')
    # Ensure directories exist
    os.makedirs(input_path, exist_ok=True)
    os.makedirs(output_base, exist_ok=True)

    panel_content = Text.assemble(
        ["RIP CURRENT - MONITOR v3.2\n", "bold purple"],
        "Análise de Vídeos para Detecção de Correntes de Retorno\n",
        "Desenvolvido por ", rgbd, "\n"
    )
    console.print(Panel.fit(
        panel_content,
        border_style="magenta"  
    ))

    videos = [f for f in os.listdir(input_path) if f.endswith(('.mp4', '.mov', '.avi'))]
    if not videos:
        console.print("[bold red]❌ Nenhum vídeo encontrado em data/input/[/bold red]")
        return
    
    table = Table(title="Videos", header_style="bold purple")
    table.add_column("ID", justify="center")
    table.add_column("Name", justify="left")
    for i, v in enumerate(videos): 
        table.add_row(str(i + 1), v)
    console.print(table)

    try:
        escolha = console.input("\n[bold yellow]❯ ID:[/bold yellow] ")
        if not escolha.isdigit() or not (0 < int(escolha) <= len(videos)):
            console.print("[bold red]❌ ID inválido![/bold red]")
            return
        video_file = videos[int(escolha) - 1]
        video_path = os.path.join(input_path, video_file) 
        console.print(f"[bold green]✅ Vídeo selecionado:[/bold green] {video_file}")
        console.print("\n[bold magenta] Etapas:[/bold magenta]")
        console.print("\n[bold magenta]1[/bold magenta] - Pré-processamento")
        modo = console.input("[bold yellow]❯ Opção: [/bold yellow]")
        
        if modo == "1":
            processor.calibrator(video_path)

        else:
            console.print("[bold red]❌ Opção inválida![/bold red]")

    except Exception as e:
        console.print(f"[bold red]❌ Erro ao processar o vídeo: {e}[/bold red]")

if __name__ == "__main__":
    main()
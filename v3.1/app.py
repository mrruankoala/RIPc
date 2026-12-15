from colorsys import hsv_to_rgb
import os
import processor
import random
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from utils import criar_pasta_experimento, registrar_no_log_mestre 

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
        ["RIP CURRENT - MONITOR v3.1\n", "bold purple"],
        "Análise de Vídeos para Detecção de Correntes de Retorno\n",
        "Desenvolvido por ", rgbd, "\n"
    )

    console.print(Panel.fit(
        panel_content,
        border_style="magenta"  
    ))

    # Video listing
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
        # Video & Mode Selection
        escolha = console.input("\n[bold yellow]❯ ID:[/bold yellow] ")
        idx = int(escolha) - 1
        v_path = os.path.join(input_path, videos[idx])

        console.print("\n[bold purple][1][/bold purple] Calibrar Sensor (Sensibilidade/Aprendizado)")
        console.print("[bold purple][2][/bold purple] Iniciar Análise Completa (Assinatura + ROI + Heatmap)")
        modo = console.input("\n[bold yellow]❯ Opção: [/bold yellow]")

        # Calibration Mode
        if modo == "1":
            processor.rodar_calibrador_especifico(v_path, "heatmap")
            return

        # Full Analysis Mode
        pasta_dest, id_exp = criar_pasta_experimento(output_base)
        resultados = {}

        with Progress(
            SpinnerColumn(), 
            TextColumn("[progress.description]{task.description}"), 
            BarColumn(), 
            TaskProgressColumn(), 
            console=console
        ) as progress:
            
            # PASSO A: Gerar Assinatura Visual (Revela onde há mais textura/redemoinho no tempo)
            task_1 = progress.add_task("[green]Gerando Assinatura Visual (Mapa Base)...", total=100)
            res_assinatura = processor.processar_analise_cartesiana(
                v_path, pasta_dest, id_exp, "assinatura_visual", 
                callback=lambda p: progress.update(task_1, completed=p)
            )
            
            # PASSO B: Seleção de ROI (Abre a imagem da assinatura para você marcar o perigo)
            # Como a assinatura revela os redemoinhos como "manchas", fica fácil desenhar o ROI
            progress.stop() # Para a barra de progresso para abrir a janela de ROI
            console.print("\n[bold green]➜ DESENHE O RETÂNGULO NA ÁREA DE RISCO E PRESSIONE 'ENTER' OU 'ESPAÇO'[/bold green]")
            roi = processor.selecionar_area_interesse(res_assinatura['imagem_raw'])
            progress.start()
            
            # PASSO C: Heatmap focado na ROI
            task_2 = progress.add_task("[red]Analisando Heatmap de Fluxo na ROI...", total=100)
            res_heatmap = processor.processar_analise_cartesiana(
                v_path, pasta_dest, id_exp, "heatmap", 
                callback=lambda p: progress.update(task_2, completed=p),
                roi=roi
            )
            
            resultados = {"assinatura_visual": res_assinatura, "heatmap": res_heatmap}

        # 4. Relatório Final
        registrar_no_log_mestre(id_exp, videos[idx], resultados)
        
        area_perigo = res_heatmap["dados_aprendizado"]["area_ativa_percentual"]
        
        # Lógica de Alerta para o Snow (Ajuste conforme necessário)
        if area_perigo > 10.0:
            status = "[bold red]⚠️ CRÍTICO: ALTO FLUXO DETECTADO[/bold red]"
        elif area_perigo > 3.0:
            status = "[bold yellow]🟡 ALERTA: MOVIMENTAÇÃO SUSPEITA[/bold yellow]"
        else:
            status = "[bold green]✅ SEGURO: ÁGUA ESTÁVEL[/bold green]"

        res_table = Table(title=f"📊 RESULTADO EXPERIMENTO sr{id_exp}")
        res_table.add_column("Métrica"); res_table.add_column("Valor")
        res_table.add_row("Vídeo Analisado", videos[idx])
        res_table.add_row("Atividade na ROI", f"{area_perigo}%")
        res_table.add_row("Status Snow", status)
        
        console.print("\n", res_table)
        console.print(f"\n[bold blue]📂 Resultados salvos em:[/bold blue] {pasta_dest}")

    except Exception as e:
        console.print(f"[bold red]❌ Erro no Processamento:[/bold red] {e}")

if __name__ == "__main__":
    main()
import os
import json
from datetime import datetime

def criar_pasta_experimento(base_path):
    """
    Cria a hierarquia de pastas. Garante que data/output/exp_sr... exista.
    """
    try:
        if not os.path.exists(base_path):
            os.makedirs(base_path, exist_ok=True)

        id_exp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pasta_dest = os.path.join(base_path, f"exp_sr{id_exp}")
        
        os.makedirs(pasta_dest, exist_ok=True)
        return pasta_dest, id_exp
    except Exception as e:
        print(f"❌ Erro ao criar pastas: {e}")
        raise

def registrar_no_log_mestre(id_exp, v_nome, resultados):
    """
    Documenta não apenas os caminhos das imagens, mas os dados numéricos 
    para futuro treinamento de modelos e comparação de risco.
    """
    log_path = os.path.join("data", "log_mestre.json")
    os.makedirs("data", exist_ok=True)
    
    nova_entrada = {
        "id_experimento": id_exp,
        "video_original": v_nome,
        "data_processamento": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "resumo_seguranca": "Avaliado",
        "analises": []
    }

    # Itera sobre os resultados acumulados pelo app.py
    for tipo, dados in resultados.items():
        caminho_abs = dados.get("caminho_overlay", "N/A")
        caminho_relativo = os.path.relpath(caminho_abs) if caminho_abs != "N/A" else "N/A"
        
        # Extraímos os dados de aprendizado gerados no processor.py
        metricas = dados.get("dados_aprendizado", {})
        
        info_analise = {
            "tipo": tipo.upper(),
            "caminho_visual": caminho_relativo,
            "inteligencia_extraida": {
                "area_ativa_percentual": metricas.get("area_ativa_percentual", 0),
                "intensidade_max": metricas.get("intensidade_max", 0),
                "ponto_critico_xy": metricas.get("coordenada_perigo", (0, 0))
            }
        }
        nova_entrada["analises"].append(info_analise)
    
    # Persistência Segura
    logs_existentes = []
    if os.path.exists(log_path):
        try:
            with open(log_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if content:
                    logs_existentes = json.loads(content)
        except (json.JSONDecodeError, IOError):
            logs_existentes = []
    
    # Adiciona o novo experimento ao topo da lista
    logs_existentes.insert(0, nova_entrada)
    
    try:
        with open(log_path, 'w', encoding='utf-8') as f:
            json.dump(logs_existentes, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"❌ Erro ao gravar log: {e}")

def carregar_configuracoes():
    """
    Retorna os parâmetros que o processor usa para 'enxergar'.
    No futuro, esses valores podem ser ajustados por IA.
    """
    return {
        "threshold_perigo": 0.7,      # Sensibilidade para considerar "área ativa"
        "escala_mini": 640,           # Resolução de processamento
        "skip_frames": 3              # Otimização para o i5
    }
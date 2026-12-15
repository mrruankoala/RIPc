import numpy as np
import cv2
import os
import json
from rich.console import Console

console = Console()
CONFIG_PATH = "data/config_calibragem.json"

# CLAHE: Revelador de texturas para perfurar a opacidade da água e ver areia/redemoinhos.
revelador_textura = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(8,8))

def carregar_memorias():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:  # Specific exception:
                return {}
    return {}

def salvar_memoria(tipo, p1, p2):
    configs = carregar_memorias()
    configs[tipo] = {"p1": p1, "p2": p2}
    os.makedirs("data", exist_ok=True)
    with open(CONFIG_PATH, 'w') as f:
        json.dump(configs, f, indent=4)
    console.print(f"\n[bold green]🧠 APRENDIZADO SALVO:[/bold green] {tipo.upper()} (S: {p1}, A: {p2})")

def selecionar_area_interesse(imagem_base):
    # Força a imagem de seleção a ter 640x360 para precisão dos cálculos
    imagem_selecao = cv2.resize(imagem_base, (640, 360))
    NOME_JANELA = "DELIMITAR AREA DE RISCO"
    
    cv2.namedWindow(NOME_JANELA, cv2.WINDOW_AUTOSIZE)
    roi = cv2.selectROI(NOME_JANELA, imagem_selecao, fromCenter=False, showCrosshair=True)
    
    cv2.destroyWindow(NOME_JANELA)
    cv2.waitKey(1) # Necessário para o Windows processar o fechamento
    return roi

def processar_analise_cartesiana(v_path, pasta_dest, id_exp, tipo_analise, callback=None, roi=None):
    # Busca calibração. Padrão: Sensibilidade 25, Aprendizado 10 (0.0010)
    memoria = carregar_memorias().get(tipo_analise, {"p1": 25, "p2": 10})
    
    cap = cv2.VideoCapture(v_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    largura_orig, altura_orig = int(cap.get(3)), int(cap.get(4))
    largura_proc, altura_proc = 640, 360 

    nome_janela_proc = f"ANALISANDO: {tipo_analise.upper()}"
    cv2.namedWindow(nome_janela_proc, cv2.WINDOW_NORMAL)

    matriz_acumulada = np.zeros((altura_proc, largura_proc), dtype=np.float32)
    
    # Sincronizado com Calibrador: history=1000
    subtrator = cv2.createBackgroundSubtractorMOG2(history=1000, varThreshold=memoria["p1"], detectShadows=False)
    
    frame_atual = 0
    ultimo_frame_full = None

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break
        
        frame_atual += 1
        frame_mini = cv2.resize(frame, (largura_proc, altura_proc))
        ultimo_frame_full = frame.copy()

        # --- PRE-PROCESSAMENTO ---
        gray = cv2.cvtColor(frame_mini, cv2.COLOR_BGR2GRAY)
        gray_revelado = revelador_textura.apply(gray)

        if roi and (roi[2] > 0 and roi[3] > 0):
            x, y, w, h = roi
            mask = np.zeros((altura_proc, largura_proc), dtype=np.uint8)
            mask[y:y+h, x:x+w] = 255
            gray_revelado = cv2.bitwise_and(gray_revelado, gray_revelado, mask=mask)

        visual_feedback = None

        if tipo_analise == "heatmap":
            # ESCALA SINCRONIZADA EM 10.000
            taxa = memoria["p2"] / 10000.0
            res = subtrator.apply(gray_revelado, learningRate=taxa)
            matriz_acumulada += res
            visual_feedback = cv2.applyColorMap(res, cv2.COLORMAP_JET)
        
        elif tipo_analise == "assinatura_visual":
            cv2.accumulateWeighted(gray_revelado, matriz_acumulada, 0.05)
            visual_feedback = cv2.cvtColor(gray_revelado, cv2.COLOR_GRAY2BGR)

        if visual_feedback is not None:
            display = cv2.addWeighted(frame_mini, 0.5, visual_feedback, 0.5, 0)
            cv2.imshow(nome_janela_proc, display)

        if callback: callback((frame_atual / total_frames) * 100)
        if cv2.waitKey(1) & 0xFF == ord('q'): break

    cap.release()
    cv2.destroyWindow(nome_janela_proc)
    
    if ultimo_frame_full is None: return None

    # --- MÉTRICAS E SALVAMENTO ---
    min_val, max_val, _, max_loc = cv2.minMaxLoc(matriz_acumulada)
    area_ativa = np.sum(matriz_acumulada > (max_val * 0.7))
    porcentagem_atividade = (area_ativa / (largura_proc * altura_proc)) * 100
    
    res_path = os.path.join(pasta_dest, f"resultado_{tipo_analise}_{id_exp}.png")
    matriz_final = cv2.resize(matriz_acumulada, (largura_orig, altura_orig))
    
    if tipo_analise == "assinatura_visual":
        resultado_final = cv2.convertScaleAbs(matriz_final)
    else:
        norm_final = cv2.normalize(matriz_final, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        color_overlay = cv2.applyColorMap(norm_final, cv2.COLORMAP_JET)
        resultado_final = cv2.addWeighted(ultimo_frame_full, 0.6, color_overlay, 0.4, 0)
    
    cv2.imwrite(res_path, resultado_final)
    
    return {
        "tipo": tipo_analise, 
        "caminho_overlay": res_path, 
        "imagem_raw": resultado_final,
        "dados_aprendizado": {
            "area_ativa_percentual": round(float(porcentagem_atividade), 2),
            "coordenada_perigo": max_loc
        }
    }

def rodar_calibrador_especifico(v_path, tipo_analise): 
    cap = cv2.VideoCapture(v_path)
    nome = f"CALIBRANDO: {tipo_analise.upper()}"
    
    cv2.namedWindow(nome, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(nome, 950, 650) 
    
    # Carrega memória ou inicia com valores seguros (p2=10 -> 0.0010)
    memoria = carregar_memorias().get(tipo_analise, {"p1": 25, "p2": 10})
    
    cv2.createTrackbar("Sensibilidade", nome, memoria["p1"], 255, lambda x: None)
    cv2.createTrackbar("Aprendizado", nome, memoria["p2"], 1000, lambda x: None)

    subtrator = cv2.createBackgroundSubtractorMOG2(history=1000, detectShadows=False)

    while True:
        ret, frame = cap.read()
        if not ret: 
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue
        
        frame_mini = cv2.resize(frame, (640, 360))
        gray = cv2.cvtColor(frame_mini, cv2.COLOR_BGR2GRAY)
        gray_revelado = revelador_textura.apply(gray)
        
        p1 = cv2.getTrackbarPos("Sensibilidade", nome)
        p2 = cv2.getTrackbarPos("Aprendizado", nome)
        
        # ATUALIZAÇÃO EM TEMPO REAL PARA CALIBRAGEM
        subtrator.setVarThreshold(p1)
        taxa_real = p2 / 10000.0 # ESCALA SINCRONIZADA EM 10.000
        
        res = subtrator.apply(gray_revelado, learningRate=taxa_real)
        visual = cv2.applyColorMap(res, cv2.COLORMAP_JET)
        
        feedback = cv2.addWeighted(frame_mini, 0.5, visual, 0.5, 0)
        
        cv2.putText(feedback, f"SENS (p1): {p1} | TAXA (p2/10000): {taxa_real:.4f}", (15, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        cv2.putText(feedback, "Q: Salvar e Sair | Mouse: Arrastar Sliders", (15, 340), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        cv2.imshow(nome, feedback)
        if (cv2.waitKey(30) & 0xFF == ord('q')):
            salvar_memoria(tipo_analise, p1, p2)
            break
            
    cap.release()
    cv2.destroyWindow(nome)
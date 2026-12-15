import cv2
import numpy as np
import os
import re
from tqdm import tqdm

# --- UTILITÁRIOS ---
def obter_proximo_numero(pasta_output, prefixo="sr"):
    if not os.path.exists(pasta_output): os.makedirs(pasta_output)
    ficheiros = os.listdir(pasta_output)
    numeros = [int(m.group(1)) for f in ficheiros if (m := re.search(prefixo + r"(\d+)", f))]
    return max(numeros) + 1 if numeros else 1

def delimitar_regiao_perigo(t_gray, img_bgr):
    """Detecta e contorna a mancha da valeta usando thresholding adaptativo."""
    blur = cv2.GaussianBlur(t_gray, (25, 25), 0)
    media_local = np.mean(blur)
    _, mascara = cv2.threshold(blur, media_local * 0.88, 255, cv2.THRESH_BINARY_INV)
    
    kernel = np.ones((15, 15), np.uint8)
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_OPEN, kernel)
    contornos, _ = cv2.findContours(mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    areas_detectadas = 0
    for cnt in contornos:
        if cv2.contourArea(cnt) > 8000:
            areas_detectadas += 1
            overlay = img_bgr.copy()
            cv2.drawContours(img_bgr, [cnt], -1, (0, 0, 255), 3)
            cv2.fillPoly(overlay, [cnt], (0, 0, 150))
            cv2.addWeighted(overlay, 0.3, img_bgr, 0.7, 0, img_bgr)
    return img_bgr, areas_detectadas

def desenhar_diagnostico(img, info_setas=None):
    h, w = img.shape[:2]
    rows, cols = 3, 5
    dy, dx = h//rows, w//cols
    for i in range(1, cols): cv2.line(img, (i * dx, 0), (i * dx, h), (255, 120, 0), 1)
    for j in range(1, rows): cv2.line(img, (0, j * dy), (w, j * dy), (255, 120, 0), 1)
    for r in range(rows):
        for c in range(cols):
            cv2.putText(img, f"{chr(65+r)}{c+1}", (c*dx+10, r*dy+30), 1, 1, (255, 120, 0), 1)
            if info_setas and (r, c) in info_setas:
                vx, vy = info_setas[(r, c)]
                centro = (c*dx + dx//2, r*dy + dy//2)
                ponta = (int(centro[0] + vx * 30), int(centro[1] + vy * 30))
                cv2.arrowedLine(img, centro, ponta, (255, 255, 0), 3, tipLength=0.3)
    return img

# --- MOTOR PRINCIPAL ---
def processar_experimento_completo(video_path):
    output_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../data/output'))
    num = obter_proximo_numero(output_dir)
    
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    frames_gray = []
    frames_color = []
    
    nome_janela = f"MONITORIZACAO LIVE sr{num}"
    cv2.namedWindow(nome_janela, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(nome_janela, 1600, 450)
    cv2.setWindowProperty(nome_janela, cv2.WND_PROP_TOPMOST, 1)

    print(f"\n[INICIANDO] Analisando Video: {os.path.basename(video_path)}")
    
    # Barra de progresso integrada
    with tqdm(total=total_frames, desc="Processando Frames", unit="fr") as pbar:
        count = 0
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret: break
            
            if count % max(int(fps/2), 1) == 0:
                resized = cv2.resize(frame, (1280, 720))
                f_gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
                frames_gray.append(f_gray)
                frames_color.append(resized)

                # Visualização lado a lado
                pvisual = cv2.resize(resized, (800, 450))
                mapa_risco = pvisual.copy()
                mapa_risco, _ = delimitar_regiao_perigo(cv2.cvtColor(pvisual, cv2.COLOR_BGR2GRAY), mapa_risco)

                comparacao = np.hstack((pvisual, mapa_risco))
                cv2.putText(comparacao, f"ORIGINAL | ANALISE sr{num}", (20, 30), 1, 1.2, (255,255,255), 2)
                cv2.imshow(nome_janela, comparacao)
                
            count += 1
            pbar.update(1)
            if cv2.waitKey(1) & 0xFF == ord('q'): break
    
    cap.release()
    cv2.destroyAllWindows()

    if not frames_gray: return

    # Relatório Final no Terminal
    print(f"\n{'='*50}\nRELATORIO FINAL - SCAN sr{num}\n{'='*50}")
    
    t_gray = np.mean(frames_gray, axis=0).astype(np.uint8)
    t_color = np.mean(frames_color, axis=0).astype(np.uint8)
    flow = cv2.calcOpticalFlowFarneback(frames_gray[0], frames_gray[-1], None, 0.5, 3, 15, 3, 5, 1.2, 0)
    
    info_setas = {}
    h, w = 720, 1280
    dy, dx = h//3, w//5
    
    for r in range(rows := 3):
        media_linha = np.mean(t_gray[r*dy:(r+1)*dy, :])
        for c in range(cols := 5):
            brilho = np.mean(t_gray[r*dy:(r+1)*dy, c*dx:(c+1)*dx])
            status = "ESTAVEL"
            if brilho < (media_linha * 0.88):
                status = "!!! PERIGO !!!"
                roi_flow = flow[r*dy:(r+1)*dy, c*dx:(c+1)*dx]
                info_setas[(r, c)] = (np.mean(roi_flow[..., 0])*6, np.mean(roi_flow[..., 1])*6)
            
            # Print apenas dos quadrantes de interesse ou todos
            if status == "!!! PERIGO !!!":
                print(f"Quadrante {chr(65+r)}{c+1} | Brilho: {brilho:.2f} | STATUS: {status}")

    # Geração dos arquivos finais
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
    diag_img = cv2.cvtColor(clahe.apply(t_gray), cv2.COLOR_GRAY2BGR)
    
    diag_img, n_valetas = delimitar_regiao_perigo(t_gray, diag_img)
    diag_final = desenhar_diagnostico(diag_img, info_setas)
    cor_final = desenhar_diagnostico(t_color, info_setas)

    cv2.imwrite(os.path.join(output_dir, f"sr{num}_diag.webp"), diag_final)
    cv2.imwrite(os.path.join(output_dir, f"sr{num}_cor.webp"), cor_final)
    
    print(f"\n[FIM] {n_valetas} regiao(oes) de perigo encontradas.")
    print(f"[ARQUIVOS] sr{num}_diag.webp e sr{num}_cor.webp salvos em data/output.")

# --- MENU ---
def menu():
    base = os.path.dirname(__file__)
    inp = os.path.abspath(os.path.join(base, '../data/input'))
    if not os.path.exists(inp): os.makedirs(inp)
    vids = [f for f in os.listdir(inp) if f.endswith(('.mp4', '.mov', '.avi'))]
    
    print("\n" + "-"*30 + "\n  RIP CURRENT MONITOR v2.0\n" + "-"*30)
    for i, v in enumerate(vids): print(f"[{i+1}] {v}")
    
    op = input("\nEscolha o vídeo (0 para sair): ")
    if op.isdigit() and 0 < int(op) <= len(vids):
        processar_experimento_completo(os.path.join(inp, vids[int(op)-1]))

if __name__ == "__main__":
    menu()
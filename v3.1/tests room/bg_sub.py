import os
import re
import cv2
from tqdm import tqdm
import numpy as np

def next_try(pasta_output, prefixo="sr"):
    if not os.path.exists(pasta_output): os.makedirs(pasta_output)
    ficheiros = os.listdir(pasta_output)
    numeros = [int(m.group(1)) for f in ficheiros if (m := re.search(prefixo + r"(\d+)", f))]
    return max(numeros) + 1 if numeros else 1

def danger_zone(gray_frame, mapa_risco):
    pass

def bg_isolate(video_path):
    output_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../data/output'))
    num = next_try(output_dir)
    
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    lar = 720
    alt = 480

    frames_gray = []
    frames_color = []

    print(f"\n[INICIANDO] Analisando Video: {os.path.basename(video_path)}")
    

    with tqdm(total=total_frames, desc="Processando Frames", unit="fr") as pbar:
        count = 0
        while cap.isOpened():
            ret, frame = cap.read()

            if count % max(int(fps/2), 1) == 0:
                true_color = cv2.resize(frame, (lar, alt))
                gray = cv2.cvtColor(true_color, cv2.COLOR_BGR2GRAY)
                frames_gray.append(gray)
                frames_color.append(true_color)
                
                comparation = np.hstack((true_color, cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)))
                cv2.putText(comparation, f"ORIGINAL | BG SUBTRACTION sr{num}", (20, 30), 1, 1.2, (255,255,255), 2)
                cv2.imshow(f"MONITORIZACAO LIVE sr{num}", comparation)

            count += 1    
            pbar.update(1)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    cap.release()
    cv2.destroyAllWindows()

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
        bg_isolate(os.path.join(inp, vids[int(op)-1]))

if __name__ == "__main__":
    menu()
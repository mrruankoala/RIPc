import cv2 as cv
import numpy as np
import matplotlib.pyplot as plt

clahe = cv.createCLAHE(clipLimit=4.0, tileGridSize=(8,8))

# Pré-processamento

def calibrator(v_path):
    cap = cv.VideoCapture(v_path)
    ret, frame = cap.read()
    if not ret:
        print("❌ Erro: Não foi possível ler o vídeo.")
        return
    
    cap.set(cv.CAP_PROP_POS_FRAMES, 0)

    nome = "Calibrator"
    cv.namedWindow(nome, cv.WINDOW_NORMAL)
    cv.resizeWindow(nome, 950,650)

    mem = [25, 10]

    cv.createTrackbar("Sensibilidade", nome, mem[0], 255, lambda x: None)
    cv.createTrackbar("Aprendizado", nome, mem[1], 1000, lambda x: None)

    sub = cv.createBackgroundSubtractorMOG2(history=1000, detectShadows=False)
    acc_preview = np.zeros((360, 640), dtype=np.float32)

    while True:
        ret, frame = cap.read()
        if not ret:
            cap.set(cv.CAP_PROP_POS_FRAMES, 0)
            continue

        frame_mini = cv.resize(frame, (640, 360))
        gray = cv.cvtColor(frame_mini, cv.COLOR_BGR2GRAY)
        clahe_map = clahe.apply(gray)

        
        mem[0] = cv.getTrackbarPos("Sensibilidade", nome)
        mem[1] = cv.getTrackbarPos("Aprendizado", nome)

        sub.setVarThreshold(mem[0])
        rrate = mem[1] / 10000.0

        res = sub.apply(clahe_map, learningRate=rrate)
        acc_preview += res

        visual = cv.applyColorMap(res, cv.COLORMAP_JET)
        mean = cv.addWeighted(frame_mini, .5, visual, .5, 0)
        cv.imshow(nome, mean)
        
        if (cv.waitKey(30) & 0xFF == ord('q')):
            print(f"\n[INFO] Parâmetros fixados: Sensibilidade={mem[0]}, Taxa={rrate}")
            
            # --- PARADA PARA INSPEÇÃO COM MATPLOTLIB ---
            # Normalizamos o que foi acumulado no preview para exibir
            norm_preview = cv.normalize(acc_preview, None, 0, 255, cv.NORM_MINMAX).astype(np.uint8)
            
            plt.figure("Checkpoint de Análise - Snow Rip Current", figsize=(10, 5))
            
            plt.subplot(1, 2, 1)
            plt.title("Último Frame (Grayscale + CLAHE)")
            plt.imshow(clahe_map, cmap='gray')
            plt.axis('off')

            plt.subplot(1, 2, 2)
            plt.title("Mapa de Calor Acumulado (Preview)")
            plt.imshow(norm_preview, cmap='jet')
            plt.colorbar()
            plt.axis('off')

            print("[SISTEMA] Feche a janela do gráfico para prosseguir para o próximo passo.")
            plt.show() # O código pausa aqui até você fechar a janela do gráfico
            
            break

    cap.release()
    cv.destroyAllWindows()
            
        




'''
def run_prepros(video_path, output_base):
    print(f"Pré-processando vídeo: {video_path}")

    cap = cv.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Não foi possível abrir o vídeo: {video_path}")
    tframes = int(cap.get(cv.CAP_PROP_FRAME_COUNT))
    rlag, ralt = int(cap.get(3)), int(cap.get(4))
    plag, palt = 640, 360

    nome = f"Pre-processamento {os.path.basename(video_path)}"
    cv.namedWindow(nome, cv.WINDOW_NORMAL)
    cv.resizeWindow(nome, 1280, 720)

    gray_frames = []
    color_frames = []

    with tqdm(total=props[3], desc="Pré-processando Frames", unit="fr") as pbar:
        count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if count % max(int(props[2]/5), 1) == 0:
                gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
                gray_frames.append(gray)
                color_frames.append(frame)

                comparacao = np.hstack((cv.resize(frame, (640, 360)), cv.resize(cv.cvtColor(gray, cv.COLOR_GRAY2BGR), (640, 360))))
                cv.putText(comparacao, "ORIGINAL | GRAY", (20, 30), 1, 1.2, (255,255,255), 2)
                cv.imshow("Pré-processamento", comparacao)

            pbar.update(1)
            count += 1
            if cv.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv.destroyAllWindows()
'''
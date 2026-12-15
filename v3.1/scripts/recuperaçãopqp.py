import subprocess
import os

def recuperar_tudo():
    # 1. Obtém a lista de todas as hashes perdidas
    try:
        resultado = subprocess.check_output(['git', 'fsck', '--lost-found'], stderr=subprocess.STDOUT).decode()
    except subprocess.CalledProcessError:
        print("Erro: Git não encontrou ficheiros perdidos ou a pasta .git foi removida.")
        return

    blobs = [line.split()[2] for line in resultado.split('\n') if 'dangling blob' in line]
    
    if not blobs:
        print("Nenhum 'dangling blob' encontrado para recuperação.")
        return

    if not os.path.exists('recuperado'):
        os.makedirs('recuperado')

    print(f"Encontrados {len(blobs)} ficheiros. Iniciando identificação...")

    for hash_id in blobs:
        # Extrai o conteúdo do blob
        conteudo = subprocess.check_output(['git', 'show', hash_id])
        
        # 2. Identificação Inteligente do Conteúdo
        if b'import cv2' in conteudo or b'def processar' in conteudo:
            nome_arq = f"script_scan_{hash_id[:5]}.py"
            tipo = "SCRIPT PYTHON (O cérebro do projeto)"
        elif b'RIFF' in conteudo and b'WEBP' in conteudo:
            nome_arq = f"imagem_scan_{hash_id[:5]}.webp"
            tipo = "IMAGEM WEBP (O resultado do scan)"
        elif b'PNG' in conteudo or b'JFIF' in conteudo:
            nome_arq = f"imagem_temp_{hash_id[:5]}.jpg"
            tipo = "IMAGEM (Possível frame ou textura)"
        else:
            nome_arq = f"desconhecido_{hash_id[:5]}.txt"
            tipo = "OUTROS (Metadados ou logs)"

        # Salva na pasta de recuperação
        with open(f"recuperado/{nome_arq}", "wb") as f:
            f.write(conteudo)
        
        print(f"[+] {hash_id[:10]}... -> {nome_arq} | Tipo: {tipo}")

    print("\n[SUCESSO] Todos os ficheiros foram salvos na pasta 'recuperado'.")

if __name__ == "__main__":
    recuperar_tudo()
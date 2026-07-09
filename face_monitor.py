import requests
import time
import json
import os

# ==========================================
# CONFIGURAÇÕES DA API FACECHECK.ID
# ==========================================
API_TOKEN = os.environ.get("FACECHECK_API_TOKEN", "usl9by47jbGlR4RaxlDR8josGWRkhn+lg5Ltf9sqELTGT52M8nijdD9GbFSvuPku0zee5EEVChI=")
BASE_URL = "https://facecheck.id/api"

def upload_image_to_search(image_path):
    """
    Faz o upload de uma imagem para o FaceCheck.ID e inicia a busca.
    Retorna o id_search.
    """
    if not os.path.exists(image_path):
        print(f"Erro: Arquivo não encontrado - {image_path}")
        return None

    url = f"{BASE_URL}/upload_pic"
    headers = {
        "Authorization": f"{API_TOKEN}"
    }

    try:
        with open(image_path, "rb") as image_file:
            # A API exige que o campo do arquivo se chame 'images', não 'image'
            files = {"images": image_file}
            response = requests.post(url, headers=headers, files=files)
            
            if response.status_code == 200:
                data = response.json()
                print(f"[Debug da API] Resposta completa: {data}")
                
                if data.get("id_search"):
                    print(f"[Sucesso] Imagem enviada! ID da Busca: {data['id_search']}")
                    return data["id_search"]
                else:
                    print(f"[Erro] A API retornou 200 OK, mas sem um id_search válido.")
            else:
                print(f"[Erro] Código {response.status_code}: {response.text}")
    except Exception as e:
        print(f"[Erro] Exceção durante o upload: {e}")
    
    return None

def poll_search_results(id_search, max_retries=60):
    """
    Faz o polling (checa periodicamente) até que a busca seja concluída (progress = 100).
    """
    url = f"{BASE_URL}/search"
    headers = {
        "Authorization": f"{API_TOKEN}"
    }
    
    data_payload = {
        "id_search": id_search
    }

    print("[Info] Aguardando resultados da busca...")
    for _ in range(max_retries):
        try:
            response = requests.post(url, headers=headers, json=data_payload)
            if response.status_code == 200:
                data = response.json()
                
                # Exemplo de tratamento de progresso. A API pode ter estrutura diferente dependendo da versão
                progress = data.get("progress", 0)
                print(f"Progresso: {progress}%...")

                if progress == 100:
                    return data.get("urls", []) # URLs encontradas com o rosto
            else:
                print(f"[Erro] Código {response.status_code} no polling: {response.text}")
                break
        except Exception as e:
            print(f"[Erro] Exceção durante o polling: {e}")
            
        time.sleep(5) # Aguarda 5 segundos antes da próxima checagem
        
    print("[Erro] Timeout ao buscar os resultados.")
    return None

def save_results(results, output_file="resultados_busca.json"):
    """
    Salva os links e resultados encontrados em um arquivo JSON.
    """
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)
    print(f"[Sucesso] Resultados salvos em {output_file}")

def main():
    print("=== FaceCheck.ID Digital Footprint Monitor ===")
    
    # Caminho da foto que você quer buscar na internet
    image_to_search = input("Digite o caminho da imagem que deseja buscar (ex: ./minha_foto.jpg): ").strip().strip('"').strip("'")
    
    id_search = upload_image_to_search(image_to_search)
    
    if id_search:
        results = poll_search_results(id_search)
        if results:
            print(f"\nBusca concluída! Foram encontrados {len(results)} resultados.")
            save_results(results)
            # Exibir alguns no console
            for res in results[:5]:
                print(f"- {res}")
        else:
            print("\nNenhum resultado encontrado ou a busca falhou.")
    else:
        print("\nA busca não pôde ser iniciada.")

if __name__ == "__main__":
    main()

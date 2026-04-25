import pandas as pd
from playwright.sync_api import sync_playwright
import re
import time
import sys
import os

def main():
    print("🤖 Iniciando Robô do Google Maps...")
    
    # 1. CARREGAMENTO DOS DADOS BASE
    # Define o caminho para a planilha na pasta data/
    base_dir = os.path.dirname(os.path.abspath(__.__file__)) if '__file__' in locals() else os.getcwd()
    file_path = os.path.join(base_dir, 'data', 'sample_locations.xlsx')
    output_path = os.path.join(base_dir, 'data', 'output_distances.xlsx')
    
    if not os.path.exists(file_path):
        print(f"❌ Erro: Arquivo não encontrado em {file_path}")
        return
        
    df = pd.read_excel(file_path)
    
    # Extrai colunas para listas (Ajuste os nomes das colunas conforme sua planilha)
    lojas = df['LOJA FORMATADA'].tolist()
    ceps = df['CEP'].tolist()
    
    resultados = []
    
    # Calcula total de iterações da matriz (Origem x Destino)
    total = len(lojas) * len(lojas)
    contador = 0
    
    # 2. INICIALIZAÇÃO DO MOTOR HEADLESS
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        # OTIMIZAÇÃO CRÍTICA DE BANDA:
        # Intercepta as requisições de rede da página e bloqueia recursos pesados.
        page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "media", "font"] else route.continue_())
        
        # 3. LÓGICA DA MATRIZ CARTESIANA
        for i in range(len(lojas)):
            for j in range(len(lojas)):
                contador += 1
                loja_origem = lojas[i]
                loja_destino = lojas[j]
                
                # Se origem for igual a destino, a distância lógica é zero.
                if i == j:
                    distancia = "0"
                else:
                    origin = f"{str(ceps[i]).strip()}"
                    destination = f"{str(ceps[j]).strip()}"
                    
                    # Constrói a URL direta de roteamento do Maps (TravelMode = Driving)
                    url = f"https://www.google.com/maps/dir/?api=1&origin={origin}&destination={destination}&travelmode=driving"
                    
                    try:
                        # Aguarda apenas até a estrutura principal da página carregar
                        page.goto(url, wait_until="domcontentloaded")
                        
                        # ESTRATÉGIA DE ESPERA DINÂMICA
                        try:
                            page.wait_for_selector("div[data-trip-index='0']", timeout=10000)
                        except:
                            time.sleep(5)
                            try:
                                page.wait_for_selector("div[data-trip-index='0']", timeout=5000)
                            except:
                                pass
                                
                        # Pequena pausa extra para as rotas alternativas carregarem
                        time.sleep(1.5)
                        
                        # 4. EXTRAÇÃO INTELIGENTE DA MENOR ROTA
                        trip_elements = page.query_selector_all("div[data-trip-index]")
                        
                        min_dist = float('inf')
                        achou_distancia = False
                        
                        for el in trip_elements:
                            content = el.inner_text()
                            
                            # REGEX: Captura números e extrai km/m exatamente
                            matches = re.findall(r'(\d+(?:,\d+)?)\s*(km|m)\b', content)
                            
                            if matches:
                                val, unit = matches[-1]
                                
                                # Normaliza unidades para Kilometers
                                if unit == 'm':
                                    dist_km = float(val.replace(',', '.')) / 1000
                                else:
                                    dist_km = float(val.replace(',', '.'))
                                
                                # Sempre mantém a menor rota possível de carro
                                if dist_km < min_dist:
                                    min_dist = dist_km
                                    achou_distancia = True
                        
                        # 5. FORMATAÇÃO E TRATAMENTO
                        if achou_distancia:
                            distancia = str(min_dist).replace('.', ',')
                        else:
                            distancia = "Erro/Não encontrada"
                    except Exception as e:
                        distancia = f"Erro: {str(e)[:20]}"
                        
                resultados.append({
                    'Loja Origem': loja_origem,
                    'Loja Destino': loja_destino,
                    'Distância (km)': distancia
                })
                
                # Feedback visual no terminal
                sys.stdout.write(f"\r⏳ Processando: {contador}/{total} rotas... (Última: {loja_origem} -> {loja_destino}: {distancia} km)   ")
                sys.stdout.flush()
                
                # 6. MECANISMO DE AUTO-SALVAMENTO (FAILSAFE)
                if contador % 20 == 0:
                    df_resultados = pd.DataFrame(resultados)
                    df_resultados.to_excel(output_path, index=False)
                    
        browser.close()
        
    # 7. EXPORTAÇÃO FINAL
    print("\n\n✅ Processamento finalizado com sucesso!")
    df_resultados = pd.DataFrame(resultados)
    df_resultados.to_excel(output_path, index=False)
    print(f"📂 Planilha final salva em: {output_path}")

if __name__ == "__main__":
    main()

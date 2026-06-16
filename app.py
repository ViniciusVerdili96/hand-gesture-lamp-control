import cv2
import mediapipe as mp
import serial
import time

# ========== CONFIGURAÇÕES ==========
PORTA_ARDUINO = 'COM3'  # ALTERE PARA SUA PORTA (COM3, COM4, etc.)
VELOCIDADE = 9600
LIMIAR_DEDOS = 0.02  # Sensibilidade para detectar dedos abertos

# Inicializar comunicação serial
try:
    arduino = serial.Serial(PORTA_ARDUINO, VELOCIDADE, timeout=1)
    time.sleep(2)  # Aguarda Arduino reiniciar
    print(f"✅ Conectado ao Arduino na porta {PORTA_ARDUINO}")
except:
    print(f"❌ Erro: Não foi possível conectar ao Arduino na porta {PORTA_ARDUINO}")
    print("Verifique: 1) Porta correta  2) Arduino conectado  3) Código carregado")
    exit()

# Inicializar MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,      # Detecta apenas uma mão
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

# Inicializar webcam
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Erro: Não foi possível abrir a webcam")
    exit()

def contar_dedos(pontos_maos, lado, forma_mao):
    """
    Conta quantos dedos estão abertos
    Retorna: número de dedos abertos (0-5)
    """
    dedos_abertos = 0
    
    # Lista dos pontos das pontas dos dedos e bases
    pontas_dedos = [8, 12, 16, 20]  # Indicador, Médio, Anelar, Mínimo
    bases_dedos = [6, 10, 14, 18]
    
    # Dedo polegar (regra especial)
    if forma_mao == "Right":
        if pontos_maos.landmark[4].x < pontos_maos.landmark[3].x:
            dedos_abertos += 1
    else:  # Mão esquerda
        if pontos_maos.landmark[4].x > pontos_maos.landmark[3].x:
            dedos_abertos += 1
    
    # Outros dedos
    for ponta, base in zip(pontas_dedos, bases_dedos):
        if pontos_maos.landmark[ponta].y < pontos_maos.landmark[base].y:
            dedos_abertos += 1
    
    return dedos_abertos

def detectar_gesto(dedos_abertos):
    """Retorna 'aberta' ou 'fechada' baseado nos dedos abertos"""
    if dedos_abertos >= 4:  # 4 ou 5 dedos abertos
        return "aberta"
    else:  # 0-3 dedos abertos
        return "fechada"

print("🎥 Sistema iniciado! Mostre sua mão para a câmera...")
print("👉 Mão ABERTA → Acende a lâmpada")
print("✊ Mão FECHADA → Apaga a lâmpada")
print("Pressione 'q' para sair\n")

ultimo_envio = 0
estado_anterior = None

while True:
    # Capturar frame
    ret, frame = cap.read()
    if not ret:
        break
    
    # Espelhar frame (melhor experiência)
    frame = cv2.flip(frame, 1)
    
    # Converter para RGB
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Processar mãos
    resultados = hands.process(frame_rgb)
    
    # Variável para controlar envio
    enviar_sinal = False
    gesto_atual = None
    
    # Se detectou mãos
    if resultados.multi_hand_landmarks:
        for hand_landmarks, handedness in zip(resultados.multi_hand_landmarks, 
                                               resultados.multi_handedness):
            # Desenhar pontos da mão
            mp_drawing.draw_landmarks(
                frame, 
                hand_landmarks, 
                mp_hands.HAND_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(0,0,255), thickness=2),
                mp_drawing.DrawingSpec(color=(0,255,0), thickness=2)
            )
            
            # Determinar lado da mão
            lado = handedness.classification[0].label
            
            # Contar dedos abertos
            num_dedos = contar_dedos(hand_landmarks, lado, lado)
            
            # Detectar gesto
            gesto_atual = detectar_gesto(num_dedos)
            
            # Mostrar informações no frame
            cv2.putText(frame, f'Dedos abertos: {num_dedos}', (10, 50),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
            cv2.putText(frame, f'Gesto: {gesto_atual.upper()}', (10, 100),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
    
    # Controle da lâmpada (envia apenas quando muda)
    if gesto_atual and gesto_atual != estado_anterior:
        if gesto_atual == "aberta":
            arduino.write(b'1')  # Envia '1' para acender
            print("💡 Enviado: ACENDER lâmpada (Mão aberta)")
            cv2.putText(frame, "LAMPADA ACESA!", (10, 150),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)
        elif gesto_atual == "fechada":
            arduino.write(b'0')  # Envia '0' para apagar
            print("💡 Enviado: APAGAR lâmpada (Mão fechada)")
            cv2.putText(frame, "LAMPADA APAGADA!", (10, 150),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,255), 2)
        estado_anterior = gesto_atual
    
    # Mostrar instruções na tela
    cv2.putText(frame, "Pressione 'q' para sair", (10, frame.shape[0]-20),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)
    
    # Exibir frame
    cv2.imshow('Reconhecimento de Gestos - Controle de Lampada', frame)
    
    # Sair com tecla 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# ========== FINALIZAÇÃO ==========
print("\n🔌 Encerrando sistema...")
# Desligar tudo ao sair
arduino.write(b'0')
arduino.close()
cap.release()
cv2.destroyAllWindows()
print("✅ Sistema finalizado!")
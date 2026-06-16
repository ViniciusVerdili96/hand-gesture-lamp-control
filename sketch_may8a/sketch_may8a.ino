// Código para Arduino - Controle por gestos
const int lampPin = 13;  // Pino para LED/lâmpada
int estadoLampada = 0;   // 0 = apagada, 1 = acesa

void setup() {
  pinMode(lampPin, OUTPUT);
  digitalWrite(lampPin, LOW);  // Inicia apagada
  Serial.begin(9600);          // Inicia comunicação serial
  Serial.println("Arduino pronto para receber comandos!");
}

void loop() {
  if (Serial.available() > 0) {
    char comando = Serial.read();
    
    if (comando == '1') {
      // Mão aberta - acende a lâmpada
      digitalWrite(lampPin, HIGH);
      estadoLampada = 1;
      Serial.println("Lâmpada ACESA (Mão aberta detectada)");
    }
    else if (comando == '0') {
      // Mão fechada - apaga a lâmpada
      digitalWrite(lampPin, LOW);
      estadoLampada = 0;
      Serial.println("Lâmpada APAGADA (Mão fechada detectada)");
    }
  }
}void setup() {
  // put your setup code here, to run once:

}

void loop() {
  // put your main code here, to run repeatedly:

}

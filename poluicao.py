import socket
import struct
import threading
import time
import random
import iot_pb2 as proto

MEU_ID = "monitor_poluicao_centro"
MINHA_PORTA_TCP = 8004 # Necessária para registro, mesmo sem comandos
GATEWAY_UDP_PORT = 9001
MCAST_GRP = '224.1.1.1'
MCAST_PORT = 5007

class SensorPoluicao:
    def anunciar_presenca(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, struct.pack('b', 1))
        
        msg = proto.Mensagem()
        msg.id_origem = MEU_ID
        msg.tipo_mensagem = "REGISTRO"
        msg.registro.porta = MINHA_PORTA_TCP
        msg.registro.tipo_dispositivo = "SENSOR"
        
        print(f"🌫️ [CO2] Anunciando presença via Multicast...")
        sock.sendto(msg.SerializeToString(), (MCAST_GRP, MCAST_PORT))

    # Sensor puro precisa de uma porta TCP aberta para o Gateway não dar erro ao conectar
   
    def manter_tcp_vivo(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(('0.0.0.0', MINHA_PORTA_TCP))
        s.listen(1)
        while True:
            c, _ = s.accept()
            c.close()

    def enviar_dados(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        valor_co2 = 350.0
        
        while True:
            time.sleep(5)
            # Random walk simples para variar suavemente
            valor_co2 += random.uniform(-10, 10)
            
            msg = proto.Mensagem()
            msg.id_origem = MEU_ID
            msg.tipo_mensagem = "DADOS"
            msg.dados.valor = valor_co2
            msg.dados.unidade = "ppm"
            msg.dados.tipo_leitura = "CO2"
            
            print(f"🌫️ [ENVIO] Nível CO2: {valor_co2:.0f} ppm")
            sock.sendto(msg.SerializeToString(), ('localhost', GATEWAY_UDP_PORT))

    def start(self):
        threading.Thread(target=self.manter_tcp_vivo).start()
        threading.Thread(target=self.enviar_dados).start()
        time.sleep(1)
        self.anunciar_presenca()

if __name__ == "__main__":
    SensorPoluicao().start()
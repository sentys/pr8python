import socket
import cv2
import numpy as np
import time

def start_client():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    # 1. Механизм переподключения при старте
    while True:
        try:
            client_socket.connect(('localhost', 12345))
            print("Подключено к серверу.")
            break
        except ConnectionRefusedError:
            print("Сервер недоступен. Повторная попытка через 2 секунды...")
            time.sleep(2)

    data = b''
    payload_size = 4 # Размер заголовка с длиной сообщения
    
    while True:
        try:
            # 2. Чтение размера сообщения (первые 4 байта)
            while len(data) < payload_size:
                packet = client_socket.recv(4096)
                if not packet:
                    break
                data += packet
            
            if len(data) < payload_size:
                print("Соединение разорвано сервером.")
                break
                
            msg_size = int.from_bytes(data[:payload_size], 'big')
            data = data[payload_size:]
            
            # 3. Чтение самих данных кадра
            while len(data) < msg_size:
                packet = client_socket.recv(4096)
                if not packet:
                    break
                data += packet
                
            if len(data) < msg_size:
                break
                
            frame_data = data[:msg_size]
            data = data[msg_size:] # Остаток данных для следующего кадра
            
            # 4. Декодирование и отображение
            img_array = np.frombuffer(frame_data, dtype=np.uint8)
            frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
            
            if frame is not None:
                cv2.imshow('Video Stream Client', frame)
            
            # Выход из цикла по нажатию клавиши 'q'
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
        except ConnectionResetError:
            print("Соединение разорвано. Попытка переподключения...")
            client_socket.close()
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            while True:
                try:
                    client_socket.connect(('localhost', 12345))
                    print("Переподключение успешно.")
                    break
                except ConnectionRefusedError:
                    time.sleep(2)
            data = b''
            
    client_socket.close()
    cv2.destroyAllWindows()
    print("Клиент остановлен.")

if __name__ == "__main__":
    start_client()
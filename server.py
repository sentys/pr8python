import socket
import cv2
import numpy as np

def start_server():
    # 1. Настройка сокета
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('localhost', 12345))
    server_socket.listen(1)
    print("Сервер запущен. Ожидание подключения клиента...")
    
    # 2. Инициализация захвата видео с камеры (0 - основная камера)
    cap = cv2.VideoCapture(0)
    
    while True:
        try:
            client_socket, addr = server_socket.accept()
            print(f"Клиент подключен: {addr}")
            
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    print("Не удалось получить кадр с камеры.")
                    break
                
                # 3. Сжатие: кодирование кадра в JPEG с качеством 80% для оптимизации трафика
                encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 80]
                result, img_encoded = cv2.imencode('.jpg', frame, encode_param)
                if not result:
                    continue
                
                data = img_encoded.tobytes()
                
                # 4. Отправка: сначала размер данных (4 байта), затем сами данные
                client_socket.sendall(len(data).to_bytes(4, 'big') + data)
                
        except ConnectionResetError:
            print("Клиент неожиданно отключился. Ожидание нового подключения...")
        except Exception as e:
            print(f"Произошла ошибка: {e}")
            break
            
    cap.release()
    server_socket.close()
    print("Сервер остановлен.")

if __name__ == "__main__":
    start_server()
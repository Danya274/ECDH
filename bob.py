import socket
import secrets
import logging
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

from curve_params import CURVE25519
from point import Point


def xor_encrypt(data: bytes, key: int) -> bytes:
    key_bytes = key.to_bytes(32, byteorder='big')
    return bytes(b ^ key_bytes[i % len(key_bytes)] for i, b in enumerate(data))


def main():
    bob_private = secrets.randbelow(CURVE25519.n)
    bob_public = CURVE25519.scalar_mul(bob_private, CURVE25519.G)

    logging.info("Инициализация узла [Боб]")
    logging.info(f"Сгенерирован приватный ключ: {bob_private}")
    logging.info(f"Сгенерирован публичный ключ: ({bob_public.x}, {bob_public.y})")

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server_socket.bind(('127.0.0.1', 50007))
        server_socket.listen(1)
        logging.info("Сервер запущен, ожидание входящего подключения на 127.0.0.1:50007...")

        conn, addr = server_socket.accept()
        logging.info(f"Сетевое соединение успешно установлено с удаленным адресом {addr}")

        try:
            alice_public_data = conn.recv(1024).decode('utf-8')
            alice_x, alice_y = map(int, alice_public_data.split(','))
            logging.info(f"Получен публичный ключ Алисы: ({alice_x}, {alice_y})")

            bob_public_str = f"{bob_public.x},{bob_public.y}"
            conn.sendall(bob_public_str.encode('utf-8'))
            logging.info("Публичный ключ Боба успешно отправлен удаленной стороне")

            alice_public_point = Point(alice_x, alice_y)
            shared_secret_point = CURVE25519.scalar_mul(bob_private, alice_public_point)
            shared_secret = shared_secret_point.x
            logging.info(f"Вычислена x-координата общего секрета: {shared_secret}")

            secret_message = "Hello world!".encode('utf-8')
            encrypted_message = xor_encrypt(secret_message, shared_secret)

            logging.info(f"Запуск процедуры шифрования. Объем данных: {len(encrypted_message)} байт")
            conn.sendall(encrypted_message)
            logging.info("Зашифрованный информационный пакет успешно отправлен клиенту")

        except Exception as e:
            logging.error(f"Ошибка при обработке сессии: {e}")
        finally:
            conn.close()
            logging.info("Сессионное соединение с клиентом закрыто")

    except Exception as e:
        logging.error(f"Ошибка инициализации сервера: {e}")
    finally:
        server_socket.close()
        logging.info("Слушающий сокет закрыт, работа сервера завершена")


if __name__ == "__main__":
    main()
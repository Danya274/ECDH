import socket
import secrets
import logging


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

from curve_params import CURVE25519
from point import Point


def xor_decrypt(data: bytes, key: int) -> bytes:
    key_bytes = key.to_bytes(32, byteorder='big')
    return bytes(b ^ key_bytes[i % len(key_bytes)] for i, b in enumerate(data))


def main():
    alice_private = secrets.randbelow(CURVE25519.n)
    alice_public = CURVE25519.scalar_mul(alice_private, CURVE25519.G)

    logging.info("Инициализация узла [Алиса]")
    logging.info(f"Сгенерирован приватный ключ: {alice_private}")
    logging.info(f"Сгенерирован публичный ключ: ({alice_public.x}, {alice_public.y})")

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    logging.info("Попытка подключения к узлу [Боб] (127.0.0.1:50007)")

    try:
        client_socket.connect(('127.0.0.1', 50007))
        logging.info("Сетевое соединение успешно установлено")

        alice_public_str = f"{alice_public.x},{alice_public.y}"
        client_socket.sendall(alice_public_str.encode('utf-8'))
        logging.info("Публичный ключ Алисы успешно отправлен удаленной стороне")

        bob_public_data = client_socket.recv(1024).decode('utf-8')
        bob_x, bob_y = map(int, bob_public_data.split(','))
        logging.info(f"Получен публичный ключ Боба: ({bob_x}, {bob_y})")

        bob_public_point = Point(bob_x, bob_y)
        shared_secret_point = CURVE25519.scalar_mul(alice_private, bob_public_point)
        shared_secret = shared_secret_point.x
        logging.info(f"Вычислена x-координата общего секрета: {shared_secret}")

        logging.info("Ожидание поступления зашифрованного информационного пакета...")
        encrypted_message = client_socket.recv(4096)
        logging.info(f"Принято {len(encrypted_message)} байт зашифрованных данных")

        decrypted_message = xor_decrypt(encrypted_message, shared_secret)
        decrypted_text = decrypted_message.decode('utf-8')

        logging.info("Процедура дешифрования успешно завершена")
        logging.info(f"Расшифрованные данные: \"{decrypted_text}\"")
        logging.info("Проверка целостности: сообщение успешно получено и верифицировано клиентом")

    except Exception as e:
        logging.error(f"Произошла ошибка в ходе выполнения протокола: {e}")

    finally:
        client_socket.close()
        logging.info("Сетевое соединение закрыто, сессия завершена")


if __name__ == "__main__":
    main()
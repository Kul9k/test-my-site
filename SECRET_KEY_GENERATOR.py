import secrets
import string
import os


def generate_strong_secret_key(length=50):

    safe_letters = string.ascii_letters.replace('l', '').replace('I', '').replace('O', '')
    safe_digits = string.digits.replace('0', '').replace('1', '')
    safe_punctuation = '!@#$%^&*()-_=+[]{}|;:,.<>?'

    alphabet = safe_letters + safe_digits + safe_punctuation

    secret_key = ''.join(secrets.choice(alphabet) for _ in range(length))

    return secret_key


def generate_django_style_key():

    chars = 'abcdefghijklmnopqrstuvwxyz0123456789!@$%^&*(-_=+)'
    return ''.join(secrets.choice(chars) for _ in range(50))


if __name__ == "__main__":
    secret_key = generate_strong_secret_key()
    print("=" * 70)
    print("СЕКРЕТНЫЙ КЛЮЧ (SECRET_KEY):")
    print("=" * 70)
    print(secret_key)
    print()

    django_key = generate_django_style_key()
    print("Ключ в стиле Django:")
    print(django_key)
    print()

    print(f"Длина ключа: {len(secret_key)} символов")
    print(f"Примерное количество энтропии: ~{len(secret_key) * 6} бит")
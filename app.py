"""
Cipher Web App — Flask Backend
Supports Caesar Cipher and Vigenère Cipher (encrypt & decrypt)
"""

from flask import Flask, render_template, request, jsonify

app = Flask(__name__)


# ─────────────────────────────────────────────
#  CAESAR CIPHER
# ─────────────────────────────────────────────

def caesar_encrypt(text: str, shift: int) -> str:
    """Encrypt plaintext using Caesar cipher. Preserves case and non-alpha chars."""
    result = []
    for char in text:
        if char.isalpha():
            base = ord('A') if char.isupper() else ord('a')
            result.append(chr((ord(char) - base + shift) % 26 + base))
        else:
            result.append(char)          # preserve spaces, digits, punctuation
    return ''.join(result)


def caesar_decrypt(text: str, shift: int) -> str:
    """Decrypt ciphertext using Caesar cipher (reverse shift)."""
    return caesar_encrypt(text, -shift)


# ─────────────────────────────────────────────
#  VIGENÈRE CIPHER
# ─────────────────────────────────────────────

def vigenere_encrypt(text: str, key: str) -> str:
    """Encrypt plaintext using Vigenère cipher. Key must be alphabetic."""
    result = []
    key = key.upper()
    key_index = 0                        # tracks position in key (skips non-alpha)

    for char in text:
        if char.isalpha():
            shift = ord(key[key_index % len(key)]) - ord('A')
            base = ord('A') if char.isupper() else ord('a')
            result.append(chr((ord(char) - base + shift) % 26 + base))
            key_index += 1
        else:
            result.append(char)          # preserve non-alpha characters
    return ''.join(result)


def vigenere_decrypt(text: str, key: str) -> str:
    """Decrypt ciphertext using Vigenère cipher (reverse shift)."""
    result = []
    key = key.upper()
    key_index = 0

    for char in text:
        if char.isalpha():
            shift = ord(key[key_index % len(key)]) - ord('A')
            base = ord('A') if char.isupper() else ord('a')
            result.append(chr((ord(char) - base - shift) % 26 + base))
            key_index += 1
        else:
            result.append(char)
    return ''.join(result)


# ─────────────────────────────────────────────
#  ROUTES
# ─────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/caesar', methods=['POST'])
def caesar_route():
    """Handle Caesar cipher encrypt/decrypt requests."""
    data = request.get_json()
    text  = data.get('text', '').strip()
    mode  = data.get('mode', 'encrypt')   # 'encrypt' | 'decrypt'
    shift_raw = data.get('shift', '')

    # ── Validation ──────────────────────────
    if not text:
        return jsonify({'error': 'Please enter some text to cipher.'}), 400

    try:
        shift = int(shift_raw)
    except (ValueError, TypeError):
        return jsonify({'error': 'Shift must be a whole number (e.g. 3).'}), 400

    shift = shift % 26                    # normalise large shifts

    # ── Process ─────────────────────────────
    if mode == 'encrypt':
        result = caesar_encrypt(text, shift)
    else:
        result = caesar_decrypt(text, shift)

    return jsonify({'result': result, 'mode': mode})


@app.route('/vigenere', methods=['POST'])
def vigenere_route():
    """Handle Vigenère cipher encrypt/decrypt requests."""
    data = request.get_json()
    text = data.get('text', '').strip()
    key  = data.get('key', '').strip()
    mode = data.get('mode', 'encrypt')

    # ── Validation ──────────────────────────
    if not text:
        return jsonify({'error': 'Please enter some text to cipher.'}), 400

    if not key:
        return jsonify({'error': 'Please enter a keyword.'}), 400

    if not key.isalpha():
        return jsonify({'error': 'Keyword must contain only letters (A–Z).'}), 400

    # ── Process ─────────────────────────────
    if mode == 'encrypt':
        result = vigenere_encrypt(text, key)
    else:
        result = vigenere_decrypt(text, key)

    return jsonify({'result': result, 'mode': mode})


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == '__main__':
    import os

    port = int(os.environ.get("PORT", 5000))

    app.run(host="0.0.0.0", port=port)  

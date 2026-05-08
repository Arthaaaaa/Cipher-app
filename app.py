"""
Cipher Web App — Flask Backend
Supports Caesar, Vigenère, Affine, Hill, and Playfair Ciphers (encrypt & decrypt)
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
#  AFFINE CIPHER
# ─────────────────────────────────────────────

def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


def _mod_inverse(a: int, m: int) -> int:
    """Extended Euclidean algorithm to find modular inverse of a mod m."""
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    raise ValueError(f"{a} has no inverse mod {m}")


AFFINE_VALID_A = [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]  # coprime with 26


def affine_encrypt(text: str, a: int, b: int) -> str:
    """Encrypt using Affine cipher: E(x) = (a*x + b) mod 26."""
    result = []
    for char in text:
        if char.isalpha():
            base = ord('A') if char.isupper() else ord('a')
            x = ord(char) - base
            result.append(chr((a * x + b) % 26 + base))
        else:
            result.append(char)
    return ''.join(result)


def affine_decrypt(text: str, a: int, b: int) -> str:
    """Decrypt using Affine cipher: D(y) = a_inv * (y - b) mod 26."""
    a_inv = _mod_inverse(a, 26)
    result = []
    for char in text:
        if char.isalpha():
            base = ord('A') if char.isupper() else ord('a')
            y = ord(char) - base
            result.append(chr((a_inv * (y - b)) % 26 + base))
        else:
            result.append(char)
    return ''.join(result)


# ─────────────────────────────────────────────
#  HILL CIPHER  (2×2 and 3×3)
# ─────────────────────────────────────────────

def _det2(M: list) -> int:
    """Determinant of a 2×2 matrix (not reduced)."""
    return M[0][0]*M[1][1] - M[0][1]*M[1][0]


def _det3(M: list) -> int:
    """Determinant of a 3×3 matrix via cofactor expansion (not reduced)."""
    return (
        M[0][0] * (M[1][1]*M[2][2] - M[1][2]*M[2][1])
      - M[0][1] * (M[1][0]*M[2][2] - M[1][2]*M[2][0])
      + M[0][2] * (M[1][0]*M[2][1] - M[1][1]*M[2][0])
    )


def _mat_inv2_mod26(M: list) -> list:
    """Modular inverse of a 2×2 matrix mod 26."""
    det = _det2(M) % 26
    if _gcd(det, 26) != 1:
        raise ValueError(f"Key matrix determinant ({det}) is not invertible mod 26.")
    det_inv = _mod_inverse(det, 26)
    adj = [[M[1][1], -M[0][1]], [-M[1][0], M[0][0]]]
    return [[(det_inv * adj[r][c]) % 26 for c in range(2)] for r in range(2)]


def _mat_inv3_mod26(M: list) -> list:
    """Modular inverse of a 3×3 matrix mod 26 via cofactor / adjugate method."""
    det = _det3(M) % 26
    if _gcd(det, 26) != 1:
        raise ValueError(f"Key matrix determinant ({det}) is not invertible mod 26.")
    det_inv = _mod_inverse(det, 26)
    # Build cofactor matrix then transpose (= adjugate)
    cof = [[0]*3 for _ in range(3)]
    for r in range(3):
        for c in range(3):
            # 2×2 minor by deleting row r, col c
            rows = [i for i in range(3) if i != r]
            cols = [j for j in range(3) if j != c]
            minor = [[M[i][j] for j in cols] for i in rows]
            cof[r][c] = ((-1) ** (r + c)) * _det2(minor)
    adj = [[cof[c][r] for c in range(3)] for r in range(3)]  # transpose of cof
    return [[(det_inv * adj[r][c]) % 26 for c in range(3)] for r in range(3)]


def _hill_process(text: str, key_matrix: list) -> str:
    """Core Hill encrypt (also used for decrypt with inverse key). Letters only."""
    n = len(key_matrix)                    # matrix size (2 or 3)
    letters = [c for c in text.upper() if c.isalpha()]
    # Pad to multiple of n
    while len(letters) % n != 0:
        letters.append('X')
    result = []
    for i in range(0, len(letters), n):
        block = [ord(letters[i + j]) - 65 for j in range(n)]
        for row in range(n):
            val = sum(key_matrix[row][col] * block[col] for col in range(n)) % 26
            result.append(chr(val + 65))
    return ''.join(result)


def hill_encrypt(text: str, key_matrix: list) -> str:
    """Encrypt plaintext using Hill cipher (nxn key matrix). Letters only."""
    return _hill_process(text, key_matrix)


def hill_decrypt(text: str, key_matrix: list) -> str:
    """Decrypt ciphertext using Hill cipher (nxn key matrix). Letters only."""
    n = len(key_matrix)
    inv_key = _mat_inv2_mod26(key_matrix) if n == 2 else _mat_inv3_mod26(key_matrix)
    return _hill_process(text, inv_key)


# ─────────────────────────────────────────────
#  PLAYFAIR CIPHER
# ─────────────────────────────────────────────

def _build_playfair_table(key: str) -> list:
    """Build 5x5 Playfair key square. I and J share a cell."""
    seen = set()
    table = []
    for ch in (key.upper() + 'ABCDEFGHIKLMNOPQRSTUVWXYZ'):  # J omitted
        ch = 'I' if ch == 'J' else ch
        if ch.isalpha() and ch not in seen:
            seen.add(ch)
            table.append(ch)
    return [table[i*5:(i+1)*5] for i in range(5)]


def _playfair_pos(table: list, ch: str):
    ch = 'I' if ch == 'J' else ch
    for r, row in enumerate(table):
        if ch in row:
            return r, row.index(ch)
    raise ValueError(f"Character '{ch}' not found in Playfair table")


def _playfair_prepare(text: str) -> list:
    """Split text into digrams, inserting X between repeated letters and padding."""
    text = text.upper().replace('J', 'I')
    letters = [c for c in text if c.isalpha()]
    digrams = []
    i = 0
    while i < len(letters):
        a = letters[i]
        if i + 1 >= len(letters):
            digrams.append((a, 'X'))
            i += 1
        elif letters[i] == letters[i+1]:
            digrams.append((a, 'X'))
            i += 1
        else:
            digrams.append((a, letters[i+1]))
            i += 2
    return digrams


def playfair_encrypt(text: str, key: str) -> str:
    """Encrypt plaintext using Playfair cipher."""
    table = _build_playfair_table(key)
    digrams = _playfair_prepare(text)
    result = []
    for a, b in digrams:
        ra, ca = _playfair_pos(table, a)
        rb, cb = _playfair_pos(table, b)
        if ra == rb:                            # same row → shift right
            result += [table[ra][(ca+1)%5], table[rb][(cb+1)%5]]
        elif ca == cb:                          # same col → shift down
            result += [table[(ra+1)%5][ca], table[(rb+1)%5][cb]]
        else:                                   # rectangle swap
            result += [table[ra][cb], table[rb][ca]]
    return ''.join(result)


def playfair_decrypt(text: str, key: str) -> str:
    """Decrypt ciphertext using Playfair cipher."""
    table = _build_playfair_table(key)
    digrams = _playfair_prepare(text)
    result = []
    for a, b in digrams:
        ra, ca = _playfair_pos(table, a)
        rb, cb = _playfair_pos(table, b)
        if ra == rb:                            # same row → shift left
            result += [table[ra][(ca-1)%5], table[rb][(cb-1)%5]]
        elif ca == cb:                          # same col → shift up
            result += [table[(ra-1)%5][ca], table[(rb-1)%5][cb]]
        else:                                   # rectangle swap
            result += [table[ra][cb], table[rb][ca]]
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


@app.route('/affine', methods=['POST'])
def affine_route():
    """Handle Affine cipher encrypt/decrypt requests."""
    data = request.get_json()
    text = data.get('text', '').strip()
    mode = data.get('mode', 'encrypt')

    try:
        a = int(data.get('a', ''))
        b = int(data.get('b', ''))
    except (ValueError, TypeError):
        return jsonify({'error': 'Keys a and b must be integers.'}), 400

    if not text:
        return jsonify({'error': 'Please enter some text to cipher.'}), 400

    if a not in AFFINE_VALID_A:
        return jsonify({'error': f'Key a must be coprime with 26. Valid values: {AFFINE_VALID_A}'}), 400

    if mode == 'encrypt':
        result = affine_encrypt(text, a, b % 26)
    else:
        result = affine_decrypt(text, a, b % 26)

    return jsonify({'result': result, 'mode': mode})


@app.route('/hill', methods=['POST'])
def hill_route():
    """Handle Hill cipher encrypt/decrypt requests (2×2 or 3×3 matrix)."""
    data = request.get_json()
    text     = data.get('text', '').strip()
    mode     = data.get('mode', 'encrypt')
    size     = int(data.get('size', 2))          # 2 or 3
    key_flat = data.get('key_matrix', [])        # flat list: 4 or 9 ints

    if size not in (2, 3):
        return jsonify({'error': 'Matrix size must be 2 (2×2) or 3 (3×3).'}), 400

    expected = size * size
    if not text:
        return jsonify({'error': 'Please enter some text to cipher.'}), 400

    if len(key_flat) != expected:
        return jsonify({'error': f'Key matrix must have exactly {expected} values ({size}×{size} matrix).'}), 400

    try:
        key_flat = [int(v) % 26 for v in key_flat]
    except (ValueError, TypeError):
        return jsonify({'error': 'All matrix values must be integers.'}), 400

    # Reshape flat list into n×n matrix
    key_matrix = [[key_flat[r * size + c] for c in range(size)] for r in range(size)]

    # Validate determinant
    det = (_det2(key_matrix) if size == 2 else _det3(key_matrix)) % 26
    if _gcd(det, 26) != 1:
        return jsonify({'error': f'Matrix determinant ({det}) must be coprime with 26. Choose a different key.'}), 400

    letters_only = [c for c in text.upper() if c.isalpha()]
    if not letters_only:
        return jsonify({'error': 'Input must contain at least one letter.'}), 400

    if mode == 'encrypt':
        result = hill_encrypt(text, key_matrix)
    else:
        result = hill_decrypt(text, key_matrix)

    return jsonify({'result': result, 'mode': mode, 'size': size})


@app.route('/playfair', methods=['POST'])
def playfair_route():
    """Handle Playfair cipher encrypt/decrypt requests."""
    data = request.get_json()
    text = data.get('text', '').strip()
    key  = data.get('key', '').strip()
    mode = data.get('mode', 'encrypt')

    if not text:
        return jsonify({'error': 'Please enter some text to cipher.'}), 400

    if not key:
        return jsonify({'error': 'Please enter a keyword.'}), 400

    if not key.isalpha():
        return jsonify({'error': 'Keyword must contain only letters (A–Z).'}), 400

    letters_only = [c for c in text.upper() if c.isalpha()]
    if not letters_only:
        return jsonify({'error': 'Input must contain at least one letter.'}), 400

    if mode == 'encrypt':
        result = playfair_encrypt(text, key)
    else:
        result = playfair_decrypt(text, key)

    return jsonify({'result': result, 'mode': mode})


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == '__main__':
    import os

    port = int(os.environ.get("PORT", 5000))

    app.run(host="0.0.0.0", port=port)  
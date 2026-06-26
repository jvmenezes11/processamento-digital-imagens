"""
Processamento Digital de Imagens - processing.py
Implementado com PIL e Python puro, SEM numpy.
"""

from PIL import Image
import math
import io


# ─────────────────────────────────────────────
# UTILITÁRIOS INTERNOS
# ─────────────────────────────────────────────

def _clamp(value, lo=0, hi=255):
    """Limita um valor entre lo e hi (trata overflow e underflow)."""
    return max(lo, min(hi, int(value)))


def _load_pixels(img):
    """Retorna lista plana de pixels de uma imagem PIL."""
    return list(img.getdata())


def _save_pixels(pixels, size, mode):
    """Cria imagem PIL a partir de lista de pixels."""
    out = Image.new(mode, size)
    out.putdata(pixels)
    return out


def _ensure_rgb(img):
    if img.mode == 'RGBA':
        img = img.convert('RGB')
    if img.mode != 'RGB':
        img = img.convert('RGB')
    return img


def _ensure_gray(img):
    if img.mode != 'L':
        img = img.convert('L')
    return img


def _match_size(img1, img2):
    """Redimensiona img2 para o tamanho de img1 se necessário."""
    if img2.size != img1.size:
        img2 = img2.resize(img1.size, Image.LANCZOS)
    return img2


def _match_mode(img1, img2):
    """Garante que img2 tenha o mesmo modo de img1."""
    if img2.mode != img1.mode:
        img2 = img2.convert(img1.mode)
    return img2


def _prepare_pair(img1, img2):
    img2 = _match_size(img1, img2)
    img2 = _match_mode(img1, img2)
    return img2


# ─────────────────────────────────────────────
# 1) LEITURA E ESCRITA
# ─────────────────────────────────────────────

def load_image(path):
    """Lê imagem (BMP, JPG, PNG) e retorna PIL Image em RGB ou L."""
    img = Image.open(path)
    if img.mode in ('RGBA', 'P', 'CMYK', 'LA'):
        img = img.convert('RGB')
    return img


def save_image(img, path, quality=95):
    """Salva imagem PIL em arquivo."""
    if path.lower().endswith(('.jpg', '.jpeg')):
        if img.mode != 'RGB':
            img = img.convert('RGB')
        img.save(path, quality=quality)
    else:
        img.save(path)


def pil_to_display(img, max_size=(280, 280)):
    """Retorna cópia redimensionada para exibição na GUI."""
    thumb = img.copy()
    thumb.thumbnail(max_size, Image.LANCZOS)
    return thumb


# ─────────────────────────────────────────────
# 2) OPERAÇÕES ARITMÉTICAS
# ─────────────────────────────────────────────

def add_images(img1, img2):
    """a) Soma pixel a pixel com saturação em 255 (overflow)."""
    img2 = _prepare_pair(img1, img2)
    p1 = _load_pixels(img1)
    p2 = _load_pixels(img2)
    if img1.mode == 'RGB':
        result = [(_clamp(a[0]+b[0]), _clamp(a[1]+b[1]), _clamp(a[2]+b[2]))
                  for a, b in zip(p1, p2)]
    else:
        result = [_clamp(a+b) for a, b in zip(p1, p2)]
    return _save_pixels(result, img1.size, img1.mode)


def add_constant(img, value):
    """b) Soma constante (brilho+), trata overflow."""
    value = int(value)
    p = _load_pixels(img)
    if img.mode == 'RGB':
        result = [(_clamp(px[0]+value), _clamp(px[1]+value), _clamp(px[2]+value))
                  for px in p]
    else:
        result = [_clamp(px+value) for px in p]
    return _save_pixels(result, img.size, img.mode)


def sub_images(img1, img2):
    """c) Subtração pixel a pixel com saturação em 0 (underflow)."""
    img2 = _prepare_pair(img1, img2)
    p1 = _load_pixels(img1)
    p2 = _load_pixels(img2)
    if img1.mode == 'RGB':
        result = [(_clamp(a[0]-b[0]), _clamp(a[1]-b[1]), _clamp(a[2]-b[2]))
                  for a, b in zip(p1, p2)]
    else:
        result = [_clamp(a-b) for a, b in zip(p1, p2)]
    return _save_pixels(result, img1.size, img1.mode)


def sub_constant(img, value):
    """d) Subtração constante (brilho-), trata underflow."""
    value = int(value)
    p = _load_pixels(img)
    if img.mode == 'RGB':
        result = [(_clamp(px[0]-value), _clamp(px[1]-value), _clamp(px[2]-value))
                  for px in p]
    else:
        result = [_clamp(px-value) for px in p]
    return _save_pixels(result, img.size, img.mode)


def mul_constant(img, value):
    """e) Multiplicação por constante (contraste), trata overflow e underflow."""
    value = float(value)
    p = _load_pixels(img)
    if img.mode == 'RGB':
        result = [(_clamp(px[0]*value), _clamp(px[1]*value), _clamp(px[2]*value))
                  for px in p]
    else:
        result = [_clamp(px*value) for px in p]
    return _save_pixels(result, img.size, img.mode)


def div_constant(img, value):
    """f) Divisão por constante (contraste), trata overflow e underflow."""
    value = float(value) if float(value) != 0 else 1e-6
    p = _load_pixels(img)
    if img.mode == 'RGB':
        result = [(_clamp(px[0]/value), _clamp(px[1]/value), _clamp(px[2]/value))
                  for px in p]
    else:
        result = [_clamp(px/value) for px in p]
    return _save_pixels(result, img.size, img.mode)


# ─────────────────────────────────────────────
# 5) RGB → ESCALA DE CINZA
# ─────────────────────────────────────────────

def rgb_to_gray(img):
    """Converte RGB para escala de cinza: 0.299R + 0.587G + 0.114B"""
    img = _ensure_rgb(img)
    p = _load_pixels(img)
    result = [_clamp(0.299*px[0] + 0.587*px[1] + 0.114*px[2]) for px in p]
    return _save_pixels(result, img.size, 'L')


# ─────────────────────────────────────────────
# 6 e 7) FLIP
# ─────────────────────────────────────────────

def flip_horizontal(img):
    """Inverte da esquerda para a direita."""
    return img.transpose(Image.FLIP_LEFT_RIGHT)


def flip_vertical(img):
    """Inverte de cima para baixo."""
    return img.transpose(Image.FLIP_TOP_BOTTOM)


# ─────────────────────────────────────────────
# 8) DIFERENÇA ENTRE IMAGENS
# ─────────────────────────────────────────────

def diff_images(img1, img2):
    """Diferença absoluta: |img1 - img2|"""
    img2 = _prepare_pair(img1, img2)
    p1 = _load_pixels(img1)
    p2 = _load_pixels(img2)
    if img1.mode == 'RGB':
        result = [(abs(a[0]-b[0]), abs(a[1]-b[1]), abs(a[2]-b[2]))
                  for a, b in zip(p1, p2)]
    else:
        result = [abs(a-b) for a, b in zip(p1, p2)]
    return _save_pixels(result, img1.size, img1.mode)


# ─────────────────────────────────────────────
# 9 e 10) BLENDING E MÉDIA
# ─────────────────────────────────────────────

def blend_images(img1, img2, alpha):
    """Combinação linear: alpha*img1 + (1-alpha)*img2"""
    alpha = float(alpha)
    img2 = _prepare_pair(img1, img2)
    p1 = _load_pixels(img1)
    p2 = _load_pixels(img2)
    if img1.mode == 'RGB':
        result = [(_clamp(alpha*a[0]+(1-alpha)*b[0]),
                   _clamp(alpha*a[1]+(1-alpha)*b[1]),
                   _clamp(alpha*a[2]+(1-alpha)*b[2]))
                  for a, b in zip(p1, p2)]
    else:
        result = [_clamp(alpha*a+(1-alpha)*b) for a, b in zip(p1, p2)]
    return _save_pixels(result, img1.size, img1.mode)


def average_images(img1, img2):
    """Média simples das duas imagens (alpha=0.5)."""
    return blend_images(img1, img2, 0.5)


# ─────────────────────────────────────────────
# 11) OPERAÇÕES LÓGICAS (imagens binárias)
# ─────────────────────────────────────────────

def to_binary(img, threshold=127):
    """Converte imagem para binária (0 ou 255)."""
    gray = _ensure_gray(img)
    p = _load_pixels(gray)
    result = [255 if px >= threshold else 0 for px in p]
    return _save_pixels(result, img.size, 'L')


def logic_and(img1, img2, threshold=127):
    b1 = to_binary(img1, threshold)
    b2 = to_binary(_match_size(img1, img2), threshold)
    p1 = _load_pixels(b1)
    p2 = _load_pixels(b2)
    result = [255 if (a == 255 and b == 255) else 0 for a, b in zip(p1, p2)]
    return _save_pixels(result, img1.size, 'L')


def logic_or(img1, img2, threshold=127):
    b1 = to_binary(img1, threshold)
    b2 = to_binary(_match_size(img1, img2), threshold)
    p1 = _load_pixels(b1)
    p2 = _load_pixels(b2)
    result = [255 if (a == 255 or b == 255) else 0 for a, b in zip(p1, p2)]
    return _save_pixels(result, img1.size, 'L')


def logic_xor(img1, img2, threshold=127):
    b1 = to_binary(img1, threshold)
    b2 = to_binary(_match_size(img1, img2), threshold)
    p1 = _load_pixels(b1)
    p2 = _load_pixels(b2)
    result = [255 if (a != b) else 0 for a, b in zip(p1, p2)]
    return _save_pixels(result, img1.size, 'L')


def logic_not(img, threshold=127):
    b = to_binary(img, threshold)
    p = _load_pixels(b)
    result = [0 if px == 255 else 255 for px in p]
    return _save_pixels(result, img.size, 'L')


# ─────────────────────────────────────────────
# 12) LIMIARIZAÇÃO
# ─────────────────────────────────────────────

def threshold_image(img, threshold=127):
    """pixel >= threshold → 255, senão → 0"""
    return to_binary(img, threshold)


# ─────────────────────────────────────────────
# 13) NEGATIVO
# ─────────────────────────────────────────────

def negative_image(img):
    """Negativo: s = 255 - r"""
    p = _load_pixels(img)
    if img.mode == 'RGB':
        result = [(255-px[0], 255-px[1], 255-px[2]) for px in p]
    else:
        result = [255-px for px in p]
    return _save_pixels(result, img.size, img.mode)


# ─────────────────────────────────────────────
# 14) EQUALIZAÇÃO DE HISTOGRAMA
# ─────────────────────────────────────────────

def get_histogram(img):
    """Retorna lista de 256 valores (histograma da imagem em cinza)."""
    gray = _ensure_gray(img)
    p = _load_pixels(gray)
    hist = [0] * 256
    for px in p:
        hist[px] += 1
    return hist


def equalize_histogram(img):
    """Equalização de histograma para imagem em escala de cinza."""
    gray = _ensure_gray(img)
    p = _load_pixels(gray)
    total = len(p)

    hist = [0] * 256
    for px in p:
        hist[px] += 1

    cdf = [0] * 256
    cdf[0] = hist[0]
    for i in range(1, 256):
        cdf[i] = cdf[i-1] + hist[i]

    cdf_min = next((c for c in cdf if c > 0), 0)

    lut = [0] * 256
    for i in range(256):
        if total - cdf_min > 0:
            lut[i] = _clamp(round((cdf[i] - cdf_min) * 255 / (total - cdf_min)))
        else:
            lut[i] = 0

    result = [lut[px] for px in p]
    return _save_pixels(result, img.size, 'L')


# ─────────────────────────────────────────────
# KERNEL HELPERS
# ─────────────────────────────────────────────

def _get_window(pixels, w, h, x, y, ksize):
    """Retorna lista de valores da vizinhança ksize×ksize ao redor de (x,y)."""
    half = ksize // 2
    window = []
    for dy in range(-half, half+1):
        for dx in range(-half, half+1):
            nx = min(max(x+dx, 0), w-1)
            ny = min(max(y+dy, 0), h-1)
            window.append(pixels[ny*w + nx])
    return window


def _apply_kernel_gray(img, ksize, fn):
    """Aplica função fn(window) em cada pixel de uma imagem cinza."""
    gray = _ensure_gray(img)
    w, h = gray.size
    p = _load_pixels(gray)
    result = []
    for y in range(h):
        for x in range(w):
            window = _get_window(p, w, h, x, y, ksize)
            result.append(_clamp(fn(window)))
    return _save_pixels(result, gray.size, 'L')


def _apply_kernel_rgb(img, ksize, fn):
    """Aplica função fn(window_canal) em cada canal de imagem RGB."""
    img = _ensure_rgb(img)
    w, h = img.size
    p = _load_pixels(img)
    r_ch = [px[0] for px in p]
    g_ch = [px[1] for px in p]
    b_ch = [px[2] for px in p]
    result = []
    for y in range(h):
        for x in range(w):
            wr = _get_window(r_ch, w, h, x, y, ksize)
            wg = _get_window(g_ch, w, h, x, y, ksize)
            wb = _get_window(b_ch, w, h, x, y, ksize)
            result.append((_clamp(fn(wr)), _clamp(fn(wg)), _clamp(fn(wb))))
    return _save_pixels(result, img.size, 'RGB')


def _apply_kernel(img, ksize, fn):
    if img.mode == 'RGB':
        return _apply_kernel_rgb(img, ksize, fn)
    return _apply_kernel_gray(img, ksize, fn)


# ─────────────────────────────────────────────
# 15) FILTROS MAX, MIN, MEAN
# ─────────────────────────────────────────────

def max_filter(img, ksize=3):
    return _apply_kernel(img, ksize, max)


def min_filter(img, ksize=3):
    return _apply_kernel(img, ksize, min)


def mean_filter(img, ksize=3):
    return _apply_kernel(img, ksize, lambda w: sum(w)/len(w))


# ─────────────────────────────────────────────
# 16) FILTRO MEDIANA
# ─────────────────────────────────────────────

def median_filter(img, ksize=3):
    def median(w):
        s = sorted(w)
        return s[len(s)//2]
    return _apply_kernel(img, ksize, median)


# ─────────────────────────────────────────────
# 17) FILTRO ORDEM (RANK)
# ─────────────────────────────────────────────

def order_filter(img, ksize=3, rank=None):
    if rank is None:
        rank = (ksize*ksize)//2
    rank = max(0, min(rank, ksize*ksize-1))
    def order_fn(w):
        return sorted(w)[rank]
    return _apply_kernel(img, ksize, order_fn)


# ─────────────────────────────────────────────
# 18) SUAVIZAÇÃO CONSERVATIVA
# ─────────────────────────────────────────────

def _conservative_fn(window):
    center_idx = len(window)//2
    center = window[center_idx]
    neighbors = window[:center_idx] + window[center_idx+1:]
    mn = min(neighbors)
    mx = max(neighbors)
    if center > mx:
        return mx
    elif center < mn:
        return mn
    return center


def conservative_smoothing(img, ksize=3):
    return _apply_kernel(img, ksize, _conservative_fn)


# ─────────────────────────────────────────────
# 19) FILTRO GAUSSIANO
# ─────────────────────────────────────────────

def _gaussian_kernel(ksize, sigma):
    half = ksize//2
    kernel = []
    total = 0.0
    for y in range(-half, half+1):
        for x in range(-half, half+1):
            v = math.exp(-(x*x+y*y)/(2*sigma*sigma))
            kernel.append(v)
            total += v
    return [v/total for v in kernel]


def gaussian_filter(img, ksize=3, sigma=1.0):
    kernel = _gaussian_kernel(ksize, sigma)
    def gauss_fn(window):
        return sum(w*k for w, k in zip(window, kernel))
    return _apply_kernel(img, ksize, gauss_fn)


# ─────────────────────────────────────────────
# CONVOLUÇÃO COM MÁSCARA (para bordas)
# ─────────────────────────────────────────────

def _convolve_gray(img, kernel):
    """Aplica uma máscara (lista) sobre imagem cinza. Retorna imagem L."""
    gray = _ensure_gray(img)
    w, h = gray.size
    ksize = int(round(len(kernel)**0.5))
    p = _load_pixels(gray)
    result = []
    for y in range(h):
        for x in range(w):
            window = _get_window(p, w, h, x, y, ksize)
            val = sum(a*b for a, b in zip(window, kernel))
            result.append(_clamp(abs(val)))
    return _save_pixels(result, gray.size, 'L')


# ─────────────────────────────────────────────
# 20) PREWITT E SOBEL
# ─────────────────────────────────────────────

PREWITT_X = [-1,0,1, -1,0,1, -1,0,1]
PREWITT_Y = [-1,-1,-1, 0,0,0, 1,1,1]
SOBEL_X   = [-1,0,1, -2,0,2, -1,0,1]
SOBEL_Y   = [-1,-2,-1, 0,0,0, 1,2,1]


def _edge_magnitude(img, kx, ky):
    gray = _ensure_gray(img)
    w, h = gray.size
    p = _load_pixels(gray)
    ksize = 3
    result = []
    for y in range(h):
        for x in range(w):
            window = _get_window(p, w, h, x, y, ksize)
            gx = sum(a*b for a, b in zip(window, kx))
            gy = sum(a*b for a, b in zip(window, ky))
            mag = math.sqrt(gx*gx + gy*gy)
            result.append(_clamp(mag))
    return _save_pixels(result, gray.size, 'L')


def prewitt_edge(img):
    return _edge_magnitude(img, PREWITT_X, PREWITT_Y)


def sobel_edge(img):
    return _edge_magnitude(img, SOBEL_X, SOBEL_Y)


# ─────────────────────────────────────────────
# 21) LAPLACIANO
# ─────────────────────────────────────────────

LAP_4 = [0,1,0, 1,-4,1, 0,1,0]
LAP_8 = [1,1,1, 1,-8,1, 1,1,1]


def laplacian_edge(img, use_diagonals=False):
    kernel = LAP_8 if use_diagonals else LAP_4
    return _convolve_gray(img, kernel)


# ─────────────────────────────────────────────
# 22) OPERAÇÕES MORFOLÓGICAS
# ─────────────────────────────────────────────

def _morph_op(img, ksize, threshold, dilate):
    binary = to_binary(img, threshold)
    w, h = binary.size
    p = _load_pixels(binary)
    result = []
    half = ksize//2
    for y in range(h):
        for x in range(w):
            window = _get_window(p, w, h, x, y, ksize)
            if dilate:
                val = 255 if any(v == 255 for v in window) else 0
            else:
                val = 255 if all(v == 255 for v in window) else 0
            result.append(val)
    return _save_pixels(result, binary.size, 'L')


def dilation(img, ksize=3, threshold=127):
    return _morph_op(img, ksize, threshold, dilate=True)


def erosion(img, ksize=3, threshold=127):
    return _morph_op(img, ksize, threshold, dilate=False)


def opening(img, ksize=3, threshold=127):
    """Abertura = Erosão → Dilatação."""
    eroded = erosion(img, ksize, threshold)
    return dilation(eroded, ksize, threshold)


def closing(img, ksize=3, threshold=127):
    """Fechamento = Dilatação → Erosão."""
    dilated = dilation(img, ksize, threshold)
    return erosion(dilated, ksize, threshold)


def morphological_contour(img, ksize=3, threshold=127):
    """Contorno = Original - Erosão."""
    binary = to_binary(img, threshold)
    eroded = erosion(binary, ksize, threshold)
    p_orig = _load_pixels(binary)
    p_ero  = _load_pixels(eroded)
    result = [255 if (a == 255 and b == 0) else 0
              for a, b in zip(p_orig, p_ero)]
    return _save_pixels(result, binary.size, 'L')


# ─────────────────────────────────────────────
# RECORTE DE REGIÃO
# ─────────────────────────────────────────────

def crop_image(img, x1, y1, x2, y2):
    """Recorta a região (x1,y1) → (x2,y2) da imagem."""
    w, h = img.size
    x1 = max(0, min(int(x1), w-1))
    y1 = max(0, min(int(y1), h-1))
    x2 = max(x1+1, min(int(x2), w))
    y2 = max(y1+1, min(int(y2), h))
    return img.crop((x1, y1, x2, y2))


# ─────────────────────────────────────────────
# COMPRESSÃO DE IMAGENS
# ─────────────────────────────────────────────

def compress_image(img, quality=50):
    """Comprime com JPEG e retorna imagem + estatísticas."""
    if img.mode != 'RGB':
        img = img.convert('RGB')
    quality = max(1, min(95, int(quality)))

    buf_orig = io.BytesIO()
    img.save(buf_orig, format='PNG')
    size_orig = buf_orig.tell()

    buf_comp = io.BytesIO()
    img.save(buf_comp, format='JPEG', quality=quality)
    size_comp = buf_comp.tell()

    buf_comp.seek(0)
    result = Image.open(buf_comp).copy()

    ratio = (1 - size_comp/size_orig) * 100
    return result, size_orig, size_comp, ratio

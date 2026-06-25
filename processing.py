"""
Módulo de Processamento Digital de Imagens
Implementa operações aritméticas, lógicas, transformações de intensidade,
filtragem espacial e operações morfológicas.

Todas as funções recebem e retornam arrays numpy (dtype=uint8).
Imagens podem ser em escala de cinza (2D: H x W) ou RGB (3D: H x W x 3).
"""

import numpy as np
from PIL import Image
from scipy import ndimage


# ----------------------------------------------------------------------
# 1) LEITURA / ESCRITA DE IMAGENS
# ----------------------------------------------------------------------
def load_image(path):
    """Lê uma imagem (BMP, JPG, PNG, ...) e retorna um array numpy uint8."""
    img = Image.open(path)
    # Converte paletas / RGBA para RGB ou L (mantém grayscale se já for L)
    if img.mode in ("RGBA", "P", "CMYK"):
        img = img.convert("RGB")
    elif img.mode not in ("L", "RGB"):
        img = img.convert("RGB")
    return np.array(img)


def save_image(array, path):
    """Salva um array numpy uint8 como arquivo de imagem."""
    array = np.clip(array, 0, 255).astype(np.uint8)
    Image.fromarray(array).save(path)


def array_to_pil(array):
    array = np.clip(array, 0, 255).astype(np.uint8)
    return Image.fromarray(array)


# ----------------------------------------------------------------------
# Utilidades internas
# ----------------------------------------------------------------------
def _to_gray_2d(img):
    """Garante que a imagem esteja em escala de cinza 2D."""
    if img.ndim == 3:
        return rgb_to_gray(img)
    return img


def _match_sizes(img1, img2):
    """Redimensiona img2 para o tamanho de img1, se necessário.
    Também ajusta o número de canais (gray <-> RGB)."""
    h1, w1 = img1.shape[0], img1.shape[1]
    if (img2.shape[0], img2.shape[1]) != (h1, w1):
        pil2 = array_to_pil(img2).resize((w1, h1))
        img2 = np.array(pil2)

    # ajustar canais
    if img1.ndim == 3 and img2.ndim == 2:
        img2 = np.stack([img2] * 3, axis=-1)
    elif img1.ndim == 2 and img2.ndim == 3:
        img2 = rgb_to_gray(img2)
    return img2


def _apply_per_channel(func, img, *args, **kwargs):
    """Aplica uma função 2D em cada canal de uma imagem RGB."""
    if img.ndim == 2:
        return func(img, *args, **kwargs)
    channels = [func(img[:, :, c], *args, **kwargs) for c in range(img.shape[2])]
    return np.stack(channels, axis=-1)


# ----------------------------------------------------------------------
# 2) OPERAÇÕES ARITMÉTICAS
# ----------------------------------------------------------------------
def add_images(img1, img2):
    """a) Soma de duas imagens, com tratamento de OVERFLOW (saturação em 255)."""
    img2 = _match_sizes(img1, img2)
    result = img1.astype(np.int32) + img2.astype(np.int32)
    return np.clip(result, 0, 255).astype(np.uint8)


def add_constant(img, value):
    """b) Soma de constante (aumento de brilho), trata OVERFLOW."""
    result = img.astype(np.int32) + int(value)
    return np.clip(result, 0, 255).astype(np.uint8)


def sub_images(img1, img2):
    """c) Subtração de duas imagens, com tratamento de UNDERFLOW (saturação em 0)."""
    img2 = _match_sizes(img1, img2)
    result = img1.astype(np.int32) - img2.astype(np.int32)
    return np.clip(result, 0, 255).astype(np.uint8)


def sub_constant(img, value):
    """d) Subtração de constante (diminui brilho), trata UNDERFLOW."""
    result = img.astype(np.int32) - int(value)
    return np.clip(result, 0, 255).astype(np.uint8)


def mul_constant(img, value):
    """e) Multiplicação por constante (aumenta/diminui contraste),
    trata OVERFLOW e UNDERFLOW."""
    result = img.astype(np.float64) * float(value)
    return np.clip(result, 0, 255).astype(np.uint8)


def div_constant(img, value):
    """f) Divisão por constante (aumenta/diminui contraste),
    trata OVERFLOW e UNDERFLOW."""
    value = float(value)
    if value == 0:
        value = 1e-6
    result = img.astype(np.float64) / value
    return np.clip(result, 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------
# 5) CONVERSÃO RGB -> ESCALA DE CINZA
# ----------------------------------------------------------------------
def rgb_to_gray(img):
    """Converte uma imagem RGB para escala de cinza usando
    a fórmula de luminosidade: 0.299R + 0.587G + 0.114B"""
    if img.ndim == 2:
        return img.copy()
    r = img[:, :, 0].astype(np.float64)
    g = img[:, :, 1].astype(np.float64)
    b = img[:, :, 2].astype(np.float64)
    gray = 0.299 * r + 0.587 * g + 0.114 * b
    return np.clip(gray, 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------
# 6 e 7) ESPELHAMENTO (FLIP)
# ----------------------------------------------------------------------
def flip_horizontal(img):
    """Inverte a imagem da esquerda para a direita (flip left-right)."""
    return np.fliplr(img).copy()


def flip_vertical(img):
    """Inverte a imagem de cima para baixo (flip up-down)."""
    return np.flipud(img).copy()


# ----------------------------------------------------------------------
# 8) DIFERENÇA ENTRE DUAS IMAGENS
# ----------------------------------------------------------------------
def diff_images(img1, img2):
    """Diferença absoluta entre duas imagens: |img1 - img2|"""
    img2 = _match_sizes(img1, img2)
    result = np.abs(img1.astype(np.int32) - img2.astype(np.int32))
    return np.clip(result, 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------
# 9 e 10) COMBINAÇÃO LINEAR (BLENDING e MÉDIA)
# ----------------------------------------------------------------------
def blend_images(img1, img2, alpha):
    """Combinação linear (blending): result = alpha*img1 + (1-alpha)*img2
    alpha entre 0 e 1."""
    img2 = _match_sizes(img1, img2)
    alpha = float(alpha)
    result = alpha * img1.astype(np.float64) + (1 - alpha) * img2.astype(np.float64)
    return np.clip(result, 0, 255).astype(np.uint8)


def average_images(img1, img2):
    """Combinação linear: média simples de duas imagens (alpha = 0.5)."""
    return blend_images(img1, img2, 0.5)


# ----------------------------------------------------------------------
# 11) OPERAÇÕES LÓGICAS (apenas imagens binárias)
# ----------------------------------------------------------------------
def to_binary(img, threshold=127):
    """Converte uma imagem (em cinza) para binária (0 ou 255)."""
    gray = _to_gray_2d(img)
    bin_img = np.where(gray >= threshold, 255, 0).astype(np.uint8)
    return bin_img


def logic_and(img1, img2, threshold=127):
    b1 = to_binary(img1, threshold)
    b2 = to_binary(_match_sizes(b1, img2), threshold)
    result = np.bitwise_and(b1, b2)
    return result.astype(np.uint8)


def logic_or(img1, img2, threshold=127):
    b1 = to_binary(img1, threshold)
    b2 = to_binary(_match_sizes(b1, img2), threshold)
    result = np.bitwise_or(b1, b2)
    return result.astype(np.uint8)


def logic_xor(img1, img2, threshold=127):
    b1 = to_binary(img1, threshold)
    b2 = to_binary(_match_sizes(b1, img2), threshold)
    result = np.bitwise_xor(b1, b2)
    return result.astype(np.uint8)


def logic_not(img, threshold=127):
    b1 = to_binary(img, threshold)
    return np.bitwise_not(b1).astype(np.uint8)  # 255 - b1, mas mantém 0/255


# ----------------------------------------------------------------------
# 12) LIMIARIZAÇÃO (THRESHOLDING)
# ----------------------------------------------------------------------
def threshold_image(img, threshold=127):
    """Aplica limiarização: pixel >= threshold -> 255, caso contrário -> 0."""
    gray = _to_gray_2d(img)
    return np.where(gray >= threshold, 255, 0).astype(np.uint8)


# ----------------------------------------------------------------------
# 13) NEGATIVO DA IMAGEM
# ----------------------------------------------------------------------
def negative_image(img):
    """Negativo: s = 255 - r"""
    return (255 - img.astype(np.int32)).astype(np.uint8)


# ----------------------------------------------------------------------
# 14) EQUALIZAÇÃO DE HISTOGRAMA
# ----------------------------------------------------------------------
def _equalize_channel(channel):
    hist, _ = np.histogram(channel.flatten(), bins=256, range=(0, 255))
    cdf = hist.cumsum()
    cdf_masked = np.ma.masked_equal(cdf, 0)
    cdf_min = cdf_masked.min()
    total = channel.size
    cdf_normalized = (cdf_masked - cdf_min) * 255.0 / (total - cdf_min)
    cdf_final = np.ma.filled(cdf_normalized, 0).astype(np.uint8)
    return cdf_final[channel]


def equalize_histogram(img):
    """Equalização de histograma. Para RGB, aplica em cada canal."""
    return _apply_per_channel(_equalize_channel, img)


def get_histogram(img):
    """Retorna o histograma (256 valores) da versão em cinza da imagem."""
    gray = _to_gray_2d(img)
    hist, _ = np.histogram(gray.flatten(), bins=256, range=(0, 255))
    return hist


# ----------------------------------------------------------------------
# 15) FILTROS PASSA-BAIXA: MAX, MIN, MEAN
# ----------------------------------------------------------------------
def _max_filter_2d(img, ksize):
    return ndimage.maximum_filter(img, size=ksize, mode="reflect")


def _min_filter_2d(img, ksize):
    return ndimage.minimum_filter(img, size=ksize, mode="reflect")


def _mean_filter_2d(img, ksize):
    kernel = np.ones((ksize, ksize), dtype=np.float64) / (ksize * ksize)
    result = ndimage.convolve(img.astype(np.float64), kernel, mode="reflect")
    return np.clip(result, 0, 255).astype(np.uint8)


def max_filter(img, ksize=3):
    return _apply_per_channel(_max_filter_2d, img, ksize)


def min_filter(img, ksize=3):
    return _apply_per_channel(_min_filter_2d, img, ksize)


def mean_filter(img, ksize=3):
    return _apply_per_channel(_mean_filter_2d, img, ksize)


# ----------------------------------------------------------------------
# 16) FILTRO MEDIANA (remoção de ruído sal-e-pimenta)
# ----------------------------------------------------------------------
def _median_filter_2d(img, ksize):
    return ndimage.median_filter(img, size=ksize, mode="reflect")


def median_filter(img, ksize=3):
    return _apply_per_channel(_median_filter_2d, img, ksize)


# ----------------------------------------------------------------------
# 17) FILTRO DE ORDEM (rank/order filter)
# ----------------------------------------------------------------------
def _order_filter_2d(img, ksize, rank):
    rank = int(np.clip(rank, 0, ksize * ksize - 1))
    return ndimage.rank_filter(img, rank=rank, size=ksize, mode="reflect")


def order_filter(img, ksize=3, rank=None):
    """rank vai de 0 (=MIN) até ksize*ksize-1 (=MAX). Se None, usa a mediana."""
    if rank is None:
        rank = (ksize * ksize) // 2
    return _apply_per_channel(_order_filter_2d, img, ksize, rank)


# ----------------------------------------------------------------------
# 18) SUAVIZAÇÃO CONSERVATIVA
# ----------------------------------------------------------------------
def _conservative_smoothing_2d(img, ksize=3):
    img = img.astype(np.int32)
    mn = ndimage.minimum_filter(img, size=ksize, mode="reflect")
    mx = ndimage.maximum_filter(img, size=ksize, mode="reflect")
    out = np.where(img > mx, mx, np.where(img < mn, mn, img))
    return np.clip(out, 0, 255).astype(np.uint8)


def conservative_smoothing(img, ksize=3):
    return _apply_per_channel(_conservative_smoothing_2d, img, ksize)


# ----------------------------------------------------------------------
# 19) FILTRO GAUSSIANO
# ----------------------------------------------------------------------
def _gaussian_kernel(ksize, sigma):
    ax = np.arange(-(ksize // 2), ksize // 2 + 1)
    xx, yy = np.meshgrid(ax, ax)
    kernel = np.exp(-(xx ** 2 + yy ** 2) / (2.0 * sigma ** 2))
    return kernel / kernel.sum()


def _gaussian_filter_2d(img, ksize, sigma):
    kernel = _gaussian_kernel(ksize, sigma)
    result = ndimage.convolve(img.astype(np.float64), kernel, mode="reflect")
    return np.clip(result, 0, 255).astype(np.uint8)


def gaussian_filter(img, ksize=3, sigma=1.0):
    return _apply_per_channel(_gaussian_filter_2d, img, ksize, sigma)


# ----------------------------------------------------------------------
# 20) DETECÇÃO DE BORDA DE PRIMEIRA ORDEM: PREWITT e SOBEL
# ----------------------------------------------------------------------
PREWITT_X = np.array([[-1, 0, 1],
                       [-1, 0, 1],
                       [-1, 0, 1]], dtype=np.float64)
PREWITT_Y = np.array([[-1, -1, -1],
                       [0,  0,  0],
                       [1,  1,  1]], dtype=np.float64)

SOBEL_X = np.array([[-1, 0, 1],
                     [-2, 0, 2],
                     [-1, 0, 1]], dtype=np.float64)
SOBEL_Y = np.array([[-1, -2, -1],
                     [0,   0,  0],
                     [1,   2,  1]], dtype=np.float64)


def _edge_magnitude(gray, kx, ky):
    gray_f = gray.astype(np.float64)
    gx = ndimage.convolve(gray_f, kx, mode="reflect")
    gy = ndimage.convolve(gray_f, ky, mode="reflect")
    magnitude = np.sqrt(gx ** 2 + gy ** 2)
    return np.clip(magnitude, 0, 255).astype(np.uint8)


def prewitt_edge(img):
    gray = _to_gray_2d(img)
    return _edge_magnitude(gray, PREWITT_X, PREWITT_Y)


def sobel_edge(img):
    gray = _to_gray_2d(img)
    return _edge_magnitude(gray, SOBEL_X, SOBEL_Y)


# ----------------------------------------------------------------------
# 21) DETECÇÃO DE BORDA DE SEGUNDA ORDEM: LAPLACIANO
# ----------------------------------------------------------------------
LAPLACIAN_KERNEL = np.array([[0,  1, 0],
                              [1, -4, 1],
                              [0,  1, 0]], dtype=np.float64)

LAPLACIAN_KERNEL_DIAG = np.array([[1,  1, 1],
                                   [1, -8, 1],
                                   [1,  1, 1]], dtype=np.float64)


def laplacian_edge(img, use_diagonals=False):
    gray = _to_gray_2d(img).astype(np.float64)
    kernel = LAPLACIAN_KERNEL_DIAG if use_diagonals else LAPLACIAN_KERNEL
    result = ndimage.convolve(gray, kernel, mode="reflect")
    return np.clip(np.abs(result), 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------
# 22) OPERAÇÕES MORFOLÓGICAS (Dilatação, Erosão, Abertura, Fechamento, Contorno)
# ----------------------------------------------------------------------
def _structuring_element(size=3):
    return np.ones((size, size), dtype=bool)


def dilation(img, ksize=3, threshold=127):
    bin_img = to_binary(img, threshold) > 0
    se = _structuring_element(ksize)
    result = ndimage.binary_dilation(bin_img, structure=se)
    return np.where(result, 255, 0).astype(np.uint8)


def erosion(img, ksize=3, threshold=127):
    bin_img = to_binary(img, threshold) > 0
    se = _structuring_element(ksize)
    result = ndimage.binary_erosion(bin_img, structure=se)
    return np.where(result, 255, 0).astype(np.uint8)


def opening(img, ksize=3, threshold=127):
    """Abertura = Erosão seguida de Dilatação."""
    bin_img = to_binary(img, threshold) > 0
    se = _structuring_element(ksize)
    eroded = ndimage.binary_erosion(bin_img, structure=se)
    result = ndimage.binary_dilation(eroded, structure=se)
    return np.where(result, 255, 0).astype(np.uint8)


def closing(img, ksize=3, threshold=127):
    """Fechamento = Dilatação seguida de Erosão."""
    bin_img = to_binary(img, threshold) > 0
    se = _structuring_element(ksize)
    dilated = ndimage.binary_dilation(bin_img, structure=se)
    result = ndimage.binary_erosion(dilated, structure=se)
    return np.where(result, 255, 0).astype(np.uint8)


def morphological_contour(img, ksize=3, threshold=127):
    """Contorno = Imagem original - Erosão (borda dos objetos)."""
    bin_img = to_binary(img, threshold) > 0
    se = _structuring_element(ksize)
    eroded = ndimage.binary_erosion(bin_img, structure=se)
    contour = np.logical_and(bin_img, np.logical_not(eroded))
    return np.where(contour, 255, 0).astype(np.uint8)


# ----------------------------------------------------------------------
# RECORTE DE REGIÃO
# ----------------------------------------------------------------------
def crop_image(img, x1, y1, x2, y2):
    """Recorta a região retangular definida por (x1,y1) -> (x2,y2).
    x = coluna, y = linha. Valores são clampados às dimensões da imagem."""
    h, w = img.shape[0], img.shape[1]
    x1 = int(np.clip(x1, 0, w - 1))
    x2 = int(np.clip(x2, x1 + 1, w))
    y1 = int(np.clip(y1, 0, h - 1))
    y2 = int(np.clip(y2, y1 + 1, h))
    if img.ndim == 3:
        return img[y1:y2, x1:x2, :].copy()
    return img[y1:y2, x1:x2].copy()


# ----------------------------------------------------------------------
# COMPRESSÃO DE IMAGENS
# ----------------------------------------------------------------------
import io

def compress_image(img, quality=50):
    """Comprime a imagem usando JPEG (quality 1-95) e retorna o array
    descomprimido — o efeito da compressão fica visível nos artefatos.
    Também retorna o tamanho em bytes antes e depois."""
    pil_img = array_to_pil(img)
    if pil_img.mode != "RGB":
        pil_img = pil_img.convert("RGB")

    # tamanho original (PNG sem perdas)
    buf_orig = io.BytesIO()
    pil_img.save(buf_orig, format="PNG")
    size_orig = buf_orig.tell()

    # compressão JPEG com a qualidade escolhida
    buf_comp = io.BytesIO()
    quality = int(np.clip(quality, 1, 95))
    pil_img.save(buf_comp, format="JPEG", quality=quality)
    size_comp = buf_comp.tell()

    # decodifica de volta para mostrar os artefatos
    buf_comp.seek(0)
    result = np.array(Image.open(buf_comp))

    ratio = (1 - size_comp / size_orig) * 100
    return result, size_orig, size_comp, ratio
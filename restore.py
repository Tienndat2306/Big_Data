"""Khôi phục dữ liệu gốc trên Windows, Linux hoặc macOS, không cần pip."""
import argparse
import hashlib
import lzma
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = {
    'amazon': ('Tuan3/amazon_metadata.csv', '50773eb6a2024915e9ae38471ab383f3bd3e289d2f1432e99954375ae03f9600'),
    'retail': ('KiemTra/data/Retail_Orders_606k.csv', '38d81cde2f4c4ae6fc69635b8c5ceda549d96989fba8af9f3c7400b351ef8410'),
    'shop': ('Tuan3/shop_transactions.csv', '52608e26466a639f5b2cebb5fb91f2a66812d9f78d81058736fc41c68de2187d'),
    'ecommerce': ('Tuan3/ecommerce_products.csv', 'bcb77e408f5c10036f860f1f65c5519931240fbc3f056cd219d2a4a6338703a4'),
}


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def restore(path, expected):
    target = ROOT / path
    if target.exists():
        if digest(target) != expected:
            raise ValueError(f'{path} khác dữ liệu gốc. Hãy sao lưu và đổi tên trước khi khôi phục.')
        print('Đã có:', path)
        return
    archive = ROOT / 'datasets' / (target.name + '.xz')
    parts = sorted(archive.parent.glob(archive.name + '.[0-9][0-9][0-9]'))
    if not parts and not archive.exists():
        raise FileNotFoundError(f'Thiếu dữ liệu cho {path}. Kiểm tra thư mục datasets/.')
    target.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        temp = Path(folder) / target.name
        decoder = lzma.LZMADecompressor()
        with temp.open('wb') as dst:
            for piece in parts or [archive]:
                with piece.open('rb') as src:
                    for block in iter(lambda: src.read(256 * 1024), b''):
                        dst.write(decoder.decompress(block))
        if not decoder.eof:
            raise ValueError(f'Chưa đủ các phần của {archive.name}')
        if digest(temp) != expected:
            raise ValueError(f'SHA-256 không khớp: {path}')
        temp.rename(target)
    print('Đã khôi phục:', path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dataset', choices=['all', *FILES], default='all', nargs='?')
    args = parser.parse_args()
    for key, item in FILES.items():
        if args.dataset in ('all', key):
            restore(*item)

import cv2
from PIL import Image
import sys

# Ảnh người dùng vừa upload (được cache trong VS Code)
# Thử đọc từ các vị trí có thể
test_paths = [
    r"c:\Users\Admin\AppData\Roaming\Code\User\workspaceStorage\89b3f69479e47c04c0e3e34fa2e4d6bd\GitHub.copilot-chat\ed90ee67ad4f2e37bc0a47077ec7db2c8859db24d09f8d0c959f90bb.png"
]

# Kiểm tra file ảnh bị lỗi từ RGBImages
broken_file = r"RGBImages\2_29_27_833__2_29_29_165_0000012161080011810801920.jpeg"

print("=== Kiểm tra file ảnh bị lỗi ===")
print(f"File: {broken_file}")

# Thử đọc bằng OpenCV
img_cv = cv2.imread(broken_file)
print(f"OpenCV: {'✓ Đọc được' if img_cv is not None else '✗ Không đọc được'}")
if img_cv is not None:
    print(f"  Shape: {img_cv.shape}")
    print(f"  Dtype: {img_cv.dtype}")

# Thử đọc bằng PIL
try:
    img_pil = Image.open(broken_file)
    print(f"PIL: ✓ Đọc được")
    print(f"  Size: {img_pil.size}")
    print(f"  Mode: {img_pil.mode}")
    print(f"  Format: {img_pil.format}")
except Exception as e:
    print(f"PIL: ✗ Lỗi - {e}")

# Kiểm tra nội dung file
try:
    with open(broken_file, 'rb') as f:
        header = f.read(20)
        print(f"\nFile header (20 bytes): {header.hex()}")
        
        # JPEG header nên bắt đầu bằng FFD8
        if header[:2] == b'\xff\xd8':
            print("  ✓ JPEG header hợp lệ")
        else:
            print("  ✗ JPEG header KHÔNG hợp lệ!")
            print(f"  Expected: ffd8, Got: {header[:2].hex()}")
except Exception as e:
    print(f"Lỗi đọc file: {e}")

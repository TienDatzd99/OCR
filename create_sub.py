import os
import cv2
import numpy as np
from paddleocr import PaddleOCR

# --- CẤU HÌNH ---
# Tên thư mục chứa ảnh (Mặc định của VideoSubFinder là TXTImages)
IMAGE_FOLDER = "RGBImages"  # Dùng ảnh RGB để OCR chính xác hơn
# Tên file sub xuất ra
OUTPUT_FILE = "ket_qua_sub.srt"
# Ngôn ngữ: 'ch' (Trung), 'en' (Anh)
LANG = 'ch'
# ----------------

def read_image_safe(path):
    """
    Đọc ảnh an toàn với numpy - khắc phục lỗi cv2.imread với đường dẫn dài/phức tạp trên Windows
    """
    try:
        # Dùng Numpy đọc file nhị phân (bất chấp tên dài)
        stream = np.fromfile(path, dtype=np.uint8)
        # OpenCV giải mã từ dữ liệu trong RAM
        img = cv2.imdecode(stream, cv2.IMREAD_COLOR)
        return img
    except Exception:
        return None

def format_time_vsf_to_srt(time_str):
    """
    Chuyển đổi định dạng thời gian của VideoSubFinder sang chuẩn SRT
    Input:  0_00_02_733 (Giờ_Phút_Giây_MiniGiây)
    Output: 00:00:02,733
    """
    try:
        # Thay thế dấu gạch dưới thành dấu hai chấm và dấu phẩy
        parts = time_str.split('_')
        h, m, s, ms = parts[0], parts[1], parts[2], parts[3]
        return f"{h:0>2}:{m:0>2}:{s:0>2},{ms:0>3}"
    except Exception as e:
        return None

def main():
    # 1. Kiểm tra thư mục ảnh
    if not os.path.exists(IMAGE_FOLDER):
        print(f"LỖI: Không tìm thấy thư mục '{IMAGE_FOLDER}'!")
        print("Hãy để file code này nằm cạnh thư mục TXTImages.")
        return

    # Cho phép nhập số bắt đầu (mặc định = 1)
    try:
        start_num_input = input("Nhập số bắt đầu (Enter = 1): ").strip()
        start_num = int(start_num_input) if start_num_input else 1
    except ValueError:
        print("Số không hợp lệ, sử dụng mặc định = 1")
        start_num = 1
    
    # Chế độ ghi file
    if start_num > 1:
        file_mode = "a"  # Append - thêm vào cuối file
        print(f">>> Chế độ: APPEND - Tiếp tục từ số {start_num}")
    else:
        file_mode = "w"  # Write - ghi mới
        print(f">>> Chế độ: GHI MỚI - Bắt đầu từ số 1")

    # 2. Khởi tạo PaddleOCR (Tự tải model nếu chạy lần đầu)
    print(">>> Đang khởi động PaddleOCR với GPU...")
    ocr = PaddleOCR(
        lang=LANG,
        use_gpu=True,
        use_angle_cls=True,
        show_log=False
    )

    # 3. Lấy danh sách file ảnh và sắp xếp
    files = sorted([f for f in os.listdir(IMAGE_FOLDER) if f.endswith(('.jpg', '.jpeg', '.png'))])
    
    if not files:
        print("LỖI: Thư mục ảnh rỗng!")
        return

    print(f">>> Tìm thấy {len(files)} ảnh. Bắt đầu xử lý...")
    
    srt_content = ""
    count = start_num

    # 4. Quét từng file
    for filename in files:
        # Tên file VSF mẫu: 0_00_02_733__0_00_05_100.jpeg
        # Tách tên file để lấy thời gian bắt đầu và kết thúc
        try:
            name_body = os.path.splitext(filename)[0]
            start_part, end_part = name_body.split("__")
            
            start_time = format_time_vsf_to_srt(start_part)
            end_time = format_time_vsf_to_srt(end_part)
            
            if not start_time or not end_time:
                continue

            # Đường dẫn ảnh đầy đủ
            img_path = os.path.join(IMAGE_FOLDER, filename)
            
            # Đọc ảnh an toàn (khắc phục lỗi cv2.imread với tên file dài)
            img = read_image_safe(img_path)
            if img is None:
                print(f"[Lỗi] Không đọc được ảnh (file thực sự bị hỏng): {filename}")
                continue
            
            # Gọi PaddleOCR để đọc chữ
            result = ocr.ocr(img_path, cls=True)
            
            # Xử lý kết quả trả về
            text_lines = []
            if result and result[0]:
                for line in result[0]:
                    text = line[1][0]  # Lấy nội dung chữ
                    text_lines.append(text)
            
            full_text = " ".join(text_lines).strip()

            # Nếu có chữ thì mới ghi vào file sub
            if full_text:
                srt_block = f"{count}\n{start_time} --> {end_time}\n{full_text}\n\n"
                srt_content += srt_block
                print(f"[{count}] {start_time}: {full_text}")
                count += 1
            else:
                print(f"[Bỏ qua] Ảnh không có chữ: {filename}")

        except Exception as e:
            print(f"Lỗi khi xử lý file {filename}: {e}")
            continue

    # 5. Lưu file kết quả
    with open(OUTPUT_FILE, file_mode, encoding="utf-8") as f:
        f.write(srt_content)
    
    print("-" * 30)
    print(f">>> XONG! File sub đã lưu tại: {os.path.abspath(OUTPUT_FILE)}")
    print(f">>> Đã thêm {count - start_num} dòng sub mới (từ số {start_num} đến {count-1})")

if __name__ == "__main__":
    main()
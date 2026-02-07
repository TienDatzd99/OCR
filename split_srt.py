import os
import re

# --- CÁU HÌNH ---
INPUT_FILE = "ket_qua_sub.srt"
OUTPUT_PREFIX = "sub_part"  # sub_part_001.srt, sub_part_002.srt, ...
LINES_PER_FILE = 700  # Số dòng sub mỗi file
# ----------------

def parse_srt(content):
    """
    Phân tích file SRT thành danh sách các entry
    Mỗi entry = {"index": 1, "timecode": "00:00:14,033 --> 00:00:15,333", "text": "把药拿来"}
    """
    entries = []
    
    # Pattern để tìm entry SRT: số\ntimecode\ntext\n\n
    pattern = r'(\d+)\n([\d:,]+ --> [\d:,]+)\n(.*?)(?=\n\n|\n\d+\n[\d:,]+ -->|\Z)'
    matches = re.findall(pattern, content, re.DOTALL)
    
    for match in matches:
        index = int(match[0])
        timecode = match[1]
        text = match[2].strip()
        
        if text:  # Chỉ lấy entry có text
            entries.append({
                "index": index,
                "timecode": timecode,
                "text": text
            })
    
    return entries

def write_srt_part(entries, output_file):
    """
    Ghi danh sách entries ra file SRT, giữ nguyên số thứ tự gốc
    """
    content = ""
    for entry in entries:
        content += f"{entry['index']}\n{entry['timecode']}\n{entry['text']}\n\n"
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(content)

def main():
    # 1. Kiểm tra file input
    if not os.path.exists(INPUT_FILE):
        print(f"LỖI: Không tìm thấy file '{INPUT_FILE}'!")
        return
    
    # 2. Đọc file SRT
    print(f">>> Đang đọc file {INPUT_FILE}...")
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        content = f.read()
    
    # 3. Parse SRT
    entries = parse_srt(content)
    total = len(entries)
    print(f">>> Tìm thấy {total} dòng sub")
    
    # 4. Tính số file cần tách
    num_files = (total + LINES_PER_FILE - 1) // LINES_PER_FILE  # Làm tròn lên
    print(f">>> Sẽ tách thành {num_files} file (mỗi file ~{LINES_PER_FILE} dòng)")
    
    # 5. Tách và ghi file
    for i in range(num_files):
        start_idx = i * LINES_PER_FILE
        end_idx = min((i + 1) * LINES_PER_FILE, total)
        
        part_entries = entries[start_idx:end_idx]
        output_file = f"{OUTPUT_PREFIX}_{i+1:03d}.srt"
        
        write_srt_part(part_entries, output_file)
        
        print(f"[{i+1}/{num_files}] {output_file}: {len(part_entries)} dòng sub (từ #{start_idx+1} đến #{end_idx})")
    
    print("-" * 50)
    print(f">>> XONG! Đã tách thành {num_files} file")

if __name__ == "__main__":
    main()

import os
import re
import sys

DEFAULT_LIMIT = 30000 


def count_chars(s: str) -> int:
    """Đếm số chữ, bỏ qua khoảng trắng và xuống dòng."""
    return sum(1 for c in s if not c.isspace())


def read_text(path: str) -> str:
    for enc in ("utf-8-sig", "utf-16", "gb18030"):
        try:
            with open(path, encoding=enc) as f:
                text = f.read()
            if enc == "utf-16" and "\x00" in text:
                continue
            return text
        except (UnicodeDecodeError, UnicodeError):
            continue
    raise SystemExit("Không đọc được file: không nhận ra bảng mã (đã thử UTF-8, UTF-16, GB18030).")


def split_long_line(line: str, limit: int) -> list:
    """Một dòng dài hơn giới hạn: cắt ở dấu kết câu; nếu vẫn quá dài thì cắt cứng."""
    sentences = re.findall(r"[^。！？!?…；;]+[。！？!?…；;”」』）)]*|[。！？!?…；;]+", line)
    if not sentences:
        sentences = [line]
    pieces, buf = [], ""
    for s in sentences:
        while count_chars(s) > limit:  # câu dài bất thường (không có dấu câu)
            if buf:
                pieces.append(buf)
                buf = ""
            pieces.append(s[:limit])
            s = s[limit:]
        if buf and count_chars(buf) + count_chars(s) > limit:
            pieces.append(buf)
            buf = ""
        buf += s
    if buf:
        pieces.append(buf)
    return pieces


def split_text(text: str, limit: int) -> list:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")

    # Tách sẵn các dòng quá dài
    units = []
    for line in lines:
        if count_chars(line) > limit:
            units.extend(split_long_line(line, limit))
        else:
            units.append(line)

    chunks, cur, cur_n = [], [], 0
    for u in units:
        n = count_chars(u)
        if cur_n and n and cur_n + n > limit:
            chunks.append("\n".join(cur).strip("\n"))
            cur, cur_n = [], 0
        cur.append(u)
        cur_n += n
    if cur_n:
        chunks.append("\n".join(cur).strip("\n"))
    return chunks


def main():
    args = sys.argv[1:]
    path = args[0] if args else input("Kéo thả hoặc dán đường dẫn file .txt rồi Enter: ").strip().strip('"')
    if not os.path.isfile(path):
        raise SystemExit(f"Không tìm thấy file: {path}")

    limit = DEFAULT_LIMIT
    if len(args) > 1:
        limit = int(args[1])

    text = read_text(path)
    chunks = split_text(text, limit)

    base = os.path.splitext(os.path.basename(path))[0]
    out_dir = os.path.join(os.path.dirname(os.path.abspath(path)), base + "_parts")
    os.makedirs(out_dir, exist_ok=True)
    width = max(2, len(str(len(chunks))))

    print(f"Tổng: {count_chars(text):,} chữ -> {len(chunks)} file (tối đa {limit:,} chữ/file)\n")
    for i, c in enumerate(chunks, 1):
        name = f"{base}_part{i:0{width}d}.txt"
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            f.write(c + "\n")
        print(f"  {name}: {count_chars(c):,} chữ")
    print(f"\nĐã lưu vào: {out_dir}")


if __name__ == "__main__":
    try:
        main()
    finally:
        if len(sys.argv) <= 1 or getattr(sys, "frozen", False) or os.name == "nt":
            input("\nNhấn Enter để thoát...")

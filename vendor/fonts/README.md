# Phông chữ Be Vietnam Pro (chạy không cần mạng)

Bộ phông **Be Vietnam Pro** phục vụ hiển thị tiếng Việt có dấu trên HistoBox mà không cần tải từ Google Fonts.

- **Nguồn tải (kho gốc của tác giả):** <https://github.com/bettergui/BeVietnamPro> (thư mục `fonts/webfonts/`, cùng mã commit thượng nguồn với `github.com/google/fonts/tree/main/ofl/bevietnampro`)
- **Phiên bản:** 1.2 (commit `804e62d81abbbcdcce5686069c69b41b8c245192`, ngày 15/08/2021)
- **Tác giả:** The Be Vietnam Pro Project Authors (Lâm Bảo, Tony Le, ViệtAnh Nguyễn)
- **Giấy phép:** SIL Open Font License, Version 1.1 (toàn văn trong [OFL.txt](./OFL.txt))

## Các file trong thư mục

| File | Độ đậm (`font-weight`) | Định dạng | Dung lượng |
|---|---|---|---|
| `BeVietnamPro-Regular.woff2` | 400 (thường) | WOFF2 | 38.064 byte (~37,2 KB) |
| `BeVietnamPro-SemiBold.woff2` | 600 (hơi đậm) | WOFF2 | 40.464 byte (~39,5 KB) |
| `BeVietnamPro-ExtraBold.woff2` | 800 (rất đậm) | WOFF2 | 41.312 byte (~40,3 KB) |
| `fonts.css` | Khai báo `@font-face` dùng đường dẫn tương đối | CSS | — |
| `OFL.txt` | Giấy phép gốc SIL OFL 1.1 | Văn bản | 4.397 byte |

# Phông chữ Noto Serif (chữ có chân cho thẻ in)

Dùng cho tên triều đại, tên thẻ và đoạn mô tả nghiêng trên thẻ in (`tools/card-studio.html`), theo `docs/02` mục 4b.

- **Nguồn tải:** <https://github.com/google/fonts/tree/main/ofl/notoserif> (kho phông chính thức của Google Fonts, tải ngày 12/12/2026)
- **Tác giả:** The Noto Project Authors (<https://github.com/notofonts/latin-greek-cyrillic>)
- **Giấy phép:** SIL Open Font License, Version 1.1 (toàn văn trong [OFL-NotoSerif.txt](./OFL-NotoSerif.txt))

| File | Nội dung | Định dạng | Dung lượng |
|---|---|---|---|
| `NotoSerif-Variable.ttf` | Chữ đứng, mọi độ đậm 100–900 | TTF biến thiên | 1.887.192 byte (~1,8 MB) |
| `NotoSerif-Italic-Variable.ttf` | Chữ nghiêng, mọi độ đậm 100–900 | TTF biến thiên | 2.448.496 byte (~2,3 MB) |
| `OFL-NotoSerif.txt` | Giấy phép gốc SIL OFL 1.1 | Văn bản | 4.396 byte |

Web App (`index.html`) có nạp `fonts.css` nhưng không dùng Noto Serif nên trình duyệt không tải 2 file này; Pi không bị chậm thêm.


# Phông chữ Playfair Display (tiêu đề lớn Trang chủ)

Dùng cho tiêu đề lớn của Trang chủ (`css/home.css`). Màn chiếu, điện thoại, hologram và thẻ in không dùng phông này.

- **Nguồn tải:** <https://github.com/google/fonts/tree/main/ofl/playfairdisplay> (kho phông chính thức của Google Fonts, tải ngày 15/12/2026 theo đồng ý của thầy Bằng)
- **Tác giả:** The Playfair Display Project Authors (<https://github.com/clauseggers/Playfair-Display>)
- **Giấy phép:** SIL Open Font License, Version 1.1 (toàn văn trong [OFL-PlayfairDisplay.txt](./OFL-PlayfairDisplay.txt))

| File | Nội dung | Định dạng | Dung lượng |
|---|---|---|---|
| `PlayfairDisplay-Variable.ttf` | Chữ đứng, độ đậm 400–900 (tên gốc `PlayfairDisplay[wght].ttf`) | TTF biến thiên | 300.724 byte (~294 KB) |
| `PlayfairDisplay-Italic-Variable.ttf` | Chữ nghiêng, độ đậm 400–900 (tên gốc `PlayfairDisplay-Italic[wght].ttf`) | TTF biến thiên | 278.688 byte (~272 KB) |
| `OFL-PlayfairDisplay.txt` | Giấy phép gốc SIL OFL 1.1 | Văn bản | 4.449 byte |

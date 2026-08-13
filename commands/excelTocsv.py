import pandas as pd
import os
import glob

input_dir = "input"
output_dir = "output"

# Tạo thư mục output nếu chưa tồn tại
os.makedirs(output_dir, exist_ok=True)

# Lấy tất cả file Excel
excel_files = glob.glob(os.path.join(input_dir, "*.xlsx"))
excel_files += glob.glob(os.path.join(input_dir, "*.xls"))

if not excel_files:
    print("Không tìm thấy file Excel nào trong thư mục input.")
    exit()

for excel_file in excel_files:
    excel_name = os.path.splitext(os.path.basename(excel_file))[0]

    print(f"\nĐang xử lý: {excel_file}")

    try:
        excel = pd.ExcelFile(excel_file)

        for sheet in excel.sheet_names:
            df = pd.read_excel(excel_file, sheet_name=sheet)

            # Loại bỏ ký tự không hợp lệ trong tên file
            safe_sheet_name = "".join(
                c for c in sheet
                if c not in r'\/:*?"<>|'
            )

            output_file = os.path.join(
                output_dir,
                f"{excel_name}_{safe_sheet_name}.csv"
            )

            df.to_csv(
                output_file,
                index=False,
                encoding="utf-8-sig"
            )

            print(f"  -> {output_file}")

    except Exception as e:
        print(f"  Lỗi khi xử lý {excel_file}: {e}")

print("\nHoàn thành!")
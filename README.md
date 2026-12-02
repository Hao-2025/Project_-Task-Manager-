# Task Manager Pro
English

A desktop daily task management application built with **Python**, **Flet**, and **SQLite**, featuring local persistence, real-time search, status filtering, a completion progress bar, Light/Dark theme switching, and CSV export.

## Features

* **Task Management (CRUD):** Add new tasks, toggle completion states, edit tasks inline, and delete items.
* **Search & Filtering:** Search tasks by keyword in real time; filter by **All**, **Active**, or **Completed**, and clear completed tasks with one click.
* **Progress Tracking:** Automatically calculates task completion ratio and percentage.
* **Light / Dark Mode:** Toggle between light and dark themes directly from the header.
* **CSV Export:** Export tasks to `tasks_export.csv` encoded with UTF-8 with BOM so Vietnamese characters open cleanly in Excel.

## Tech Stack

* **Language:** Python 3
* **UI Framework:** Flet
* **Database:** SQLite (`sqlite3`)
* **Packaging:** PyInstaller

## Project Structure

```text
├── database.py   # SQLite schema initialization, CRUD operations, and CSV export
├── main.py       # Flet user interface and event handlers
└── README.md     # Project documentation
```

Tiếng Việt

Ứng dụng quản lý công việc hằng ngày trên Desktop xây dựng bằng **Python**, **Flet** và **SQLite**, lưu dữ liệu cục bộ, hỗ trợ tìm kiếm, lọc trạng thái, theo dõi tiến độ, chuyển đổi giao diện Sáng/Tối và xuất dữ liệu ra file CSV.

## Tính năng chính

* **Quản lý công việc (CRUD):** Thêm công việc mới, đánh dấu hoàn thành/chưa hoàn thành, sửa trực tiếp trên dòng (inline edit) và xóa công việc.
* **Lọc & tìm kiếm nhanh:** Tìm kiếm theo từ khóa theo thời gian thực; lọc theo **Tất cả**, **Đang làm**, **Đã xong** và xóa nhanh các mục đã hoàn thành.
* **Thanh tiến độ trực quan:** Tự động tính tỷ lệ hoàn thành công việc kèm phần trăm.
* **Chế độ Sáng / Tối (Light / Dark Mode):** Chuyển đổi giao diện trực tiếp ngay trên thanh tiêu đề.
* **Xuất file CSV:** Xuất danh sách công việc ra `tasks_export.csv` (mã hóa UTF-8 with BOM để mở tiếng Việt không lỗi trên Excel).

## Công nghệ sử dụng

* **Ngôn ngữ:** Python 3
* **Giao diện (UI):** Flet
* **Cơ sở dữ liệu:** SQLite (`sqlite3`)
* **Đóng gói ứng dụng:** PyInstaller

## Cấu trúc dự án

```text
├── database.py   # Khởi tạo bảng SQLite và xử lý các thao tác CRUD + xuất CSV
├── main.py       # Giao diện Flet và luồng tương tác người dùng
└── README.md     # Tài liệu mô tả dự án
```
import flet as ft
import database as db


def main(page: ft.Page):
    page.title = "Task Manager Pro"
    page.window.width = 500
    page.window.height = 680
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#F1F5F9"  # Nền xám xanh dịu mắt giúp làm nổi bật các thẻ trắng
    page.padding = 24  # Khoảng đệm tổng thể xung quanh cửa sổ

    db.init_db()

    task_list_view = ft.ListView(expand=True, spacing=10)
    editing_id = None

    current_filter = "all"  # "all" | "active" | "completed"

    def handle_clear_completed(e):
        all_tasks = db.search_tasks("")
        for task_id, _, is_done in all_tasks:
            if bool(is_done):
                db.delete_task(task_id)
        load_tasks(search_input.value)

    def load_tasks(keyword=""):
        nonlocal editing_id
        task_list_view.controls.clear()
        tasks = db.search_tasks(keyword)

        total_count = len(tasks)
        done_count = sum(1 for _, _, is_done in tasks if is_done)
        ratio = (done_count / total_count) if total_count > 0 else 0

        progress_bar.value = ratio
        progress_label.value = (
            f"Đã hoàn thành {done_count}/{total_count} công việc ({int(ratio * 100)}%)"
            if total_count > 0
            else "Chưa có công việc nào"
        )

        if current_filter == "active":
            filtered_tasks = [(tid, t, done) for tid, t, done in tasks if not bool(done)]
        elif current_filter == "completed":
            filtered_tasks = [(tid, t, done) for tid, t, done in tasks if bool(done)]
        else:
            filtered_tasks = tasks

        for task_id, title, is_done in filtered_tasks:
            is_checked = bool(is_done)

            # 1. CHẾ ĐỘ SỬA TRỰC TIẾP (INLINE EDITING)
            if task_id == editing_id:
                edit_input = ft.TextField(
                    value=title,
                    expand=True,
                    autofocus=True,
                    height=42,
                    text_size=14,
                    border_radius=8,
                    border_color="#3B82F6",
                    content_padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                    on_submit=lambda e, tid=task_id: save_inline(e, tid),
                )

                def save_inline(e, tid=task_id):
                    nonlocal editing_id
                    new_val = edit_input.value.strip()
                    if new_val:
                        db.update_task_title(tid, new_val)
                    editing_id = None
                    load_tasks(search_input.value)

                def cancel_inline(e):
                    nonlocal editing_id
                    editing_id = None
                    load_tasks(search_input.value)

                row_content = ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        edit_input,
                        ft.Row(
                            spacing=2,
                            controls=[
                                ft.IconButton(
                                    icon=ft.Icons.CHECK_CIRCLE,
                                    icon_color="#16A34A",
                                    tooltip="Lưu",
                                    on_click=save_inline,
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.CANCEL,
                                    icon_color="#DC2626",
                                    tooltip="Hủy",
                                    on_click=cancel_inline,
                                ),
                            ],
                        ),
                    ],
                )

            else:
                # 2. CHẾ ĐỘ HIỂN THỊ BÌNH THƯỜNG
                is_dark = page.theme_mode == ft.ThemeMode.DARK

                if is_checked:
                    title_color = "#64748B" if is_dark else "#94A3B8"
                else:
                    title_color = "#F8FAFC" if is_dark else "#1E293B"

                def make_checkbox_action(tid):
                    return lambda e: (db.toggle_task(tid, e.control.value), load_tasks(search_input.value))

                def make_delete_action(tid):
                    return lambda e: (db.delete_task(tid), load_tasks(search_input.value))

                def start_editing(tid):
                    nonlocal editing_id
                    editing_id = tid
                    load_tasks(search_input.value)

                row_content = ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Row(
                            expand=True,
                            spacing=10,
                            controls=[
                                ft.Checkbox(
                                    value=is_checked,
                                    active_color="#2563EB",
                                    on_change=make_checkbox_action(task_id),
                                ),
                                ft.Text(
                                    value=title,
                                    size=15,
                                    weight=ft.FontWeight.W_500,
                                    expand=True,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                    style=ft.TextStyle(
                                        decoration=ft.TextDecoration.LINE_THROUGH if is_checked else ft.TextDecoration.NONE,
                                        color=title_color,
                                    ),
                                ),
                            ],
                        ),
                        ft.Row(
                            spacing=0,
                            controls=[
                                ft.IconButton(
                                    icon=ft.Icons.EDIT_OUTLINED,
                                    icon_color="#2563EB",
                                    icon_size=20,
                                    tooltip="Sửa",
                                    on_click=lambda e, tid=task_id: start_editing(tid),
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    icon_color="#EF4444",
                                    icon_size=20,
                                    tooltip="Xóa",
                                    on_click=make_delete_action(task_id),
                                ),
                            ],
                        ),
                    ],
                )

            if is_dark:
                card_bgcolor = "#1E293B" if not is_checked else "#172033"
                card_border = "#334155"
            else:
                card_bgcolor = "#FFFFFF" if not is_checked else "#F8FAFC"
                card_border = "#E2E8F0"

            # Bọc mỗi dòng vào một Card (Container) có Padding, Bo góc và Viền mảnh
            task_card = ft.Container(
                content=row_content,
                bgcolor=card_bgcolor,
                padding=ft.Padding.symmetric(horizontal=14, vertical=8),
                border_radius=12,
                border=ft.Border.all(1, card_border),
            )

            task_list_view.controls.append(task_card)

        page.update()

    # Khai báo dòng thông báo lỗi ngoài hàm load_tasks()
    error_label = ft.Text(
        value="Vui lòng không để trống!",
        color="#EF4444",
        size=12,
        visible=False,
    )

    def clear_error(e):
        if error_label.visible:
            error_label.visible = False
            error_label.update()

    # Ô nhập công việc mới được bo góc & đổ nền trắng đồng bộ
    new_task_input = ft.TextField(
        hint_text="Thêm công việc mới...",
        hint_style=ft.TextStyle(color="#94A3B8"),
        bgcolor="#FFFFFF",
        border_radius=12,
        border_color="#CBD5E1",
        focused_border_color="#2563EB",
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=14),
        expand=True,
        max_length=100,
        on_submit=lambda e: handle_add_task(e),
        on_change=clear_error,
    )

    search_input = ft.TextField(
        hint_text="Tìm kiếm công việc...",
        hint_style=ft.TextStyle(color="#94A3B8"),
        bgcolor="#FFFFFF",
        border_radius=12,
        border_color="#CBD5E1",
        focused_border_color="#2563EB",
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=14),
        max_length=100,
        on_change=lambda e: load_tasks(e.control.value),
        expand=True,
    )

    def handle_add_task(e):
        title = new_task_input.value.strip()
        if not title:
            new_task_input.value = ""
            error_label.visible = True
            new_task_input.update()
            error_label.update()
            return

        error_label.visible = False
        db.add_task(title)
        new_task_input.value = ""
        load_tasks(search_input.value)

    add_button = ft.IconButton(
        icon=ft.Icons.ADD_CIRCLE_ROUNDED,
        icon_size=44,
        icon_color="#2563EB",
        tooltip="Thêm công việc",
        on_click=handle_add_task,
    )

    # Header tiêu đề có khoảng cách (margin) phía dưới
    title_text = ft.Text(
        "Task Manager Pro",
        size=26,
        weight=ft.FontWeight.BOLD,
        color="#0F172A",
    )
    subtitle_text = ft.Text(
        "Quản lý công việc hằng ngày gọn gàng & hiệu quả",
        size=13,
        color="#64748B",
    )

    def toggle_theme(e):
        is_dark = page.theme_mode == ft.ThemeMode.LIGHT
        page.theme_mode = ft.ThemeMode.DARK if is_dark else ft.ThemeMode.LIGHT
        theme_button.icon = ft.Icons.LIGHT_MODE_ROUNDED if is_dark else ft.Icons.DARK_MODE_ROUNDED
        theme_button.tooltip = "Chuyển sang chế độ sáng" if is_dark else "Chuyển sang chế độ tối"
        apply_theme_colors()
        load_tasks(search_input.value)

    theme_button = ft.IconButton(
        icon=ft.Icons.DARK_MODE_ROUNDED,
        icon_color="#475569",
        tooltip="Chuyển sang chế độ tối",
        on_click=toggle_theme,
    )

    # Header tiêu đề có khoảng cách (margin) phía dưới
    header = ft.Container(
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.START,
            controls=[
                ft.Column(spacing=4, controls=[title_text, subtitle_text]),
                theme_button,
            ],
        ),
        margin=ft.Margin.only(bottom=12),
    )

    input_section = ft.Container(
        content=ft.Column(
            spacing=4,
            controls=[
                ft.Row(
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                    controls=[new_task_input, add_button],
                ),
                error_label,
            ],
        ),
        margin=ft.Margin.only(bottom=8),
    )

    snack_bar = ft.SnackBar(
        content=ft.Text("Đã xuất file tasks_export.csv thành công!"),
        open=False,
    )
    page.overlay.append(snack_bar)

    def handle_export_csv(e):
        db.export_tasks_to_csv()
        snack_bar.open = True
        page.update()

    export_button = ft.OutlinedButton(
        content=ft.Text("Export CSV"),
        on_click=handle_export_csv,
    )

    search_row = ft.Row(
        spacing=8,
        controls=[search_input, export_button],
    )

    progress_label = ft.Text(
        value="Chưa có công việc nào",
        size=12,
        weight=ft.FontWeight.W_500,
        color="#64748B",
    )
    progress_bar = ft.ProgressBar(
        value=0,
        height=6,
        border_radius=6,
        color="#2563EB",
        bgcolor="#E2E8F0",
    )

    progress_section = ft.Container(
        content=ft.Column(spacing=6, controls=[progress_label, progress_bar]),
        margin=ft.Margin.only(top=8, bottom=4),
    )

    filter_buttons = {}

    def set_filter(mode):
        nonlocal current_filter
        current_filter = mode
        update_filter_ui()
        load_tasks(search_input.value)

    def update_filter_ui():
        is_dark = page.theme_mode == ft.ThemeMode.DARK
        for mode, btn in filter_buttons.items():
            selected = current_filter == mode
            if selected:
                bg = "#2563EB"
                fg = "#FFFFFF"
            else:
                bg = "#1E293B" if is_dark else "#E2E8F0"
                fg = "#CBD5E1" if is_dark else "#334155"

            btn.content.color = fg
            btn.style = ft.ButtonStyle(
                bgcolor=bg,
                color=fg,
                padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                shape=ft.RoundedRectangleBorder(radius=8),
            )
            if btn.page:
                btn.update()

    def make_filter_chip(label, mode):
        chip = ft.TextButton(
            content=ft.Text(label, size=12, weight=ft.FontWeight.W_600),
            style=ft.ButtonStyle(
                padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                shape=ft.RoundedRectangleBorder(radius=8),
            ),
            on_click=lambda e, m=mode: set_filter(m),
        )
        filter_buttons[mode] = chip
        return chip

    clear_completed_button = ft.TextButton(
        content=ft.Text("Xóa đã xong", size=12, weight=ft.FontWeight.W_600, color="#EF4444"),
        style=ft.ButtonStyle(
            padding=ft.Padding.symmetric(horizontal=10, vertical=6),
            shape=ft.RoundedRectangleBorder(radius=8),
        ),
        on_click=handle_clear_completed,
    )

    filter_row = ft.Row(
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        controls=[
            ft.Row(
                spacing=6,
                controls=[
                    make_filter_chip("Tất cả", "all"),
                    make_filter_chip("Đang làm", "active"),
                    make_filter_chip("Đã xong", "completed"),
                ],
            ),
            clear_completed_button,
        ],
    )

    divider = ft.Divider(height=1, color="#E2E8F0")

    def apply_theme_colors():
        is_dark = page.theme_mode == ft.ThemeMode.DARK

        page.bgcolor = "#0F172A" if is_dark else "#F1F5F9"
        title_text.color = "#F8FAFC" if is_dark else "#0F172A"
        subtitle_text.color = "#94A3B8" if is_dark else "#64748B"
        theme_button.icon_color = "#FACC15" if is_dark else "#475569"
        divider.color = "#334155" if is_dark else "#E2E8F0"

        progress_label.color = "#94A3B8" if is_dark else "#64748B"
        progress_bar.bgcolor = "#334155" if is_dark else "#E2E8F0"

        input_bg = "#1E293B" if is_dark else "#FFFFFF"
        input_border = "#334155" if is_dark else "#CBD5E1"
        input_text = "#F8FAFC" if is_dark else "#0F172A"
        hint_color = "#64748B" if is_dark else "#94A3B8"

        for field in (new_task_input, search_input):
            field.bgcolor = input_bg
            field.border_color = input_border
            field.color = input_text
            field.hint_style = ft.TextStyle(color=hint_color)

        update_filter_ui()

    page.add(
        header,
        input_section,
        search_row,
        progress_section,
        filter_row,
        divider,
        ft.Container(content=task_list_view, expand=True, margin=ft.Margin.only(top=8)),
    )

    apply_theme_colors()
    load_tasks()

ft.run(main)
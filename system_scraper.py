import sys
import warnings
from pathlib import Path
from openpyxl import load_workbook
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFrame, QStackedWidget
)
from PySide6.QtCore import Qt, QThread, Signal, QTimer, QRect
from PySide6.QtGui import QFont, QColor, QPainter

# Suppress openpyxl warnings
warnings.filterwarnings('ignore', category=UserWarning, module='openpyxl')


class SearchThread(QThread):
    """Background thread for searching Excel files"""
    finished = Signal(dict)
    error = Signal(str)

    def __init__(self, system_number):
        super().__init__()
        self.system_number = system_number

    def run(self):
        try:
            # Get script directory - handle both normal script and PyInstaller .exe
            if getattr(sys, 'frozen', False):
                # Running as a compiled .exe - use the executable's directory
                script_dir = Path(sys.executable).parent
            else:
                # Running as a normal script
                script_dir = Path(__file__).parent

            excel_folder = script_dir / "excel_files"

            # Check if excel_files folder exists
            if not excel_folder.exists():
                self.error.emit("excel_files folder not found")
                return

            # Get all Excel files
            excel_files = list(excel_folder.glob("*.xlsx")) + list(excel_folder.glob("*.xls"))

            if not excel_files:
                self.error.emit("No Excel files found in excel_files folder")
                return

            # Search through files
            for excel_file in excel_files:
                try:
                    workbook = load_workbook(excel_file, data_only=True)
                    sheet = workbook.active

                    # Search Column D (column 4)
                    for row in sheet.iter_rows(min_row=1):
                        cell_d = row[3] if len(row) > 3 else None  # Column D (index 3)

                        if cell_d and cell_d.value:
                            # Case-insensitive comparison
                            if str(cell_d.value).strip().lower() == self.system_number.strip().lower():
                                # Extract values
                                system_type = row[7].value if len(row) > 7 else None  # Column H
                                hours = row[9].value if len(row) > 9 else None  # Column J
                                notes = row[13].value if len(row) > 13 else None  # Column N

                                # Convert to string, handle None/empty
                                result = {
                                    'system_type': str(system_type).strip() if system_type else "—",
                                    'hours': str(hours).strip() if hours else "—",
                                    'notes': str(notes).strip() if notes else "—",
                                    'filename': excel_file.name
                                }

                                self.finished.emit(result)
                                workbook.close()
                                return

                    workbook.close()

                except Exception:
                    # Skip corrupted files and continue
                    continue

            # Not found in any file
            self.error.emit(f"System number '{self.system_number}' not found in any Excel file")

        except Exception as e:
            self.error.emit(f"Error during search: {str(e)}")


class SpinnerGraphic(QWidget):
    """Custom widget for smooth rotating spinner graphic"""
    def __init__(self):
        super().__init__()
        self.angle = 0
        self.setFixedSize(64, 64)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Translate to center
        painter.translate(self.width() / 2, self.height() / 2)
        
        # Apply rotation
        painter.rotate(self.angle)

        # Draw circular arc
        pen = painter.pen()
        pen.setColor(QColor("#00d4ff"))
        pen.setWidth(4)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)

        # Draw arc (270 degrees, leaving a gap)
        rect = QRect(-26, -26, 52, 52)
        painter.drawArc(rect, 0, 270 * 16)

    def set_angle(self, angle):
        self.angle = angle
        self.update()


class LoadingSpinner(QWidget):
    """Animated loading spinner with smooth rotation"""
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setAlignment(Qt.AlignCenter)
        self.layout.setSpacing(16)

        # Create a circular icon widget
        self.icon_container = QWidget()
        self.icon_container.setFixedSize(64, 64)
        icon_layout = QVBoxLayout(self.icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.setSpacing(0)
        icon_layout.setAlignment(Qt.AlignCenter)

        # Replace QLabel with custom spinner graphic
        self.spinner_graphic = SpinnerGraphic()
        icon_layout.addWidget(self.spinner_graphic)

        self.icon_container.setStyleSheet("""
            QWidget {
                background-color: #252d47;
                border-radius: 32px;
            }
        """)

        self.layout.addWidget(self.icon_container, 0, Qt.AlignCenter)

        self.label = QLabel("Searching files...")
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet("""
            QLabel {
                color: #e8eef7;
                font-size: 18px;
                font-weight: 600;
            }
        """)

        self.sub_label = QLabel("Looking for system number in Excel files")
        self.sub_label.setAlignment(Qt.AlignCenter)
        self.sub_label.setStyleSheet("""
            QLabel {
                color: #9ca3af;
                font-size: 14px;
            }
        """)

        self.layout.addWidget(self.label)
        self.layout.addWidget(self.sub_label)

        # Animation timer for rotation
        self.angle = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.rotate_icon)
        self.timer.start(16)  # ~60 FPS for smooth animation

    def rotate_icon(self):
        self.angle = (self.angle + 6) % 360  # Smaller increments for smoother rotation
        self.spinner_graphic.set_angle(self.angle)

    def stop(self):
        self.timer.stop()


class SystemScraperApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.search_thread = None
        self.current_system_number = ""
        self.init_ui()
        self.apply_styles()

    def init_ui(self):
        """Initialize the UI components matching v0 design"""
        self.setWindowTitle("System Finder")
        self.setMinimumSize(900, 700)
        self.resize(1100, 800)

        # Central widget with main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Header with gradient background
        self.header = QFrame()
        self.header.setObjectName("header")
        header_layout = QVBoxLayout(self.header)
        header_layout.setContentsMargins(24, 32, 24, 32)
        header_layout.setSpacing(8)

        # Header content
        header_content = QHBoxLayout()
        header_content.setSpacing(12)

        # Search icon
        self.search_icon = QLabel("🔍")
        self.search_icon.setFont(QFont("Segoe UI", 32))
        self.search_icon.setStyleSheet("color: #00d4ff;")
        header_content.addWidget(self.search_icon)

        # Title
        self.title_label = QLabel("System Finder")
        self.title_label.setFont(QFont("Segoe UI", 28, QFont.Bold))
        self.title_label.setStyleSheet("""
            QLabel {
                color: #00d4ff;
            }
        """)
        header_content.addWidget(self.title_label)

        header_content.addStretch()
        header_layout.addLayout(header_content)

        # Subtitle
        self.subtitle_label = QLabel("Search Excel files for system information")
        self.subtitle_label.setFont(QFont("Segoe UI", 14))
        self.subtitle_label.setStyleSheet("color: #9ca3af;")
        header_layout.addWidget(self.subtitle_label)

        main_layout.addWidget(self.header)

        # Main content area
        self.main_content = QWidget()
        self.main_content.setObjectName("main_content")
        content_layout = QVBoxLayout(self.main_content)
        content_layout.setContentsMargins(24, 32, 24, 32)
        content_layout.setSpacing(32)

        # Search section
        search_section = QWidget()
        search_layout = QVBoxLayout(search_section)
        search_layout.setSpacing(12)

        # Label
        self.input_label = QLabel("System Number")
        self.input_label.setFont(QFont("Segoe UI", 13))
        self.input_label.setStyleSheet("color: #e8eef7;")
        search_layout.addWidget(self.input_label)

        # Input row
        input_row = QHBoxLayout()
        input_row.setSpacing(12)

        self.system_input = QLineEdit()
        self.system_input.setPlaceholderText("Enter system number (e.g., B10183-PJ-ZGPC)")
        self.system_input.setFont(QFont("Segoe UI", 13))
        self.system_input.setMinimumHeight(48)
        self.system_input.returnPressed.connect(self.on_search)
        input_row.addWidget(self.system_input, 1)

        self.search_button = QPushButton("Search")
        self.search_button.setMinimumHeight(48)
        self.search_button.setMinimumWidth(140)
        self.search_button.setFont(QFont("Segoe UI", 13, QFont.Bold))
        self.search_button.clicked.connect(self.on_search)
        input_row.addWidget(self.search_button)

        search_layout.addLayout(input_row)

        # Help text
        help_label = QLabel("Searches Column D in all configured Excel files")
        help_label.setFont(QFont("Segoe UI", 13))
        help_label.setStyleSheet("color: #6b7280;")
        search_layout.addWidget(help_label)

        content_layout.addWidget(search_section)

        # Results section (stacked widget for different states)
        self.results_stack = QStackedWidget()
        self.results_stack.setMinimumHeight(300)

        # Empty state
        self.empty_widget = QWidget()
        empty_layout = QVBoxLayout(self.empty_widget)
        empty_layout.setAlignment(Qt.AlignCenter)
        empty_layout.setSpacing(16)

        # Icon container
        empty_icon_container = QWidget()
        empty_icon_container.setFixedSize(64, 64)
        empty_icon_container.setStyleSheet("""
            QWidget {
                background-color: #252d47;
                border-radius: 32px;
            }
        """)
        empty_icon_layout = QVBoxLayout(empty_icon_container)
        empty_icon_layout.setContentsMargins(0, 0, 0, 0)
        empty_icon = QLabel("📊")
        empty_icon.setAlignment(Qt.AlignCenter)
        empty_icon.setFont(QFont("Segoe UI", 28))
        empty_icon.setStyleSheet("color: #9ca3af;")
        empty_icon_layout.addWidget(empty_icon)

        empty_layout.addWidget(empty_icon_container, 0, Qt.AlignCenter)

        empty_title = QLabel("Enter a system number")
        empty_title.setAlignment(Qt.AlignCenter)
        empty_title.setFont(QFont("Segoe UI", 18))
        empty_title.setStyleSheet("color: #e8eef7;")
        empty_layout.addWidget(empty_title)

        empty_desc = QLabel("Type a system number above and click Search to find information from your Excel files.")
        empty_desc.setAlignment(Qt.AlignCenter)
        empty_desc.setFont(QFont("Segoe UI", 14))
        empty_desc.setStyleSheet("color: #9ca3af;")
        empty_desc.setWordWrap(True)
        empty_layout.addWidget(empty_desc)

        self.results_stack.addWidget(self.empty_widget)

        # Loading state
        self.loading_widget = LoadingSpinner()
        self.results_stack.addWidget(self.loading_widget)

        # Error state
        self.error_widget = QWidget()
        error_layout = QVBoxLayout(self.error_widget)
        error_layout.setAlignment(Qt.AlignCenter)
        error_layout.setSpacing(16)

        # Icon container
        error_icon_container = QWidget()
        error_icon_container.setFixedSize(64, 64)
        error_icon_container.setStyleSheet("""
            QWidget {
                background-color: rgba(255, 71, 87, 0.1);
                border-radius: 32px;
            }
        """)
        error_icon_layout = QVBoxLayout(error_icon_container)
        error_icon_layout.setContentsMargins(0, 0, 0, 0)
        error_icon = QLabel("⚠")
        error_icon.setAlignment(Qt.AlignCenter)
        error_icon.setFont(QFont("Segoe UI", 28))
        error_icon.setStyleSheet("color: #ff4757;")
        error_icon_layout.addWidget(error_icon)

        error_layout.addWidget(error_icon_container, 0, Qt.AlignCenter)

        error_title = QLabel("Not Found")
        error_title.setAlignment(Qt.AlignCenter)
        error_title.setFont(QFont("Segoe UI", 18))
        error_title.setStyleSheet("color: #e8eef7;")
        error_layout.addWidget(error_title)

        self.error_label = QLabel("")
        self.error_label.setAlignment(Qt.AlignCenter)
        self.error_label.setFont(QFont("Segoe UI", 14))
        self.error_label.setStyleSheet("color: #9ca3af;")
        self.error_label.setWordWrap(True)
        error_layout.addWidget(self.error_label)

        self.results_stack.addWidget(self.error_widget)

        # Success state - Card layout
        self.results_widget = QWidget()
        results_layout = QVBoxLayout(self.results_widget)
        results_layout.setSpacing(0)

        # Results card
        self.results_card = QFrame()
        self.results_card.setObjectName("results_card")
        card_layout = QVBoxLayout(self.results_card)
        card_layout.setSpacing(0)
        card_layout.setContentsMargins(0, 0, 0, 0)

        # Card header
        header_row = QHBoxLayout()
        header_row.setContentsMargins(24, 0, 24, 0)

        card_title = QLabel("Results")
        card_title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        card_title.setStyleSheet("color: #e8eef7; background-color: transparent;")
        header_row.addWidget(card_title)

        header_row.addStretch()

        self.system_number_display = QLabel("")
        self.system_number_display.setFont(QFont("Segoe UI", 14))
        self.system_number_display.setStyleSheet("color: #00d4ff; background-color: transparent;")
        header_row.addWidget(self.system_number_display)

        card_layout.addLayout(header_row)

        # Card content
        card_content = QWidget()
        card_content_layout = QVBoxLayout(card_content)
        card_content_layout.setContentsMargins(24, 24, 24, 24)
        card_content_layout.setSpacing(24)

        # Grid for System Type, Hours, File Name
        grid_layout = QHBoxLayout()
        grid_layout.setSpacing(24)

        # System Type
        system_type_section = QVBoxLayout()
        system_type_section.setSpacing(4)
        st_label = QLabel("System Type")
        st_label.setFont(QFont("Segoe UI", 13))
        st_label.setStyleSheet("color: #9ca3af;")
        system_type_section.addWidget(st_label)

        self.system_type_label = QLabel("—")
        self.system_type_label.setFont(QFont("Segoe UI", 15))
        self.system_type_label.setStyleSheet("color: #00d4ff;")
        system_type_section.addWidget(self.system_type_label)
        grid_layout.addLayout(system_type_section, 1)

        # Hours
        hours_section = QVBoxLayout()
        hours_section.setSpacing(4)
        h_label = QLabel("Hours")
        h_label.setFont(QFont("Segoe UI", 13))
        h_label.setStyleSheet("color: #9ca3af;")
        h_label.setAlignment(Qt.AlignCenter)
        hours_section.addWidget(h_label)

        self.hours_label = QLabel("—")
        self.hours_label.setFont(QFont("Segoe UI", 15))
        self.hours_label.setStyleSheet("color: #00d4ff;")
        self.hours_label.setAlignment(Qt.AlignCenter)
        hours_section.addWidget(self.hours_label)
        grid_layout.addLayout(hours_section, 1)

        # File Name
        file_section = QVBoxLayout()
        file_section.setSpacing(4)
        f_label = QLabel("Found In")
        f_label.setFont(QFont("Segoe UI", 13))
        f_label.setStyleSheet("color: #9ca3af;")
        file_section.addWidget(f_label)

        self.filename_label = QLabel("—")
        self.filename_label.setFont(QFont("Segoe UI", 15))
        self.filename_label.setStyleSheet("color: #e8eef7;")
        self.filename_label.setWordWrap(True)
        file_section.addWidget(self.filename_label)
        grid_layout.addLayout(file_section, 1)

        card_content_layout.addLayout(grid_layout)

        # Notes section
        notes_section = QVBoxLayout()
        notes_section.setSpacing(8)
        n_label = QLabel("Notes")
        n_label.setFont(QFont("Segoe UI", 13))
        n_label.setStyleSheet("color: #9ca3af;")
        notes_section.addWidget(n_label)

        self.notes_label = QLabel("—")
        self.notes_label.setFont(QFont("Segoe UI", 14))
        self.notes_label.setStyleSheet("color: #e8eef7;")
        self.notes_label.setWordWrap(True)
        notes_section.addWidget(self.notes_label)

        card_content_layout.addLayout(notes_section)

        card_layout.addWidget(card_content)

        # Card footer
        card_footer = QFrame()
        card_footer.setObjectName("card_footer")
        footer_row = QHBoxLayout(card_footer)
        footer_row.setContentsMargins(24, 16, 24, 16)

        footer_row.addStretch()

        self.clear_button = QPushButton("✕ Clear")
        self.clear_button.setFont(QFont("Segoe UI", 13))
        self.clear_button.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: none;
                color: #9ca3af;
                padding: 8px 16px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #252d47;
                color: #e8eef7;
            }
        """)
        self.clear_button.clicked.connect(self.on_clear)
        footer_row.addWidget(self.clear_button)

        card_layout.addWidget(card_footer)

        results_layout.addWidget(self.results_card)
        self.results_stack.addWidget(self.results_widget)

        content_layout.addWidget(self.results_stack, 1)

        main_layout.addWidget(self.main_content, 1)

        # Footer
        self.footer = QFrame()
        self.footer.setObjectName("footer")
        footer_layout = QHBoxLayout(self.footer)
        footer_layout.setContentsMargins(24, 16, 24, 16)

        footer_layout.addStretch()

        footer_text = QLabel("System Finder • Made by Sankar | v1.0")
        footer_text.setFont(QFont("Segoe UI", 13))
        footer_text.setStyleSheet("color: #6b7280;")
        footer_layout.addWidget(footer_text)

        footer_layout.addStretch()

        main_layout.addWidget(self.footer)

        # Set initial state
        self.show_empty_state()

    def apply_styles(self):
        """Apply dark theme styling matching v0 design"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0a0e27;
            }

            QWidget {
                background-color: #0a0e27;
                color: #e8eef7;
            }

            #header {
                background-color: #0a0e27;
                border-bottom: 1px solid #2d3748;
            }

            #main_content {
                background-color: #0a0e27;
            }

            #footer {
                background-color: #0a0e27;
                border-top: 1px solid #2d3748;
            }

            QLineEdit {
                background-color: #252d47;
                border: 2px solid #2d3748;
                border-radius: 8px;
                padding: 12px 16px;
                color: #e8eef7;
                font-size: 13px;
            }

            QLineEdit:focus {
                border: 2px solid #00d4ff;
            }

            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #00d4ff, stop:1 #0099ff);
                border: none;
                border-radius: 8px;
                color: #0a0e27;
                font-weight: bold;
                padding: 12px 24px;
            }

            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #00e5ff, stop:1 #00aaff);
            }

            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0099ff, stop:1 #0077cc);
            }

            QPushButton:disabled {
                background: #2d3748;
                color: #6b7280;
                opacity: 0.5;
            }

            #results_card {
                background-color: #1a1f3a;
                border: 1px solid #2d3748;
                border-radius: 12px;
            }

            #card_header {
                background-color: transparent;
                border: none;
            }

            #card_footer {
                background-color: transparent;
                border-top: 1px solid #2d3748;
            }

            QStackedWidget {
                background-color: transparent;
            }
        """)

    def show_empty_state(self):
        """Show empty state"""
        self.results_stack.setCurrentWidget(self.empty_widget)

    def show_loading_state(self):
        """Show loading state"""
        self.results_stack.setCurrentWidget(self.loading_widget)

    def show_results_state(self):
        """Show results state"""
        self.results_stack.setCurrentWidget(self.results_widget)

    def show_error_state(self, error_message):
        """Show error state"""
        self.error_label.setText(error_message)
        self.results_stack.setCurrentWidget(self.error_widget)

    def on_search(self):
        """Handle search button click"""
        system_number = self.system_input.text().strip()

        if not system_number:
            self.show_error_state("Please enter a system number")
            return

        self.current_system_number = system_number

        # Disable search button
        self.search_button.setEnabled(False)
        self.system_input.setEnabled(False)

        # Show loading state
        self.show_loading_state()

        # Start search thread
        self.search_thread = SearchThread(system_number)
        self.search_thread.finished.connect(self.on_search_finished)
        self.search_thread.error.connect(self.on_search_error)
        self.search_thread.start()

    def on_search_finished(self, result):
        """Handle search completion with results"""
        # Re-enable UI
        self.search_button.setEnabled(True)
        self.system_input.setEnabled(True)

        # Update results
        self.system_type_label.setText(result['system_type'])
        self.hours_label.setText(result['hours'])
        self.notes_label.setText(result['notes'])
        self.filename_label.setText(result['filename'])
        self.system_number_display.setText(self.current_system_number.upper())

        # Show results
        self.show_results_state()

    def on_search_error(self, error_message):
        """Handle search error"""
        # Re-enable UI
        self.search_button.setEnabled(True)
        self.system_input.setEnabled(True)

        # Show error
        self.show_error_state(error_message)

    def on_clear(self):
        """Handle clear button click"""
        self.system_input.clear()
        self.current_system_number = ""
        self.show_empty_state()
        self.system_input.setFocus()


def main():
    app = QApplication(sys.argv)
    scraper = SystemScraperApp()
    scraper.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()

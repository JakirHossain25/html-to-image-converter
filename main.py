import sys
import os
import csv
import re
import random
import string
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QTextEdit, QPushButton, 
                             QFileDialog, QMessageBox, QComboBox, QDialog,
                             QGroupBox, QLineEdit, QProgressBar, QListWidget,
                             QSplitter, QFrame, QCheckBox, QTabWidget, QSizePolicy)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QPalette, QColor, QIcon
from html2image import Html2Image
from docx import Document
from docx.shared import Inches
import tempfile
import imgkit
from fpdf import FPDF
from PIL import Image
from PyQt5.QtWebEngineWidgets import QWebEngineView
import webbrowser

class ConversionWorker(QThread):
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, html_template, emails, output_dir, formats, parent=None):
        super().__init__(parent)
        self.html_template = html_template
        self.emails = emails
        self.output_dir = output_dir
        self.formats = formats
        self.is_running = True

    def run(self):
        try:
            total_emails = len(self.emails)
            for idx, email in enumerate(self.emails):
                if not self.is_running:
                    break
                
                # Generate random values
                rand_num = str(random.randint(10000000, 9999999999))  # 8-10 digits
                rand_alphanum = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
                
                # Replace placeholders
                html_content = self.html_template.replace("#EMAIL#", email)
                html_content = html_content.replace("#DATE#", datetime.now().strftime("%Y-%m-%d"))
                html_content = html_content.replace("#RAND#", rand_num)
                html_content = html_content.replace("#RANDI#", rand_alphanum)
                
                self.status.emit(f"Processing {email} ({idx+1}/{total_emails})")
                
                # Convert to all requested formats
                if 'png' in self.formats:
                    self.convert_to_png(html_content, self.output_dir, email)
                
                if 'jpg' in self.formats:
                    self.convert_to_jpg(html_content, self.output_dir, email)
                
                if 'gif' in self.formats:
                    self.convert_to_gif(html_content, self.output_dir, email)
                
                if 'webp' in self.formats:
                    self.convert_to_webp(html_content, self.output_dir, email)
                
                if 'ico' in self.formats:
                    self.convert_to_ico(html_content, self.output_dir, email)
                
                if 'flat_pdf' in self.formats:
                    self.convert_to_flat_pdf(html_content, self.output_dir, email)
                
                if 'pdf' in self.formats:
                    self.convert_to_pdf(html_content, self.output_dir, email)
                
                if 'word' in self.formats:
                    self.convert_to_word(html_content, self.output_dir, email)
                
                self.progress.emit(int((idx + 1) / total_emails * 100))
            
            self.status.emit("Conversion completed successfully!")
            self.finished.emit()
            
        except Exception as e:
            self.error.emit(str(e))

    def stop(self):
        self.is_running = False

    def clean_filename(self, email):
        """Clean email for filename using proper format like jakirhossain2520@yahoo.com"""
        # Remove any special characters that aren't allowed in filenames
        clean_email = re.sub(r'[<>:"/\\|?*]', '', email)
        # Replace @ with _at_ only if needed for the filename, but we'll keep @ for proper email format
        # Actually, we want to keep the proper email format in the filename
        return clean_email

    def convert_to_png(self, html_content, output_dir, email):
        hti = Html2Image(output_path=output_dir)
        filename = self.clean_filename(email)
        hti.screenshot(html_str=html_content, save_as=f"{filename}.png")

    def convert_to_jpg(self, html_content, output_dir, email):
        hti = Html2Image(output_path=output_dir)
        filename = self.clean_filename(email)
        hti.screenshot(html_str=html_content, save_as=f"{filename}.jpg")

    def convert_to_gif(self, html_content, output_dir, email):
        # For GIF, we'll create a simple animated GIF with two frames
        hti = Html2Image(output_path=output_dir)
        filename = self.clean_filename(email)
        temp_png = os.path.join(output_dir, f"{filename}_temp.png")
        hti.screenshot(html_str=html_content, save_as=f"{filename}_temp.png")
        
        # Create a simple 2-frame GIF
        img = Image.open(temp_png)
        img2 = img.copy()
        images = [img, img2]
        output_path = os.path.join(output_dir, f"{filename}.gif")
        images[0].save(output_path, save_all=True, append_images=images[1:], 
                      duration=1000, loop=0)
        os.remove(temp_png)

    def convert_to_webp(self, html_content, output_dir, email):
        hti = Html2Image(output_path=output_dir)
        filename = self.clean_filename(email)
        temp_png = os.path.join(output_dir, f"{filename}_temp.png")
        hti.screenshot(html_str=html_content, save_as=f"{filename}_temp.png")
        
        img = Image.open(temp_png)
        output_path = os.path.join(output_dir, f"{filename}.webp")
        img.save(output_path, 'WEBP')
        os.remove(temp_png)

    def convert_to_ico(self, html_content, output_dir, email):
        hti = Html2Image(output_path=output_dir)
        filename = self.clean_filename(email)
        temp_png = os.path.join(output_dir, f"{filename}_temp.png")
        hti.screenshot(html_str=html_content, save_as=f"{filename}_temp.png")
        
        img = Image.open(temp_png)
        output_path = os.path.join(output_dir, f"{filename}.ico")
        img.save(output_path)
        os.remove(temp_png)

    def convert_to_flat_pdf(self, html_content, output_dir, email):
        # Using imgkit to create a flat PDF (image-based)
        try:
            options = {
                'format': 'pdf',
                'enable-local-file-access': None
            }
            filename = self.clean_filename(email)
            output_path = os.path.join(output_dir, f"{filename}_flat.pdf")
            imgkit.from_string(html_content, output_path, options=options)
        except Exception as e:
            # Fallback to html2image if imgkit fails
            self.status.emit(f"imgkit failed: {str(e)}, using fallback")
            hti = Html2Image(output_path=output_dir)
            filename = self.clean_filename(email)
            temp_png = os.path.join(output_dir, f"{filename}_temp.png")
            hti.screenshot(html_str=html_content, save_as=f"{filename}_temp.png")
            
            img = Image.open(temp_png)
            output_path = os.path.join(output_dir, f"{filename}_flat.pdf")
            img.save(output_path, 'PDF')
            os.remove(temp_png)

    def convert_to_pdf(self, html_content, output_dir, email):
        # Using fpdf for a text-based PDF (simplified approach)
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        # Simple text extraction from HTML - you might want to enhance this
        text_content = " ".join(html_content.split()).replace("<", " ").replace(">", " ").replace("/", " ")
        pdf.multi_cell(0, 10, text_content)
        filename = self.clean_filename(email)
        output_path = os.path.join(output_dir, f"{filename}.pdf")
        pdf.output(output_path)

    def convert_to_word(self, html_content, output_dir, email):
        # Simple conversion to Word - you might want to enhance this
        doc = Document()
        # Simple text extraction from HTML
        text_content = " ".join(html_content.split()).replace("<", " ").replace(">", " ").replace("/", " ")
        doc.add_paragraph(text_content)
        filename = self.clean_filename(email)
        output_path = os.path.join(output_dir, f"{filename}.docx")
        doc.save(output_path)


class JpgConversionWorker(QThread):
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, jpg_files, output_dir, formats, parent=None):
        super().__init__(parent)
        self.jpg_files = jpg_files
        self.output_dir = output_dir
        self.formats = formats
        self.is_running = True

    def run(self):
        try:
            total_files = len(self.jpg_files)
            for idx, jpg_file in enumerate(self.jpg_files):
                if not self.is_running:
                    break
                
                file_name = os.path.splitext(os.path.basename(jpg_file))[0]
                clean_name = re.sub(r'[<>:"/\\|?*]', '', file_name)
                
                self.status.emit(f"Processing {file_name} ({idx+1}/{total_files})")
                
                # Convert to all requested formats
                if 'pdf' in self.formats:
                    self.convert_jpg_to_pdf(jpg_file, self.output_dir, clean_name)
                
                if 'word' in self.formats:
                    self.convert_jpg_to_word(jpg_file, self.output_dir, clean_name)
                
                self.progress.emit(int((idx + 1) / total_files * 100))
            
            self.status.emit("Conversion completed successfully!")
            self.finished.emit()
            
        except Exception as e:
            self.error.emit(str(e))

    def stop(self):
        self.is_running = False

    def convert_jpg_to_pdf(self, jpg_file, output_dir, file_name):
        try:
            image = Image.open(jpg_file)
            # Convert to PDF
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            output_path = os.path.join(output_dir, f"{file_name}.pdf")
            image.save(output_path, 'PDF')
        except Exception as e:
            self.error.emit(f"Error converting {jpg_file} to PDF: {str(e)}")

    def convert_jpg_to_word(self, jpg_file, output_dir, file_name):
        try:
            # Create a new Word document
            doc = Document()
            
            # Add the image to the document
            doc.add_picture(jpg_file, width=Inches(6))  # Adjust size as needed
            
            # Save the document
            output_path = os.path.join(output_dir, f"{file_name}.docx")
            doc.save(output_path)
        except Exception as e:
            self.error.emit(f"Error converting {jpg_file} to Word: {str(e)}")


class PreviewDialog(QDialog):
    def __init__(self, html_content):
        super().__init__()
        self.setWindowTitle("HTML Preview")
        self.setGeometry(100, 100, 800, 600)
        
        layout = QVBoxLayout()
        
        # Web view for HTML preview
        self.web_view = QWebEngineView()
        self.web_view.setHtml(html_content)
        
        # Button layout
        button_layout = QHBoxLayout()
        
        open_browser_button = QPushButton("Open in Default Browser")
        open_browser_button.clicked.connect(self.open_in_browser)
        
        close_button = QPushButton("Close Preview")
        close_button.clicked.connect(self.close)
        
        button_layout.addWidget(open_browser_button)
        button_layout.addStretch()
        button_layout.addWidget(close_button)
        
        layout.addWidget(self.web_view)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
    def open_in_browser(self):
        # Create a temporary HTML file
        temp_file = os.path.join(tempfile.gettempdir(), "preview.html")
        with open(temp_file, "w", encoding="utf-8") as f:
            f.write(self.web_view.page().toHtml())
        
        # Open in default browser
        webbrowser.open(f"file://{temp_file}")


class AboutDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("About")
        self.setGeometry(200, 200, 300, 200)
        self.setStyleSheet("""
            QDialog {
                background-color: #2c3e50;
                color: #ecf0f1;
            }
            QLabel {
                color: #ecf0f1;
            }
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 5px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        
        layout = QVBoxLayout()
        
        info_label = QLabel("HTML to Image Converter\n\n"
                          "Owner: JAKIR HOSSAIN\n"
                          "Contact: 01307731628\n"
                          "Country: Bangladesh")
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setFont(QFont("Arial", 10))
        
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.close)
        
        layout.addWidget(info_label)
        layout.addWidget(close_button)
        self.setLayout(layout)


class HtmlToImageConverter(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("HTML to Image Converter")
        self.setGeometry(100, 100, 1000, 700)
        
        # Initialize variables
        self.html_content = ""
        self.emails = []
        self.jpg_files = []
        self.output_dir = os.path.join(os.path.expanduser('~'), 'Documents', 'HTML_to_Image_Output')
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Supported formats
        self.supported_formats = {
            'png': 'PNG Image',
            'jpg': 'JPEG Image',
            'gif': 'GIF Image',
            'webp': 'WebP Image',
            'ico': 'ICO Icon',
            'flat_pdf': 'Flat PDF',
            'pdf': 'PDF Document',
            'word': 'Word Document'
        }
        
        # JPG conversion formats
        self.jpg_formats = {
            'pdf': 'PDF Document',
            'word': 'Word Document'
        }
        
        self.init_ui()
        
    def init_ui(self):
        # Set application style
        self.setStyleSheet("""
            QMainWindow {
                background-color: #34495e;
            }
            QWidget {
                background-color: #34495e;
                color: #ecf0f1;
                font-family: Arial;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #7f8c8d;
                border-radius: 5px;
                margin-top: 1ex;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 0 5px;
            }
            QTextEdit, QListWidget {
                background-color: #2c3e50;
                color: #ecf0f1;
                border: 1px solid #7f8c8d;
                border-radius: 3px;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #1c638e;
            }
            QPushButton:disabled {
                background-color: #7f8c8d;
            }
            QComboBox {
                background-color: #2c3e50;
                color: #ecf0f1;
                border: 1px solid #7f8c8d;
                border-radius: 3px;
                padding: 5px;
            }
            QComboBox QAbstractItemView {
                background-color: #2c3e50;
                color: #ecf0f1;
                selection-background-color: #3498db;
            }
            QProgressBar {
                border: 1px solid #7f8c8d;
                border-radius: 3px;
                text-align: center;
                background-color: #2c3e50;
            }
            QProgressBar::chunk {
                background-color: #3498db;
                width: 10px;
            }
            QLabel {
                color: #ecf0f1;
            }
            QCheckBox {
                color: #ecf0f1;
            }
            QCheckBox::indicator {
                width: 15px;
                height: 15px;
            }
            QCheckBox::indicator:unchecked {
                border: 1px solid #7f8c8d;
                background-color: #2c3e50;
            }
            QCheckBox::indicator:checked {
                border: 1px solid #7f8c8d;
                background-color: #3498db;
            }
        """)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        
        # Create tabs
        tabs = QTabWidget()
        main_layout.addWidget(tabs)
        
        # Conversion tab
        conversion_tab = QWidget()
        conversion_layout = QVBoxLayout(conversion_tab)
        tabs.addTab(conversion_tab, "HTML Conversion")
        
        # HTML Input Section
        html_group = QGroupBox("HTML Content")
        html_layout = QVBoxLayout()
        self.html_edit = QTextEdit()
        self.html_edit.setPlaceholderText("Enter your HTML content with #EMAIL#, #DATE#, #RAND#, and #RANDI# placeholders...")
        self.html_edit.textChanged.connect(self.check_conversion_possible)
        html_layout.addWidget(self.html_edit)
        
        # Preview button
        preview_btn = QPushButton("Preview HTML")
        preview_btn.clicked.connect(self.preview_html)
        html_layout.addWidget(preview_btn)
        
        html_group.setLayout(html_layout)
        conversion_layout.addWidget(html_group)
        
        # Email and Settings Section
        settings_splitter = QSplitter(Qt.Horizontal)
        
        # Email List Section
        email_group = QGroupBox("Email List")
        email_layout = QVBoxLayout()
        self.email_list = QListWidget()
        email_buttons_layout = QHBoxLayout()
        load_emails_btn = QPushButton("Load Emails from File")
        load_emails_btn.clicked.connect(self.load_emails_file)
        clear_emails_btn = QPushButton("Clear List")
        clear_emails_btn.clicked.connect(self.clear_emails)
        email_buttons_layout.addWidget(load_emails_btn)
        email_buttons_layout.addWidget(clear_emails_btn)
        email_layout.addWidget(self.email_list)
        email_layout.addLayout(email_buttons_layout)
        email_group.setLayout(email_layout)
        settings_splitter.addWidget(email_group)
        
        # Format Selection Section
        format_group = QGroupBox("Output Formats")
        format_layout = QVBoxLayout()
        self.format_checkboxes = {}
        for fmt, description in self.supported_formats.items():
            checkbox = QCheckBox(description)
            checkbox.stateChanged.connect(self.check_conversion_possible)
            self.format_checkboxes[fmt] = checkbox
            format_layout.addWidget(checkbox)
        format_group.setLayout(format_layout)
        settings_splitter.addWidget(format_group)
        
        # Output Directory Section
        output_group = QGroupBox("Output Settings")
        output_layout = QVBoxLayout()
        output_path_layout = QHBoxLayout()
        self.output_path_edit = QLineEdit(self.output_dir)
        browse_btn = QPushButton("Browse")
        browse_btn.clicked.connect(self.browse_output_dir)
        output_path_layout.addWidget(QLabel("Output Directory:"))
        output_path_layout.addWidget(self.output_path_edit)
        output_path_layout.addWidget(browse_btn)
        output_layout.addLayout(output_path_layout)
        output_group.setLayout(output_layout)
        settings_splitter.addWidget(output_group)
        
        settings_splitter.setSizes([300, 200, 300])
        conversion_layout.addWidget(settings_splitter)
        
        # Progress Section
        progress_group = QGroupBox("Progress")
        progress_layout = QVBoxLayout()
        self.progress_bar = QProgressBar()
        self.status_label = QLabel("Ready")
        progress_layout.addWidget(self.progress_bar)
        progress_layout.addWidget(self.status_label)
        progress_group.setLayout(progress_layout)
        conversion_layout.addWidget(progress_group)
        
        # Action Buttons
        action_buttons_layout = QHBoxLayout()
        self.convert_btn = QPushButton("Start Conversion")
        self.convert_btn.clicked.connect(self.start_conversion)
        self.convert_btn.setEnabled(False)
        stop_btn = QPushButton("Stop Conversion")
        stop_btn.clicked.connect(self.stop_conversion)
        action_buttons_layout.addWidget(self.convert_btn)
        action_buttons_layout.addWidget(stop_btn)
        conversion_layout.addLayout(action_buttons_layout)
        
        # JPG Conversion Tab
        jpg_tab = QWidget()
        jpg_layout = QVBoxLayout(jpg_tab)
        tabs.addTab(jpg_tab, "JPG Conversion")
        
        # JPG Input Section
        jpg_input_group = QGroupBox("JPG Files")
        jpg_input_layout = QVBoxLayout()
        self.jpg_list = QListWidget()
        jpg_buttons_layout = QHBoxLayout()
        load_jpg_folder_btn = QPushButton("Load JPG Folder")
        load_jpg_folder_btn.clicked.connect(self.load_jpg_folder)
        clear_jpg_btn = QPushButton("Clear List")
        clear_jpg_btn.clicked.connect(self.clear_jpg_files)
        jpg_buttons_layout.addWidget(load_jpg_folder_btn)
        jpg_buttons_layout.addWidget(clear_jpg_btn)
        jpg_input_layout.addWidget(self.jpg_list)
        jpg_input_layout.addLayout(jpg_buttons_layout)
        jpg_input_group.setLayout(jpg_input_layout)
        jpg_layout.addWidget(jpg_input_group)
        
        # JPG Format Selection
        jpg_format_group = QGroupBox("Output Formats")
        jpg_format_layout = QVBoxLayout()
        self.jpg_format_checkboxes = {}
        for fmt, description in self.jpg_formats.items():
            checkbox = QCheckBox(description)
            self.jpg_format_checkboxes[fmt] = checkbox
            jpg_format_layout.addWidget(checkbox)
        jpg_format_group.setLayout(jpg_format_layout)
        jpg_layout.addWidget(jpg_format_group)
        
        # JPG Output Directory
        jpg_output_group = QGroupBox("Output Settings")
        jpg_output_layout = QVBoxLayout()
        jpg_output_path_layout = QHBoxLayout()
        self.jpg_output_path_edit = QLineEdit(self.output_dir)
        jpg_browse_btn = QPushButton("Browse")
        jpg_browse_btn.clicked.connect(self.browse_jpg_output_dir)
        jpg_output_path_layout.addWidget(QLabel("Output Directory:"))
        jpg_output_path_layout.addWidget(self.jpg_output_path_edit)
        jpg_output_path_layout.addWidget(jpg_browse_btn)
        jpg_output_layout.addLayout(jpg_output_path_layout)
        jpg_output_group.setLayout(jpg_output_layout)
        jpg_layout.addWidget(jpg_output_group)
        
        # JPG Progress Section
        jpg_progress_group = QGroupBox("Progress")
        jpg_progress_layout = QVBoxLayout()
        self.jpg_progress_bar = QProgressBar()
        self.jpg_status_label = QLabel("Ready")
        jpg_progress_layout.addWidget(self.jpg_progress_bar)
        jpg_progress_layout.addWidget(self.jpg_status_label)
        jpg_progress_group.setLayout(jpg_progress_layout)
        jpg_layout.addWidget(jpg_progress_group)
        
        # JPG Action Buttons
        jpg_action_buttons_layout = QHBoxLayout()
        self.jpg_convert_btn = QPushButton("Start JPG Conversion")
        self.jpg_convert_btn.clicked.connect(self.start_jpg_conversion)
        jpg_stop_btn = QPushButton("Stop Conversion")
        jpg_stop_btn.clicked.connect(self.stop_jpg_conversion)
        jpg_action_buttons_layout.addWidget(self.jpg_convert_btn)
        jpg_action_buttons_layout.addWidget(jpg_stop_btn)
        jpg_layout.addLayout(jpg_action_buttons_layout)
        
        # Settings tab (placeholder for future settings)
        settings_tab = QWidget()
        settings_tab_layout = QVBoxLayout(settings_tab)
        settings_label = QLabel("Additional settings will be available here in future versions.")
        settings_label.setAlignment(Qt.AlignCenter)
        settings_tab_layout.addWidget(settings_label)
        tabs.addTab(settings_tab, "Settings")
        
        # Menu Bar
        menubar = self.menuBar()
        menubar.setStyleSheet("""
            QMenuBar {
                background-color: #2c3e50;
                color: #ecf0f1;
            }
            QMenuBar::item:selected {
                background-color: #3498db;
            }
            QMenu {
                background-color: #2c3e50;
                color: #ecf0f1;
            }
            QMenu::item:selected {
                background-color: #3498db;
            }
        """)
        
        file_menu = menubar.addMenu('File')
        load_html_action = file_menu.addAction('Load HTML File')
        load_html_action.triggered.connect(self.load_html_file)
        exit_action = file_menu.addAction('Exit')
        exit_action.triggered.connect(self.close)
        
        help_menu = menubar.addMenu('Help')
        about_action = help_menu.addAction('About')
        about_action.triggered.connect(self.show_about)
        
        # Initialize worker threads
        self.worker = None
        self.jpg_worker = None
        
    def show_about(self):
        about_dialog = AboutDialog()
        about_dialog.exec_()
        
    def preview_html(self):
        html_content = self.html_edit.toPlainText()
        if not html_content.strip():
            QMessageBox.warning(self, "Warning", "HTML content is empty!")
            return
            
        # Generate random values for preview
        rand_num = str(random.randint(10000000, 9999999999))  # 8-10 digits
        rand_alphanum = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            
        # Replace placeholders for preview
        preview_html = html_content.replace("#EMAIL#", "example@email.com")
        preview_html = preview_html.replace("#DATE#", datetime.now().strftime("%Y-%m-%d"))
        preview_html = preview_html.replace("#RAND#", rand_num)
        preview_html = preview_html.replace("#RANDI#", rand_alphanum)
            
        preview_dialog = PreviewDialog(preview_html)
        preview_dialog.exec_()
        
    def load_html_file(self):
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getOpenFileName(
            self, "Open HTML File", "", 
            "HTML Files (*.html *.htm);;All Files (*)", 
            options=options
        )
        
        if file_name:
            try:
                with open(file_name, 'r', encoding='utf-8') as file:
                    html_content = file.read()
                    self.html_edit.setPlainText(html_content)
                self.status_label.setText(f"Loaded HTML from: {file_name}")
                self.check_conversion_possible()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load file:\n{str(e)}")
    
    def load_emails_file(self):
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getOpenFileName(
            self, "Open Emails File", "", 
            "Text Files (*.txt);;CSV Files (*.csv);;All Files (*)", 
            options=options
        )
        
        if file_name:
            try:
                self.emails = []
                if file_name.endswith('.csv'):
                    with open(file_name, 'r', encoding='utf-8') as file:
                        reader = csv.reader(file)
                        for row in reader:
                            if row and row[0].strip():
                                # Validate email format
                                email = row[0].strip()
                                if re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
                                    self.emails.append(email)
                else:
                    with open(file_name, 'r', encoding='utf-8') as file:
                        for line in file:
                            email = line.strip()
                            if email and '@' in email:
                                # Validate email format
                                if re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
                                    self.emails.append(email)
                
                self.email_list.clear()
                self.email_list.addItems(self.emails)
                self.status_label.setText(f"Loaded {len(self.emails)} emails from: {file_name}")
                self.check_conversion_possible()
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load emails:\n{str(e)}")
    
    def load_jpg_folder(self):
        directory = QFileDialog.getExistingDirectory(self, "Select Folder with JPG Files")
        if directory:
            jpg_files = []
            for file in os.listdir(directory):
                if file.lower().endswith(('.jpg', '.jpeg')):
                    jpg_files.append(os.path.join(directory, file))
            
            self.jpg_list.clear()
            self.jpg_list.addItems([os.path.basename(f) for f in jpg_files])
            self.jpg_files = jpg_files
            self.jpg_status_label.setText(f"Loaded {len(jpg_files)} JPG files")
    
    def clear_emails(self):
        self.emails = []
        self.email_list.clear()
        self.check_conversion_possible()
    
    def clear_jpg_files(self):
        self.jpg_files = []
        self.jpg_list.clear()
        self.jpg_status_label.setText("Ready")
    
    def browse_output_dir(self):
        directory = QFileDialog.getExistingDirectory(self, "Select Output Directory", self.output_dir)
        if directory:
            self.output_dir = directory
            self.output_path_edit.setText(directory)
    
    def browse_jpg_output_dir(self):
        directory = QFileDialog.getExistingDirectory(self, "Select Output Directory", self.output_dir)
        if directory:
            self.jpg_output_dir = directory
            self.jpg_output_path_edit.setText(directory)
    
    def check_conversion_possible(self):
        has_html = bool(self.html_edit.toPlainText().strip())
        has_emails = len(self.emails) > 0
        has_formats = any(checkbox.isChecked() for checkbox in self.format_checkboxes.values())
        
        self.convert_btn.setEnabled(has_html and has_emails and has_formats)
    
    def start_conversion(self):
        # Get selected formats
        selected_formats = [fmt for fmt, checkbox in self.format_checkboxes.items() if checkbox.isChecked()]
        
        if not selected_formats:
            QMessageBox.warning(self, "Warning", "Please select at least one output format.")
            return
        
        # Create output directory if it doesn't exist
        output_dir = self.output_path_edit.text()
        os.makedirs(output_dir, exist_ok=True)
        
        # Disable convert button during conversion
        self.convert_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        
        # Start conversion worker
        self.worker = ConversionWorker(
            self.html_edit.toPlainText(),
            self.emails,
            output_dir,
            selected_formats
        )
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.status.connect(self.status_label.setText)
        self.worker.finished.connect(self.conversion_finished)
        self.worker.error.connect(self.conversion_error)
        self.worker.start()
    
    def start_jpg_conversion(self):
        # Get selected formats
        selected_formats = [fmt for fmt, checkbox in self.jpg_format_checkboxes.items() if checkbox.isChecked()]
        
        if not selected_formats:
            QMessageBox.warning(self, "Warning", "Please select at least one output format.")
            return
        
        if not hasattr(self, 'jpg_files') or not self.jpg_files:
            QMessageBox.warning(self, "Warning", "Please load JPG files first.")
            return
        
        # Create output directory if it doesn't exist
        output_dir = self.jpg_output_path_edit.text()
        os.makedirs(output_dir, exist_ok=True)
        
        # Disable convert button during conversion
        self.jpg_convert_btn.setEnabled(False)
        self.jpg_progress_bar.setValue(0)
        
        # Start JPG conversion worker
        self.jpg_worker = JpgConversionWorker(
            self.jpg_files,
            output_dir,
            selected_formats
        )
        self.jpg_worker.progress.connect(self.jpg_progress_bar.setValue)
        self.jpg_worker.status.connect(self.jpg_status_label.setText)
        self.jpg_worker.finished.connect(self.jpg_conversion_finished)
        self.jpg_worker.error.connect(self.jpg_conversion_error)
        self.jpg_worker.start()
    
    def stop_conversion(self):
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait()
            self.status_label.setText("Conversion stopped by user.")
            self.convert_btn.setEnabled(True)
    
    def stop_jpg_conversion(self):
        if self.jpg_worker and self.jpg_worker.isRunning():
            self.jpg_worker.stop()
            self.jpg_worker.wait()
            self.jpg_status_label.setText("Conversion stopped by user.")
            self.jpg_convert_btn.setEnabled(True)
    
    def conversion_finished(self):
        self.status_label.setText("Conversion completed successfully!")
        self.progress_bar.setValue(100)
        self.convert_btn.setEnabled(True)
        QMessageBox.information(self, "Success", "All conversions completed successfully!")
    
    def jpg_conversion_finished(self):
        self.jpg_status_label.setText("Conversion completed successfully!")
        self.jpg_progress_bar.setValue(100)
        self.jpg_convert_btn.setEnabled(True)
        QMessageBox.information(self, "Success", "All JPG conversions completed successfully!")
    
    def conversion_error(self, error_msg):
        self.status_label.setText(f"Error: {error_msg}")
        self.convert_btn.setEnabled(True)
        QMessageBox.critical(self, "Error", f"Conversion failed:\n{error_msg}")
    
    def jpg_conversion_error(self, error_msg):
        self.jpg_status_label.setText(f"Error: {error_msg}")
        self.jpg_convert_btn.setEnabled(True)
        QMessageBox.critical(self, "Error", f"JPG conversion failed:\n{error_msg}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Use Fusion style for a modern look
    
    converter = HtmlToImageConverter()
    converter.show()
    sys.exit(app.exec_())
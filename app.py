import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QTextEdit, QPushButton, 
                             QFileDialog, QMessageBox, QComboBox, QDialog)
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QColor
from PyQt5.QtWebEngineWidgets import QWebEngineView
from html2image import Html2Image
import tempfile
import webbrowser


class AboutDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("About")
        self.setGeometry(200, 200, 300, 150)
        
        layout = QVBoxLayout()
        
        info_label = QLabel("HTML to Image Converter\n\n"
                          "Owner: JAKIR HOSSAIN\n"
                          "Contact: 01307731628\n"
                          "Country: Bangladesh")
        info_label.setAlignment(Qt.AlignCenter)
        
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.close)
        
        layout.addWidget(info_label)
        layout.addWidget(close_button)
        self.setLayout(layout)


class PreviewDialog(QDialog):
    def __init__(self, html_content):
        super().__init__()
        self.setWindowTitle("HTML Preview")
        # Set larger initial size (90% of screen size)
        screen_geometry = QApplication.desktop().screenGeometry()
        width = int(screen_geometry.width() * 0.9)
        height = int(screen_geometry.height() * 0.9)
        self.setGeometry(100, 100, width, height)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)  # Reduce margins for more space
        
        # Web view takes most of the space
        self.web_view = QWebEngineView()
        self.web_view.setHtml(html_content)
        
        # Button layout at the bottom
        button_layout = QHBoxLayout()
        
        open_browser_button = QPushButton("Open in Default Browser")
        open_browser_button.clicked.connect(self.open_in_browser)
        open_browser_button.setFixedHeight(40)
        
        close_button = QPushButton("Close Preview")
        close_button.clicked.connect(self.close)
        close_button.setFixedHeight(40)
        
        button_layout.addWidget(open_browser_button)
        button_layout.addStretch()
        button_layout.addWidget(close_button)
        
        layout.addWidget(self.web_view, stretch=1)  # Web view will expand
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
    def open_in_browser(self):
        # Create a temporary HTML file
        temp_file = os.path.join(tempfile.gettempdir(), "preview.html")
        with open(temp_file, "w", encoding="utf-8") as f:
            f.write(self.web_view.page().toHtml())
        
        # Open in default browser
        webbrowser.open(f"file://{temp_file}")


class HtmlToImageConverter(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("HTML to Image Converter")
        self.setGeometry(100, 100, 800, 600)
        
        # Initialize html2image with temp dir
        self.hti = Html2Image(output_path=tempfile.gettempdir())
        
        # Supported image formats
        self.supported_formats = ['png', 'jpeg', 'webp']
        
        # Set default output directory to user's Documents folder
        self.default_output_dir = os.path.join(os.path.expanduser('~'), 'Documents', 'HTML_to_Image_Output')
        
        self.init_ui()
        
    def init_ui(self):
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        
        # Menu Bar with red About button
        menubar = self.menuBar()
        about_menu = menubar.addMenu('About')
        about_action = about_menu.addAction('Owner Info')
        about_action.triggered.connect(self.show_about)
        
        # Style the About button red
        about_menu.setStyleSheet("""
            QMenu::item:selected {
                background-color: red;
                color: white;
            }
            QMenu::item {
                color: black;
            }
        """)
        
        # HTML Input Section
        html_label = QLabel("HTML Content:")
        self.html_edit = QTextEdit()
        self.html_edit.setPlaceholderText("Enter your HTML here or load from a file...")
        
        # Output Settings Section
        settings_label = QLabel("Output Settings:")
        settings_layout = QHBoxLayout()
        
        # Image format selection
        format_label = QLabel("Image Format:")
        self.format_combo = QComboBox()
        self.format_combo.addItems(self.supported_formats)
        
        # Output filename
        filename_label = QLabel("Output Filename:")
        self.filename_edit = QTextEdit()
        self.filename_edit.setMaximumHeight(30)
        self.filename_edit.setPlaceholderText("output (without extension)")
        
        settings_layout.addWidget(format_label)
        settings_layout.addWidget(self.format_combo)
        settings_layout.addWidget(filename_label)
        settings_layout.addWidget(self.filename_edit)
        
        # Buttons Section
        buttons_layout = QHBoxLayout()
        
        # Load HTML button
        load_button = QPushButton("Load HTML File")
        load_button.clicked.connect(self.load_html_file)
        
        # Preview button (made larger)
        preview_button = QPushButton("Preview HTML")
        preview_button.clicked.connect(self.preview_html)
        preview_button.setStyleSheet("font-weight: bold;")  # Make it stand out
        
        # Convert button
        convert_button = QPushButton("Convert to Image")
        convert_button.clicked.connect(self.convert_to_image)
        
        # Save As button
        save_as_button = QPushButton("Save As...")
        save_as_button.clicked.connect(self.save_as)
        
        buttons_layout.addWidget(load_button)
        buttons_layout.addWidget(preview_button)
        buttons_layout.addWidget(convert_button)
        buttons_layout.addWidget(save_as_button)
        
        # Status label
        self.status_label = QLabel("Ready")
        self.status_label.setAlignment(Qt.AlignCenter)
        
        # Add widgets to main layout
        layout.addWidget(html_label)
        layout.addWidget(self.html_edit)
        layout.addWidget(settings_label)
        layout.addLayout(settings_layout)
        layout.addLayout(buttons_layout)
        layout.addWidget(self.status_label)
        
    def show_about(self):
        about_dialog = AboutDialog()
        about_dialog.exec_()
        
    def preview_html(self):
        html_content = self.html_edit.toPlainText()
        if not html_content.strip():
            QMessageBox.warning(self, "Warning", "HTML content is empty!")
            return
            
        preview_dialog = PreviewDialog(html_content)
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
                    
                    base_name = os.path.splitext(os.path.basename(file_name))[0]
                    self.filename_edit.setPlainText(base_name)
                    
                self.status_label.setText(f"Loaded: {file_name}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load file:\n{str(e)}")
    
    def convert_to_image(self):
        html_content = self.html_edit.toPlainText()
        if not html_content.strip():
            QMessageBox.warning(self, "Warning", "HTML content is empty!")
            return
            
        output_format = self.format_combo.currentText()
        output_name = self.filename_edit.toPlainText().strip() or "output"
        
        try:
            # Create output directory if it doesn't exist
            os.makedirs(self.default_output_dir, exist_ok=True)
            
            # Full output path
            output_filename = f"{output_name}.{output_format}"
            output_path = os.path.join(self.default_output_dir, output_filename)
            
            # Set output path and take screenshot
            self.hti.output_path = self.default_output_dir
            self.hti.screenshot(
                html_str=html_content,
                save_as=output_filename,
                size=(1920, 1080) ) # Explicit size to ensure proper rendering
            
            # Verify file was created
            if not os.path.exists(output_path):
                raise Exception(f"File not created at {output_path}. Possible permission issues.")
            
            self.status_label.setText(f"Success! Image saved as: {output_path}")
            QMessageBox.information(self, "Success", f"Image successfully saved as:\n{output_path}")
        except Exception as e:
            error_msg = f"Conversion failed:\n{str(e)}\n\n"
            error_msg += f"Tried to save to: {self.default_output_dir}\n"
            error_msg += "Please check:\n1. Directory exists and is writable\n2. Enough disk space\n3. Antivirus isn't blocking"
            QMessageBox.critical(self, "Error", error_msg)
            self.status_label.setText("Error during conversion")
    
    def save_as(self):
        html_content = self.html_edit.toPlainText()
        if not html_content.strip():
            QMessageBox.warning(self, "Warning", "HTML content is empty!")
            return
            
        output_format = self.format_combo.currentText()
        default_name = self.filename_edit.toPlainText().strip() or "output"
        
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getSaveFileName(
            self, "Save Image As", 
            os.path.join(self.default_output_dir, f"{default_name}.{output_format}"),
            f"Image Files (*.{output_format});;All Files (*)", 
            options=options
        )
        
        if file_name:
            try:
                # Ensure correct extension
                if not file_name.lower().endswith(f".{output_format}"):
                    file_name = f"{file_name}.{output_format}"
                
                # Get directory and filename
                output_dir = os.path.dirname(file_name)
                output_filename = os.path.basename(file_name)
                
                # Create directory if needed
                os.makedirs(output_dir, exist_ok=True)
                
                # Set output path and take screenshot
                self.hti.output_path = output_dir
                self.hti.screenshot(
                    html_str=html_content,
                    save_as=output_filename,
                    size=(1920, 1080))  # Explicit size to ensure proper rendering
                
                # Verify file was created
                if not os.path.exists(file_name):
                    raise Exception(f"File not created at {file_name}. Possible permission issues.")
                
                self.status_label.setText(f"Success! Image saved as: {file_name}")
                QMessageBox.information(self, "Success", f"Image successfully saved as:\n{file_name}")
            except Exception as e:
                error_msg = f"Save As failed:\n{str(e)}\n\n"
                error_msg += f"Tried to save to: {file_name}\n"
                error_msg += "Please check:\n1. Directory exists and is writable\n2. Enough disk space\n3. Antivirus isn't blocking"
                QMessageBox.critical(self, "Error", error_msg)
                self.status_label.setText("Error during Save As")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    converter = HtmlToImageConverter()
    converter.show()
    sys.exit(app.exec_())
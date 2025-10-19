import sys,shutil,os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QComboBox, QLineEdit, QPushButton, QLabel, QFrame, QFileDialog, QMessageBox
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5 import uic
from PyQt5.QtGui import QIntValidator
from utils.data_handler import load_csv,get_columns,save_csv
from utils.multi_column_sort import multi_column_sort
from utils.exceptions import UnsupportedDataTypeError
from scrapper.mal_scrapper import ScraperWorker

class FilterRow(QWidget):

    def __init__(self, columns, parent=None, show_logic=False):
        super().__init__(parent)
        self.columns = columns
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(3)
        

        if show_logic:
            self.logic_combo = QComboBox()
            self.logic_combo.addItems(['AND', 'OR', 'NOT'])
            self.logic_combo.setMaximumWidth(80)
            layout.addWidget(self.logic_combo)
        else:
            self.logic_combo = None
        
        # Main row container
        row_widget = QWidget()
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(0, 0, 0, 0)
        
        # Column selector
        self.column_combo = QComboBox()
        self.column_combo.addItems(columns)
        
        # Operator selector
        self.operator_combo = QComboBox()
        self.operator_combo.addItems([
            'contains', 'starts with', 'ends with', 'equals', 
            'not equals', '=', '>', '<', '>=', '<='
        ])
        
        # Value input
        self.value_input = QLineEdit()
        self.value_input.setPlaceholderText("Enter value...")
        
        # Remove button
        self.remove_btn = QPushButton("✖")
        self.remove_btn.setMaximumWidth(40)
        self.remove_btn.setStyleSheet("background-color: #ef476f;")
        
        row_layout.addWidget(self.column_combo, 2)
        row_layout.addWidget(self.operator_combo, 2)
        row_layout.addWidget(self.value_input, 3)
        row_layout.addWidget(self.remove_btn, 0)
        
        layout.addWidget(row_widget)
        
        # Add frame styling
        self.setStyleSheet("""
            FilterRow {
                background-color: rgba(255, 255, 255, 0.05);
                border-radius: 8px;
                padding: 8px;
            }
        """)
        
        self.setLayout(layout)
    
    def get_values(self):

        return {
            'logic': self.logic_combo.currentText() if self.logic_combo else 'AND',
            'column': self.column_combo.currentText(),
            'operator': self.operator_combo.currentText(),
            'value': self.value_input.text()
        }


class SortRow(QWidget):

    def __init__(self, columns, parent=None):
        super().__init__(parent)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Priority buttons
        btn_container = QWidget()
        btn_layout = QVBoxLayout(btn_container)
        btn_layout.setContentsMargins(0, 0, 0, 0)
        btn_layout.setSpacing(2)
        
        self.up_btn = QPushButton("▲")
        self.up_btn.setMaximumSize(25, 20)
        self.down_btn = QPushButton("▼")
        self.down_btn.setMaximumSize(25, 20)
        
        btn_layout.addWidget(self.up_btn)
        btn_layout.addWidget(self.down_btn)
        
        # Column selector
        self.column_combo = QComboBox()
        self.column_combo.addItems(columns)
        
        # Algorithm selector
        self.order_combo = QComboBox()
        self.order_combo.addItems(["ASC","DESC"])
        
        # Remove button
        self.remove_btn = QPushButton("✖")
        self.remove_btn.setMaximumWidth(40)
        self.remove_btn.setStyleSheet("background-color: #ef476f;")
        
        layout.addWidget(btn_container)
        layout.addWidget(self.column_combo, 2)
        layout.addWidget(self.order_combo, 2)
        layout.addWidget(self.remove_btn, 0)
        
        self.setStyleSheet("""
            SortRow {
                background-color: rgba(255, 255, 255, 0.05);
                border-radius: 8px;
                padding: 8px;
            }
        """)
        
        self.setLayout(layout)
    
    def get_values(self):
        """Get current sort values"""
        return {
            'column': self.column_combo.currentText(),
            'order': self.order_combo.currentText()
        }


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Load UI file
        uic.loadUi('ui/main_window.ui', self)
        
        # Data storage
        self.data = []
        self.filtered_data = []
        self.filter_rows = []
        self.sort_rows = []
        
        # Column names
        self.columns = []
        
        # Load dummy data
        self.load_data()
        
        self.setup_connections()
        self.populate_table()
        
        # Hide sidebar panels initially
        self.filterGroup.hide()
        self.sortGroup.hide()
        
        validator = QIntValidator(1,1000000)
        self.scrapStartFrom.setValidator(validator)
        self.entitiesToScrap.setValidator(validator)
        
        # Scraping variables
        self.scraping_progress = 0
        self.scraping_timer = QTimer()
        self.scraping_timer.timeout.connect(self.update_scraping_progress)
        self.btnSaveCsv.clicked.connect(self.save_csv_copy)
        self.is_paused = False
        self.entities_to_scrap = 0
        self.last_csv_path = None
        
    def load_data(self, path="data/dummy_data.csv"):

        try:
            self.data = load_csv(path)
            self.filtered_data = self.data.copy()
            self.columns = get_columns(path)
            self.clear_all_filters()
            self.clear_all_sorts()
            self.populate_table()
            print(f"Loaded {len(self.data)} entities")
        except FileNotFoundError:
            print("Error: products_data.json not found. Run dummy_data.py first!")
            self.data = []
            self.filtered_data = []
    
    def setup_connections(self):
        
        self.btnToggleFilters.clicked.connect(self.toggle_filters)
        self.btnToggleSort.clicked.connect(self.toggle_sort)
        
        # Filter buttons
        self.btnAddFilter.clicked.connect(self.add_filter_row)
        
        # Sort buttons
        self.btnAddSort.clicked.connect(self.add_sort_row)
        self.btnApplySort.clicked.connect(self.apply_sort)
        
        # Export/Import
        self.btnExport.clicked.connect(self.export_data)
        self.btnImport.clicked.connect(self.import_data)
        
        # Scraping controls
        self.btnStart.clicked.connect(self.start_scraping)
        self.btnPause.clicked.connect(self.pause_scraping)
        self.btnResume.clicked.connect(self.resume_scraping)
        self.btnStop.clicked.connect(self.stop_scraping)
        self.btnLoadUrl.clicked.connect(self.start_scraping)
        
        # Add initial filter and sort rows
        self.add_filter_row()
        self.add_sort_row()
    
    def toggle_filters(self):
        """Toggle filter panel visibility"""
        if self.btnToggleFilters.isChecked():
            self.filterGroup.show()
        else:
            self.filterGroup.hide()
    
    def toggle_sort(self):
        """Toggle sort panel visibility"""
        if self.btnToggleSort.isChecked():
            self.sortGroup.show()
        else:
            self.sortGroup.hide()
            
    def update_logic_visibility(self):
        for i, row in enumerate(self.filter_rows):
            if row.logic_combo:
                if i == 0:
                    row.logic_combo.hide()
                else:
                    row.logic_combo.show()

    def add_filter_row(self):
        """Add a new filter row"""
        show_logic = len(self.filter_rows) > 0
        filter_row = FilterRow(self.columns, show_logic=show_logic)
        filter_row.remove_btn.clicked.connect(lambda: self.remove_filter_row(filter_row))
        filter_row.value_input.textChanged.connect(self.apply_filters)
        filter_row.column_combo.currentTextChanged.connect(self.apply_filters)
        filter_row.operator_combo.currentTextChanged.connect(self.apply_filters)
        
        self.filterLayout.addWidget(filter_row)
        self.filter_rows.append(filter_row)
        
        self.update_logic_visibility()
    
    def remove_filter_row(self, filter_row):
        if filter_row in self.filter_rows:
            self.filter_rows.remove(filter_row)
            filter_row.deleteLater()
            self.update_logic_visibility()
            self.apply_filters()
            
    def clear_all_filters(self):
        for row in self.filter_rows:
            row.deleteLater()

        self.filter_rows.clear()
        self.apply_filters()

    
    def add_sort_row(self):
        """Add a new sort rule row"""
        sort_row = SortRow(self.columns)
        sort_row.remove_btn.clicked.connect(lambda: self.remove_sort_row(sort_row))
        sort_row.up_btn.clicked.connect(lambda: self.move_sort_row(sort_row, -1))
        sort_row.down_btn.clicked.connect(lambda: self.move_sort_row(sort_row, 1))
        
        self.sortLayout.addWidget(sort_row)
        self.sort_rows.append(sort_row)
    
    def remove_sort_row(self, sort_row):

        if sort_row in self.sort_rows:
            self.sort_rows.remove(sort_row)
            sort_row.deleteLater()
            
    def clear_all_sorts(self) :
        for row in self.sort_rows:
            row.deleteLater()
        self.sort_rows.clear()
    
    def move_sort_row(self, sort_row, direction):
        """Move sort row up or down to change priority"""
        if sort_row not in self.sort_rows:
            return
        
        current_index = self.sort_rows.index(sort_row)
        new_index = current_index + direction
        
        if 0 <= new_index < len(self.sort_rows):
            # Swap in list
            self.sort_rows[current_index], self.sort_rows[new_index] = \
                self.sort_rows[new_index], self.sort_rows[current_index]
            
            # Update UI

            self.sortLayout.removeWidget(sort_row)
            self.sortLayout.insertWidget(new_index, sort_row)
    
    def apply_filters(self):

        if not self.filter_rows:
            self.filtered_data = self.data.copy()
            self.populate_table()
            self.update_record_count()
            return

        results = []
        # for filter_row in (self.filter_rows):
        #     print(filter_row.get_values())
            
        for item in self.data:
            item_result = None

            for idx, filter_row in enumerate(self.filter_rows):
                values = filter_row.get_values()
                if not values['value']:
                    if idx == 0:
                        item_result = True
                    continue

                result = self.check_filter(item, values)
                logic = values['logic'].upper()

                if idx == 0:
                    item_result = result
                else:
                    if logic == "AND":
                        item_result = item_result and result
                    elif logic == "OR":
                        item_result = item_result or result
                    elif logic == "NOT":
                        item_result = item_result and (not result)

            if item_result:
                results.append(item)

        self.filtered_data = results
        self.populate_table()
        self.update_record_count()

    def check_filter(self, item, filter_values):

        column = filter_values['column']
        operator = filter_values['operator']
        value = filter_values['value'].lower()
        
        item_value = str(item[column]).lower()
        
        try:
            if operator == 'contains':
                return value in item_value
            elif operator == 'starts with':
                return item_value.startswith(value)
            elif operator == 'ends with':
                return item_value.endswith(value)
            elif operator == 'equals' or operator == '=':
                return item_value == value
            elif operator == 'not equals':
                return item_value != value
            elif operator == '>':
                return float(item_value) > float(value)
            elif operator == '<':
                return float(item_value) < float(value)
            elif operator == '>=':
                return float(item_value) >= float(value)
            elif operator == '<=':
                return float(item_value) <= float(value)
        except (ValueError, KeyError):
            return False
        
        return True
    
    def apply_sort(self):

        import time
        
        if not self.sort_rows:
            return
        
        algorithm = self.comboSortAlgos.currentText()

        # Extract all sort column+order pairs
        sort_rows = [row.get_values() for row in self.sort_rows]
        sort_rules = [(row['column'], row['order']) for row in sort_rows]
        
        
        # try:
        self.apply_filters()
        start_time = time.time()
        sorted = multi_column_sort(self.filtered_data, sort_rules, algorithm.lower())
        end_time = time.time()
        sort_time = (end_time - start_time) * 1000

        self.filtered_data = sorted
        
        self.populate_table()
        self.lblSortTime.setText(f"Sort time: {sort_time:.3f}ms")
        # except UnsupportedDataTypeError as e:
        #     QMessageBox.warning(self, "Unsupported Data Type", str(e))
        # except Exception as e:
        #     print(e.with_traceback)
        #     QMessageBox.critical(self, "Sort Error", f"Unexpected error:\n{e}")
                
    
    def populate_table(self):
        table = self.tableData
        table.setRowCount(0)
        table.clear()
        table.setColumnCount(len(self.columns))
        table.setHorizontalHeaderLabels(self.columns)
        display_data = self.filtered_data
        self.tableData.setRowCount(len(display_data))
        
        for row_idx, item in enumerate(display_data):
            for col_idx, col_name in enumerate(self.columns):
                value = str(item.get(col_name, ''))
                self.tableData.setItem(row_idx, col_idx,self.create_table_item(value))
        
        self.update_record_count()
    
    def create_table_item(self, text):

        from PyQt5.QtWidgets import QTableWidgetItem
        item = QTableWidgetItem(text)
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        return item
    
    def update_record_count(self):
        self.lblRecordCount.setText(
            f"Showing {len(self.filtered_data)} of {len(self.data)} records"
        )
    
    def export_data(self):

        if not self.filtered_data:
            print("[WARN] No data to export.")
            return

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Data As...",
            "export.csv",
            "CSV Files (*.csv)"
        )

        if not path:
            print("[INFO] Export cancelled.")
            return

        if not path.lower().endswith(".csv"):
            path += ".csv"

        if save_csv(self.filtered_data, path):
            print(f"[INFO] Exported successfully → {path}")
        
    def import_data(self):
        file_path, _ = QFileDialog.getOpenFileName(self,  "Select CSV File","","CSV Files (*.csv)")
        if file_path:
            self.load_data(file_path)
    
    # Scraping methods

    def start_scraping(self):
        url = self.txtScrapUrl.text().strip()
        if not url:
            self.txtScrapLog.append("⚠️ Please enter a URL first.")
            return
        self.btnSaveCsv.setEnabled(False)

        start = int(self.scrapStartFrom.text() or 0)
        limit = int(self.entitiesToScrap.text() or 500)

        self.txtScrapLog.append(f"🚀 Starting scrape from {url} (Start Page={start}, Limit={limit})")

        # Create and connect worker
        self.worker = ScraperWorker(start_page=start, limit=limit)
        self.worker.log.connect(lambda msg: self.txtScrapLog.append(msg))
        self.worker.progress.connect(self.update_scraping_progress)
        self.worker.finished.connect(self.scraping_done)

        self.worker.start()
        self.btnStart.setEnabled(False)
        self.btnPause.setEnabled(True)
        self.btnStop.setEnabled(True)

    def pause_scraping(self):
        if self.worker:
            self.worker.pause()
            self.txtScrapLog.append("⏸️ Paused scraping")

    def resume_scraping(self):
        if self.worker:
            self.worker.resume()
            self.txtScrapLog.append("▶️ Resumed scraping")

    def stop_scraping(self):
        if self.worker:
            self.worker.stop()
            self.txtScrapLog.append("🛑 Stop requested")

    def update_scraping_progress(self, current, total):
        progress = int(current / total * 100)
        self.progressBar.setValue(progress)
        self.lblProgressPercent.setText(f"{progress}%")
        self.lblProgressEntities.setText(f"{current*50:,} / {total*50:,} entities scraped")

    def scraping_done(self, csv_path):
        self.txtScrapLog.append("✅ Scraping completed!")
        self.btnStart.setEnabled(True)
        self.btnPause.setEnabled(False)
        self.btnStop.setEnabled(False)
        self.btnSaveCsv.setEnabled(True)
        self.last_csv_path = csv_path
        
    def save_csv_copy(self):
        if not hasattr(self, "last_csv_path") or not os.path.exists(self.last_csv_path):
            self.txtScrapLog.append("⚠️ No CSV file found to save.")
            return

        dest, _ = QFileDialog.getSaveFileName(self, "Save Scraped CSV As", "scrapped.csv", "CSV Files (*.csv)")
        if dest:
            shutil.copy(self.last_csv_path, dest)
            self.txtScrapLog.append(f"💾 File saved to: {dest}")

def main():
    app = QApplication(sys.argv)
    
    # try:
    #     with open('ui/style.qss', 'r') as f:
    #         app.setStyleSheet(f.read())
    # except FileNotFoundError:
    #     print("Warning: style.qss not found, using default styling")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
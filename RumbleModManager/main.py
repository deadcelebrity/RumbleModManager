import sys
from PySide6.QtWidgets import QApplication, QListWidget

import shutil 
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QListWidget, QPlainTextEdit, QListWidgetItem, QWidget,  QVBoxLayout, QPushButton, QFileDialog, QMessageBox, QLabel, QHBoxLayout, QMenu, QInputDialog

import json
import os
import subprocess

import hashlib
from datetime import datetime
import runpy
from PySide6.QtGui import QPixmap, QPainter, QColor, QIcon
import ctypes

HERE = Path(__file__).parent
if len(sys.argv) == 3 and sys.argv[1] == "--insert":
    import builtins, contextlib, ctypes, traceback
    def ask(prompt):
        answer = ctypes.windll.user32.MessageBoxW(None, prompt.replace("[Y/n]", ""), "Game files changed", 0x4 | 0x30 | 0x40000)
        return "y" if answer == 6 else "n"
    builtins.input = ask   
    log_path = Path(os.getenv("APPDATA")) / "RumbleModManager" / "insert_log.txt"
    sys.frozen = True
    sys.executable = str(Path(sys.argv[2]) / "app.exe")
    with open(log_path, "w", encoding="utf-8") as log, contextlib.redirect_stdout(log):
        try:
             runpy.run_path(str(HERE / "yumia_mod_insert_into_rdb.py"), run_name="__main__")
        except Exception:
            traceback.print_exc(file=log)
            sys.exit(1)
        sys.exit()
        
'''       
if len(sys.argv) == 3 and sys.argv[1] == "--insert":
    sys.frozen = True
    sys.executable = str(Path(sys.argv[2]) / "app.exe")
    runpy.run_path(str(HERE / "yumia_mod_insert_into_rdb.py"), run_name="__main__")
    sys.exit()'''
VERSION = 1.0
URL = "https://github.com/deadcelebrity/RumbleModManager"
boxes =  """background: rgba(255, 255, 255, 110); color: black; border: 2px solid #ddba67;"""
test_mods = HERE / "test_mods"
app_data = Path(os.getenv("APPDATA"))
RumbleModManager = app_data / "RumbleModManager"
RumbleModManager.mkdir(exist_ok=True)
#release = test_mods
settings_file = RumbleModManager / "settings.json"


#if settings_file.exists():
#    settings = json.loads(settings_file.read_text())
#    release = Path(settings["release"])
#names = settings.setdefault("names", {})
settings = {}
if settings_file.exists():
    settings = json.loads(settings_file.read_text())
    release = Path(settings["release"])
    name = settings.setdefault("names", {})

def save_settings():
    settings["release"] = str(release)
    settings_file.write_text(json.dumps(settings))

    
def find_mods(folder):
    names = []
    for mod in folder.glob("*.yumiamod.json"):
        name = mod.name.removesuffix(".yumiamod.json")
        fdata = folder / (name + ".fdata")
        if fdata.exists():
            names.append(name)
            print(f"{name}: has a fdata")
        else:
            print(f"{name}: missing .fdata")
    return names
#mods = find_mods(test_mods)
#print(mods)

app = QApplication(sys.argv)
app.setWindowIcon(QIcon(str(HERE / "icon.ico")))
mod_list = QListWidget()
bottom_log = QPlainTextEdit()
bottom_log.setReadOnly(True)
bottom_log.setMaximumHeight(130)
#now = datetime.now()
#stamp = now.strftime("%m/%d/%Y %I:%M:%S %p")


def choose_folder():
    global release  
    chosen = QFileDialog.getExistingDirectory(window, "Choose release folder")
    if not chosen:
        return
    release = Path(chosen)
    save_settings()
    #settings_file.write_text(json.dumps({"release": str(release)}))
    path_label.setText(str(release))
    fill_list()
    
    
def list_style():
    folder = HERE.as_posix()
    check_style = f"""QListWidget {{ {boxes} }}
    QListWidget::indicator {{ width: 25px; height: 25px; }}
    QListWidget::indicator:checked {{ image: url("{folder}/checked.png"); }}
    QListWidget::indicator:unchecked {{ image: url("{folder}/unchecked.png"); }}
    QListWidget {{ outline: 0; show-decoration-selected: 1; }}
    QListWidget::item {{ border: none; padding: 2px; }}
    QListWidget::item:hover {{ background: rgba(0, 0, 0, 10); }}
    QListWidget::item:selected {{ background: rgba(218, 215, 206, 150); color: black; }}"""
    mod_list.setStyleSheet(check_style)
list_style()    
    
def fill_list():
    mod_list.blockSignals(True)
    mod_list.clear()
    for mod in find_mods(release):
        item = QListWidgetItem(name.get(mod, mod), mod_list)
        #item = QListWidgetItem(mod, mod_list)
        item.setCheckState(Qt.Checked)
        item.setData(Qt.UserRole, mod)
    for mod in find_mods(release / "RMBL_disabled_mods"):
    #for mod in find_mods(release / RMBL_disabled_mods):
        item = QListWidgetItem(name.get(mod, mod), mod_list)
        #item = QListWidgetItem(mod, mod_list)
        item.setCheckState(Qt.Unchecked)
        item.setData(Qt.UserRole, mod)
    mod_list.blockSignals(False)
    update_stats()
    #for mod in find_mods(folder):
     #   item = QListWidgetItem(rename.get(mod, mod), mod_list)
      #  item.setData(Qt.UserRole, mod)
        
        
def mod_clicked(item):
    if item.checkState() == Qt.Checked:
        enable_mod(item.data(Qt.UserRole), release)
        state = "enabled"
    else:
        disable_mod(item.data(Qt.UserRole), release)
        state = "disabled"
        print(item.text(), "Disabled")   
    if apply_mods():
        write_log(f" {item.text()} {state}, files updated.")
    

    
    
    
def disable_mod(name, folder):
    disabled = folder / "RMBL_disabled_mods" 
    disabled.mkdir(exist_ok=True)
    for ending in [".yumiamod.json", ".fdata"]:
        filename = name + ending
        shutil.move (folder / filename, disabled / filename)
#disable_mod("0x00000001", test_mods)
#print(find_mods(test_mods))   

def enable_mod(name, folder):
    enabled = folder 
    disabled = folder / "RMBL_disabled_mods" 
    for ending in [".yumiamod.json", ".fdata"]:
        filename = name + ending
        shutil.move (disabled / filename, enabled / filename)

#enable_mod("0x00000001", test_mods)
#print(find_mods(test_mods))

#disable_mod("0x00000001", test_mods)
#print(find_mods(test_mods))

def disable_all():
    for mod in find_mods(release):
        disable_mod(mod, release)
    fill_list()
    if apply_mods():
        write_log(f"All mods disabled, original files restored.")

def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def restore_originals():
    for file in [release / "root.rdb", release / "root.rdx", release / "system.rdb", release / "system.rdx", *release.glob("*.lang")]: #[release / "root.rdb", release / "root.rdx" *release.glob("*.lang")]:
        original = release / (file.name + ".original")
        record = release / (file.name + ".sha256")
        if original.exists() and record.exists():
            if file_hash(file) == record.read_text():
                shutil.copy2(original, file)
                record.write_text(file_hash(file))

def import_mods():
    chosen = QFileDialog.getExistingDirectory(window, "Choose a folder")
    if not chosen:
        return
    source = Path(chosen)
    added = []
    for name in find_mods(source):
        if (release / (name + ".fdata")).exists() or (release / "RMBL_disabled_mods" / (name + ".fdata")).exists():
            QMessageBox.warning(window, "Not added", f"{name} already exists.")
            continue 
        for ending in [".yumiamod.json", ".fdata"]:
            filename = name + ending  
            shutil.copy2(source / filename, release / filename)
        added.append(name)
    fill_list()   
    if added and apply_mods():
        for name in added:
            write_log(f"{name} added, files updated.")

def apply_mods():
    restore_originals()
    if not find_mods(release):
        return True
    if not find_mods(release):
        restore_originals()
        return True
    command = [sys.executable]
    if not getattr(sys, "frozen", False):
        command.append(__file__)
    command += ["--insert", str(release)]
    result = subprocess.run(command)
    log_file = RumbleModManager / "insert_log.txt"
    if log_file.exists():
        for line in log_file.read_text(encoding="utf-8").splitlines():
            write_log(line)
#    for filename in ["yumia_mod_insert_into_rdb.py", "yumia_mod_lib.py"]:
#        shutil.copy2(HERE / filename, release / filename)
#     print("Running insert script in:", release)
#    result = subprocess.run([sys.executable, release / "yumia_mod_insert_into_rdb.py"]) #([sys.executable, release / "*.py"])
    print("Finished with code:", result.returncode)
    if result.returncode != 0:
        QMessageBox.warning(window, "Problem", "yumia_mod_insert_into_rdb.py failed. See the terminal.")
        return False
    return True
    
def write_log(message):
    stamp = datetime.now().strftime("%m/%d/%Y %I:%M:%S %p")
    bottom_log.appendPlainText(f"[{stamp}] {message}")
  
def update_stats():
    size = 0
    for folder in [release, release / "RMBL_disabled_mods"]:
        for name in find_mods(folder):
            for ending in [".yumiamod.json", ".fdata"]:
                size = size + (folder / (name + ending)).stat().st_size
    megabytes = size / 1024 / 1024
    count = mod_list.count()
    stats_label.setText(f'{count} mods&nbsp;&nbsp;&nbsp;&nbsp;{megabytes:.1f} MB&nbsp;&nbsp;&nbsp;&nbsp;<a href="{URL}">v{VERSION}</a>')
    
    
def show_menu(position):
    item = mod_list.itemAt(position)
    if not item:
        return
    menu = QMenu(window)
    rename = menu.addAction("Rename...")
    show = menu.addAction("Show mod in folder")
    delete = menu.addAction("Delete")
    choice = menu.exec(mod_list.viewport().mapToGlobal(position))
    if choice == rename:
        rename_mod(item)
    elif choice == show:
        show_files(item)
    elif choice == delete:
        delete_mod(item)
    #if not item:
    #    return
    #menu = QMenu(window)
        
def rename_mod(item):
    filename = item.data(Qt.UserRole)
    new, good = QInputDialog.getText(window, "Rename", "New name:", text=item.text())
    if not good:
        return
    name[filename] = new
    save_settings()
    fill_list()
    
def show_files(item):
    filename = item.data(Qt.UserRole) + ".fdata"
    if item.checkState() == Qt.Checked:
        folder = release
    else:
        folder = release / "RMBL_disabled_mods"
    subprocess.run(["explorer", "/select,", str(folder / filename)])
        
def delete_mod(item):
    filename = item.data(Qt.UserRole)
    mod_name = item.text()
    answer = QMessageBox.question(window, "Delete mod", f"Delete {item.text()}? This is permanent.")
    if answer != QMessageBox.Yes:
        return
    if item.checkState() == Qt.Checked:
        folder = release
    else:
        folder = release / "RMBL_disabled_mods"
    for ending in [".yumiamod.json", ".fdata"]:
        (folder / (filename + ending)).unlink()
    name.pop(filename, None)
    save_settings()
    fill_list()
    if apply_mods():
        write_log(f"{mod_name} deleted, files updated.")
    
''' 
window = QWidget()
page = QVBoxLayout(window)
toolbar = QHBoxLayout()
toolbar.addWidget(QLabel("Mods"))
toolbar.addStretch()
toolbar.addWidget(QPushButton(""))
page.addLayout(toolbar)



window = QWidget()
window.setWindowTitle("Rumble Mod Manager")
layout = QVBoxLayout(window)
layout.addWidget(mod_list)

button = QPushButton("Choose release folder...")
layout.addWidget(button)
button.clicked.connect(choose_folder)
button = QPushButton("Add Mod...")
layout.addWidget(button)
button.clicked.connect(import_mods)
button = QPushButton("Disable All")
layout.addWidget(button)
button.clicked.connect(disable_all)
fill_list()
'''

class BackgroundWindow(QWidget):
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(self.rect(), QPixmap(str(HERE / "bg.png")))
        painter.fillRect(self.rect(), QColor(255, 255, 255, 64))
        

window = BackgroundWindow()
window.setWindowTitle("Rumble Mod Manager")
page = QVBoxLayout(window)

top_row = QHBoxLayout()
path_label = QLabel(str(release))
choose_button = QPushButton("Choose release folder...")
choose_button.clicked.connect(choose_folder)
top_row.addWidget(path_label)
top_row.addStretch()
top_row.addWidget(choose_button)
page.addLayout(top_row)

stats_row = QHBoxLayout()
modlist_label = QLabel("Mods")
stats_label = QLabel()
stats_label.setOpenExternalLinks(True)
stats_row.addWidget(modlist_label)
stats_row.addStretch()
stats_row.addWidget(stats_label)
page.addLayout(stats_row)

page.addWidget(mod_list)



bottom_row = QHBoxLayout()
add_button = QPushButton("Add Mod...")
add_button.clicked.connect(import_mods)
disableall_button = QPushButton("Disable All")
disableall_button.clicked.connect(disable_all)
#bottom_row.addStretch()
bottom_row.addWidget(add_button)
bottom_row.addWidget(disableall_button)
bottom_row.addStretch()
page.addLayout(bottom_row)
page.addWidget(bottom_log)
bottom_log.setStyleSheet(boxes)

fill_list()
mod_list.itemChanged.connect(mod_clicked)
mod_list.setContextMenuPolicy(Qt.CustomContextMenu)
mod_list.customContextMenuRequested.connect(show_menu)
#mod_list.setStyleSheet(boxes)
#mod_list.setStyleSheet("""background: rgba(255, 255, 255, 128); color: black; border: 2px solid #ddba67;""")
window.show()
window.setFixedSize(1200, 640)
app.exec()













'''
python -m PyInstaller --onefile --windowed --name RumbleModManager --icon icon.ico --add-data "bg.png;." --add-data "icon.ico;." --add-data "checked.png;." --add-data "unchecked.png;." --add-data "yumia_mod_insert_into_rdb.py;." --hidden-import yumia_mod_lib --hidden-import glob main.py
'''

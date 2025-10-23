#step 1: import modules
from PyQt5.QtCore import * #Qtcpre install important cores in pyqt5 -> app
from PyQt5.QtWidgets import * #install elements like page, btn, label, etc
import json #we are create a notepad -> need json file
import os #we need to save the file note

#step 2: create app & elements
app = QApplication([])

# App interface
# app window parameters
notes_win = QWidget() #create a new page
notes_win.setWindowTitle('Smart Notes')
notes_win.resize(900, 600) #rescalling -> w x h
notes_win.setStyleSheet("background-color: #abc4ff")
# app window widgets / element
list_notes = QListWidget()
list_notes.setStyleSheet("background-color: #b6ccfe")
list_notes_label = QLabel('List of notes')
button_note_create = QPushButton('Create note')  # a window with field "Enter note name" appears
button_note_del = QPushButton('Delete note')
button_note_save = QPushButton('Save note')

field_tag = QLineEdit('')
field_tag.setPlaceholderText('Enter tag...')
field_text = QTextEdit()
button_tag_add = QPushButton('Add to note')
button_tag_del = QPushButton('Unpin from note')
button_tag_search = QPushButton('Search notes by tag')
list_tags = QListWidget()
list_tags_label = QLabel('List of tags')
list_tags.setStyleSheet("background-color: #b6ccfe")

# arrangement of widgets by layouts
layout_notes = QHBoxLayout()
col_1 = QVBoxLayout()
col_1.addWidget(field_text)

col_2 = QVBoxLayout()
col_2.addWidget(list_notes_label)
col_2.addWidget(list_notes)

row_1 = QHBoxLayout()
row_1.addWidget(button_note_create)
row_1.addWidget(button_note_del)

row_2 = QHBoxLayout()
row_2.addWidget(button_note_save)


col_2.addLayout(row_1)
col_2.addLayout(row_2)

col_2.addWidget(list_tags_label)
col_2.addWidget(list_tags)
col_2.addWidget(field_tag)

row_3 = QHBoxLayout()
row_3.addWidget(button_tag_add)
row_3.addWidget(button_tag_del)

row_4 = QHBoxLayout()
row_4.addWidget(button_tag_search)

col_2.addLayout(row_3)
col_2.addLayout(row_4)

layout_notes.addLayout(col_1, stretch=2)
layout_notes.addLayout(col_2, stretch=1)

#declare that the page will have this layout
notes_win.setLayout(layout_notes)


#step 3: create function for each button

# App functionality
notes = {} #directionary -> data type to store something

# Working with note text
def add_note():
    note_name, ok = QInputDialog.getText(notes_win, "Add note", "Note name: ")
    if ok and note_name != "":
        notes[note_name] = {"text": "", "tags": []}
        list_notes.addItem(note_name)
        update_tags_list()  # Update the tags list when a new note is added
        save_notes_to_json()
        save_note_to_txt(note_name, notes[note_name]["text"], notes[note_name]["tags"])

def show_note():
    if list_notes.selectedItems():
        key = list_notes.selectedItems()[0].text()
        field_text.setText(notes[key]["text"])
        update_tags_list()  # Update the tags list when a note is selected

def save_note():
    if list_notes.selectedItems():
        key = list_notes.selectedItems()[0].text()
        notes[key]["text"] = field_text.toPlainText()
        save_notes_to_json()
        save_note_to_txt(key, notes[key]["text"], notes[key]["tags"])
    else:
        print("Note to save is not selected!")

def del_note():
    if list_notes.selectedItems():
        key = list_notes.selectedItems()[0].text()
        del notes[key]
        list_notes.clear()
        list_tags.clear()
        field_text.clear()
        list_notes.addItems(notes)
        update_tags_list()  # Update the tags list when a note is deleted
        save_notes_to_json()
        delete_note_txt(key)
    else:
        print("Note to delete is not selected!")


#sampai sini -- fawwaz

# Working with note tags
def add_tag():
    if list_notes.selectedItems():
        key = list_notes.selectedItems()[0].text()
        tag = field_tag.text()
        if tag and tag not in notes[key]["tags"]:
            notes[key]["tags"].append(tag)
            update_tags_list()  # Update the tags list when a tag is added
            field_tag.clear()
            save_notes_to_json()
            save_note_to_txt(key, notes[key]["text"], notes[key]["tags"])
    else:
        print("Note to add a tag is not selected!")

def del_tag():
    if list_tags.selectedItems():
        key = list_notes.selectedItems()[0].text()
        tag = list_tags.selectedItems()[0].text()
        notes[key]["tags"].remove(tag)
        update_tags_list()  # Update the tags list when a tag is removed
        save_notes_to_json()
        save_note_to_txt(key, notes[key]["text"], notes[key]["tags"])
    else:
        print("Tag to delete is not selected!")

def search_tag():
    tag = field_tag.text()
    if button_tag_search.text() == "Search notes by tag" and tag:
        notes_filtered = {note: data for note, data in notes.items() if tag in data["tags"]}
        button_tag_search.setText("Reset search")
        list_notes.clear()
        list_notes.addItems(notes_filtered)
    elif button_tag_search.text() == "Reset search":
        field_tag.clear()
        list_notes.clear()
        list_notes.addItems(notes)
        button_tag_search.setText("Search notes by tag")
    else:
        pass

# Helper function to update the tags list
def update_tags_list():
    all_tags = set()
    for note in notes.values():
        all_tags.update(note["tags"])
    list_tags.clear()
    list_tags.addItems(all_tags)

# Save and load functions
def save_notes_to_json():
    with open("notes_data.json", "w") as file:
        json.dump(notes, file, sort_keys=True, ensure_ascii=False)

def load_notes_from_json():
    if os.path.exists("notes_data.json"):
        try:
            with open("notes_data.json", "r") as file:
                return json.load(file)
        except json.JSONDecodeError:
            # If the file is empty or invalid, return an empty dictionary
            return {}
    return {}

def save_note_to_txt(note_name, text, tags):
    filename = f"{note_name}.txt"
    with open(filename, "w", encoding='utf-8') as file:
        file.write(f"{note_name}\n")
        file.write(f"{text}\n")
        file.write(" ".join(tags))

def delete_note_txt(note_name):
    filename = f"{note_name}.txt"
    if os.path.exists(filename):
        os.remove(filename)

def load_notes_from_txt():
    notes = {}
    name = 0
    while True:
        filename = f"{name}.txt"
        if os.path.exists(filename):
            with open(filename, "r", encoding='utf-8') as file:
                lines = file.readlines()
                # Ensure the file has at least 3 lines
                if len(lines) >= 3:
                    note_name = lines[0].strip()
                    text = lines[1].strip()
                    tags = lines[2].strip().split()
                    notes[note_name] = {"text": text, "tags": tags}
                else:
                    print(f"Skipping invalid file: {filename}")
            name += 1
        else:
            break
    return notes

# App startup
# attaching event handling
button_note_create.clicked.connect(add_note)
list_notes.itemClicked.connect(show_note)
button_note_save.clicked.connect(save_note)
button_note_del.clicked.connect(del_note)
button_tag_add.clicked.connect(add_tag)
button_tag_del.clicked.connect(del_tag)
button_tag_search.clicked.connect(search_tag)

# Load notes from JSON and TXT files
notes = load_notes_from_json()
notes.update(load_notes_from_txt())
list_notes.addItems(notes)
update_tags_list()  # Initialize the tags list when the app starts

# app startup
notes_win.show()
app.exec_()
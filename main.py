import importlib.util
if importlib.util.find_spec("tkinter") is None:
	print("Install the library 'tkinter'.")
if importlib.util.find_spec("tomlkit") is None:
	print("Install the library 'tomlkit'.")

import tkinter as tk
import sys
from tkinter import ttk
from tkinter import filedialog as fd
from tkinter.scrolledtext import ScrolledText

import tomlkit
import shutil

import os
from pathlib import Path

root = tk.Tk()
root.title("Lovepotion Packager")
root.resizable(False, False)

window_width = 400
window_height = 500

# get the screen dimension
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

sections = [
	tk.Frame(root, padx=5, pady=5, relief="solid"),
	tk.Frame(root, padx=5, pady=5, relief="solid"),
	tk.Frame(root, padx=5, pady=5, relief="solid"),
	tk.Frame(root, padx=5, pady=5, relief="solid"),
	tk.Frame(root, padx=0, pady=5, relief="solid")
]
sections[0].grid(column=0, row = 0, sticky="nsew")
sections[1].grid(column=0, row = 1, sticky="nsew")
sections[2].grid(column=0, row = 2, sticky="nsew")
sections[3].grid(column=0, row = 3, sticky="nsew")
sections[4].grid(column=0, row = 4, sticky="nsew")

fields = {
	'projectpath':	{'inputValue': '', 'displayName': "Project Path"},
	'elfpath': {'inputValue': '', 'displayName': ".ELF Binary"},	
	'romfspath':	{'inputValue': '', 'displayName': "romfs Path"},
	'projectname':	{'inputValue': '', 'displayName': "Project Name"},
	'projectauthor':	{'inputValue': '', 'displayName': "Author Name"},
	'projectversion':	{'inputValue': '', 'displayName': "Project Version"},
	'description':	{'inputValue': '', 'displayName': "Description"},
	'iconpath':	{'inputValue': '', 'displayName': "Project Icon"},
}

import bundleProcess



# find the center point
center_x = int(screen_width/2 - window_width / 2)
center_y = int(screen_height/2 - window_height / 2)

# set the position of the window to the center of the screen
root.geometry(f'{window_width}x{window_height}+{center_x}+{center_y - 25}')

def setEntryText(entry, text, lock=False):
	entry.config(state="normal")
	entry.delete(0, "end")
	entry.insert(0, text)
	if lock:
		entry.config(state="readonly")

def fileSelect(bundleField, textEntryField, fileType):
	file_path = 0
	file_path = fd.askopenfilename(
		title="Select a file",
		filetypes=[(fileType+" files", fileType)]
	)

	if file_path == '':
		setEntryText(textEntryField, "(Select)", True)
	else:
		setEntryText(textEntryField, file_path, True)
	fields[bundleField]['inputValue'] = file_path

def directorySelect(bundleField, textEntryField):
	file_path = fd.askdirectory()
	
	if file_path == '':
		setEntryText(textEntryField, "(Select)", True)
	else:
		setEntryText(textEntryField, file_path, True)

	fields[bundleField]['inputValue'] = file_path

def setFieldFromTextEntry(bundleField, textEntryField):
	fields[bundleField]['inputValue'] = textEntryField.get()

def open_popup():
	popup = tk.Toplevel(root)
	popup.title("")
	popup.geometry("300x200")

	tk.Label(popup, text="The romfs folder must be obtained from the\nLovepotion GitHub page, and must correspond\nwith the version of your .ELF binary.").pack(pady=5)
	tk.Label(popup, text="Get it from:\n/platform/ctr/romfs").pack(pady=20)
	tk.Button(popup, text="Close", command=popup.destroy).pack()

	popup.transient(root)
	popup.grab_set()
	root.wait_window(popup)

# --- Fields ---

# Project Path
ttk.Label(sections[0], text="Project Directory: ").grid(column=0, row=0, sticky="w", padx = 5); 
projectSelectButton = ttk.Button(sections[0], text='..', command=lambda: directorySelect('projectpath', projectSelectEntry)); projectSelectButton.grid(column=1, row=0, sticky="w");
projectSelectEntry = ttk.Entry(sections[0], width=30, font=("Arial", 8)); projectSelectEntry.grid(column=2, row=0, padx = 5, sticky='w'); projectSelectEntry.insert(1, "(Select)"); projectSelectEntry.config(state="readonly")

# .ELF Binary
ttk.Label(sections[0], text=".ELF Binary: ").grid(column=0, row=1, sticky="w", padx = 5); 
elfSelectButton = ttk.Button(sections[0], text='..', command=lambda: fileSelect('elfpath', elfSelectEntry, "*.elf")); elfSelectButton.grid(column=1, row=1, sticky="w", pady=5); 
elfSelectEntry = ttk.Entry(sections[0], width=30, font=("Arial", 8)); elfSelectEntry.grid(column=2, row=1, padx = 5, sticky='w'); elfSelectEntry.insert(1, "(Select)"); elfSelectEntry.config(state="readonly")

# ROMFS Path
ttk.Label(sections[0], text="romfs Path: ").grid(column=0, row=3, sticky="w", padx = 5); 
romfsPathSelectButton = ttk.Button(sections[0], text='..', command=lambda: directorySelect('romfspath', romfsPathSelectEntry)); romfsPathSelectButton.grid(column=1, row=3, sticky="w"); 
romfsPathSelectEntry = ttk.Entry(sections[0], width=15, font=("Arial", 8)); romfsPathSelectEntry.grid(column=2, row=3, padx = 5, sticky='w'); romfsPathSelectEntry.insert(1, "(Select)"); romfsPathSelectEntry.config(state="readonly")

# Helper Button
ttk.Button(sections[0], text='(Help)', command=open_popup).grid(column=2, row=3, sticky="e");

#Project Name 
ttk.Label(sections[1], text="Project Name: ").grid(column = 0, row = 0, sticky="w", padx = 5); 
nameEntry = ttk.Entry(sections[1], width=15, font=("Arial", 8)); nameEntry.grid(column=1, row=0, padx = 5, sticky='w')
nameEntry.bind("<Return>", lambda _event: setFieldFromTextEntry('projectname', nameEntry))
nameEntry.bind("<FocusOut>", lambda _event: setFieldFromTextEntry('projectname', nameEntry))

#Author Name
ttk.Label(sections[1], text="Author Name: ").grid(column = 0, row = 1, sticky="w", padx = 5); 
authorEntry = ttk.Entry(sections[1], width=15, font=("Arial", 8)); authorEntry.grid(column=1, row=1, padx = 5, sticky='w')
authorEntry.bind("<Return>", lambda _event: setFieldFromTextEntry('projectauthor', authorEntry))
authorEntry.bind("<FocusOut>", lambda _event: setFieldFromTextEntry('projectauthor', authorEntry))

# Project Version
ttk.Label(sections[1], text="Project Version: ").grid(column = 0, row = 2, sticky="w", padx = 5); 
versionEntry = ttk.Entry(sections[1], width=15, font=("Arial", 8)); versionEntry.grid(column=1, row=2, padx = 5, sticky='w')
versionEntry.bind("<Return>", lambda _event: setFieldFromTextEntry('projectversion', versionEntry))
versionEntry.bind("<FocusOut>", lambda _event: setFieldFromTextEntry('projectversion', versionEntry))

# Long Description
ttk.Label(sections[1], text="Description:").grid(column = 0, row = 3, sticky="w", padx = 5); 
descriptionEntry = ttk.Entry(sections[1], width=40, font=("Arial", 8)); descriptionEntry.grid(column=1, row=3, padx = 5, sticky='w')
descriptionEntry.bind("<Return>", lambda: setFieldFromTextEntry())
descriptionEntry.bind("<Return>", lambda _event: setFieldFromTextEntry('description', descriptionEntry))
descriptionEntry.bind("<FocusOut>", lambda _event: setFieldFromTextEntry('description', descriptionEntry))

#Project Icon
ttk.Label(sections[2], text="Project Icon: ").grid(row=0, column=0, sticky="w", padx = 5); 
iconSelectButton = ttk.Button(sections[2], text='..', command=lambda: fileSelect('iconpath', iconSelectEntry, "*.png")); iconSelectButton.grid(row=0, column=1, sticky="w"); 
iconSelectEntry = ttk.Entry(sections[2], width=30, font=("Arial", 8)); iconSelectEntry.grid(column=2, row=0, padx = 5, sticky='w'); iconSelectEntry.insert(1, "(Select)"); iconSelectEntry.config(state="readonly")

toml = ""
def loadToml():
	global toml
	content = ""
	file_path = fd.askopenfilename(
			title="Select a file",
			filetypes=[("toml files", "*.toml")]
		)
	if not file_path:
		return

	with open(file_path, "r") as file:
		content = file.read()
		toml = file_path
	doc = tomlkit.parse(content)
	if doc["metadata"]["title"]:
		fields["projectname"]["inputValue"] = doc["metadata"]["title"]
		setEntryText(nameEntry, doc["metadata"]["title"])
	if doc["metadata"]["author"]:
		fields["projectauthor"]["inputValue"] = doc["metadata"]["author"]
		setEntryText(authorEntry, doc["metadata"]["author"])
	if doc["metadata"]["description"]:
		fields["description"]["inputValue"] = doc["metadata"]["description"]
		setEntryText(descriptionEntry, doc["metadata"]["description"])
	if doc["metadata"]["version"]:
		fields["projectversion"]["inputValue"] = doc["metadata"]["version"]
		setEntryText(versionEntry, doc["metadata"]["version"])
	if doc["LP_Packager_Data"]:
		if doc["LP_Packager_Data"]["projectpath"]:
			fields["projectpath"]["inputValue"] = doc["LP_Packager_Data"]["projectpath"]
			setEntryText(projectSelectEntry, doc["LP_Packager_Data"]["projectpath"], True)
		if doc["LP_Packager_Data"]["elfpath"]:
			fields["elfpath"]["inputValue"] = doc["LP_Packager_Data"]["elfpath"]
			setEntryText(elfSelectEntry, doc["LP_Packager_Data"]["elfpath"], True)
		if doc["LP_Packager_Data"]["romfspath"]:
			fields["romfspath"]["inputValue"] = doc["LP_Packager_Data"]["romfspath"]
			setEntryText(romfsPathSelectEntry, doc["LP_Packager_Data"]["romfspath"], True)


ttk.Button(sections[3], text='Load lovebrew.toml', command=loadToml).pack()
ttk.Button(sections[3], text='Bundle!', command=lambda: bundleProcess.bundleProcess(fields, toml) ).pack()

# text output
console = ScrolledText(
		sections[4],
		bg="white",
		fg="black",
		font=("Consolas", 10),
		state="disabled",
		height=10,
		width=48,
)

class ConsoleRedirector:

	def __init__(self, text_widget):
		self.text_widget = text_widget

	def write(self, string):
		self.text_widget.configure(state="normal")
		self.text_widget.insert(tk.END, string)
		self.text_widget.see(tk.END)	# Auto-scroll to the bottom
		self.text_widget.configure(state="disabled")

	def flush(self):
		pass	# Required for Python's file-like stream interface

# Redirect standard output and errors to the widget
sys.stdout = ConsoleRedirector(console)
sys.stderr = ConsoleRedirector(console)


console.pack()

def find_tool(tool):
    # 1. Search PATH
    found = shutil.which(tool)
    if found:
        return found

    # Windows executable extension
    names = [tool]
    if os.name == "nt":
        names.append(tool + ".exe")

    # 2. Search devkitPro
    devkitpro = str(Path("/devkitPro"))

    if devkitpro:
        root = Path(devkitpro)

        possible_dirs = [
            root / "tools" / "bin",
            root / "msys2" / "usr" / "bin",
        ]

        for directory in possible_dirs:
            for name in names:
                candidate = directory / name

                if candidate.is_file():
                    return str(candidate)

    # 3. Not found
    return None

smdhtool = find_tool("smdhtool")
tex3ds = find_tool("tex3ds")
tool3dsx = find_tool("3dsxtool")

if not smdhtool:
    print("'smdhtool' is missing!\nInstall it or add it to PATH!")
if not tex3ds:
    print("'tex3ds' is missing!\nInstall it or add it to PATH!")
if not tool3dsx:
    print("'3dsxtool' is missing!\nInstall it or add it to PATH!")


root.mainloop()


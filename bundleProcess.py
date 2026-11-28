from os.path import splitext
from os.path import isfile
from os.path import isdir
from os import listdir
from pathlib import Path
import subprocess
import tomlkit
from log import Log
from file import File
import argparse
import subprocess
import os

import shutil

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

def copy_directory_contents(source, destination):
	Path(destination).mkdir(parents=True, exist_ok=True)

	for item in Path(source).iterdir():
		target = Path(destination) / item.name

		if item.is_dir():
			shutil.copytree(item, target, dirs_exist_ok=True)
		else:
			shutil.copy2(item, target)

# @brief: Search recursively for png files
# @retrn: Dictionary of files with png/t3x keys
def search(path = None, file_list = None):
	if file_list is None:
		file_list = []
	
	if path is None:
		path = "game"
		
	try:
		for file in listdir(path):
			if isfile(path + "/" + file) and file[-4:] == ".png":
				no_ext_value = splitext(file)[0]
				file_list.append(File(path + "/" + no_ext_value))
			elif isdir(path + "/" + file):
				search(path + "/" + file, file_list)
		
		return file_list
	except FileNotFoundError:
		Log.append("Failed to find file listing for " + path)

# @brief: Converts the files from a search
# This outputs progress
def do_convert(file_list, arg, tex3dsPath):
	successful = True

	if file_list is None:
		return


	for i in range(len(file_list)):
		if arg["c"] == "":
			try:
				if file_list[i].convert(tex3dsPath):
				#	print("\x1b[2K\rConverting " + file_list[i].png() + " (" + str(i + 1) + " of " + str(len(file_list)) + ")", end = "", flush=True)
				
					if arg["mv"]:
						file_list[i].move()
			except subprocess.CalledProcessError:
				Log.append("Could not convert file " + file_list[i].png())
			except KeyboardInterrupt:
				Log.append("Conversion stopped.")
			except FileNotFoundError as err:
				Log.append("Could not find file " + file_list[i].png() + "\n\t(" + str(err) + ")")
		else:
			try:
				if file_list[i].clean(arg["c"]):
					print("\x1b[2K\rCleaning " + file_list[i].t3x() + " (" + str(i + 1) + " of " + str(len(file_list)) + ")", end = "", flush=True)
				else:
					successful = False
			except FileNotFoundError:
				Log.append("Could not clean file")

	if successful:
		print("Done.")

def create_love_file(game_directory):
	temp_dir = Path("temp/romfs")
	temp_dir.mkdir(parents=True, exist_ok=True)

	output_path = temp_dir / "game"

	archive = shutil.make_archive(
		str(output_path),
		"zip",
		root_dir=game_directory
	)

	Path(archive).rename(temp_dir / "game.love")

def copy_directory_contents(source, destination):
	Path(destination).mkdir(parents=True, exist_ok=True)

	for item in Path(source).iterdir():
		target = Path(destination) / item.name

		if item.is_dir():
			shutil.copytree(item, target, dirs_exist_ok=True)
		else:
			shutil.copy2(item, target)

directory = str(Path(__file__).resolve().parent)
print(str(Path(f"{directory}/temp/romfs")))


def bundleProcess(fields, tomlPath):
    tools = {
        "smdhtool": find_tool("smdhtool"),
        "3dsxtool": find_tool("3dsxtool"),
        "tex3ds": find_tool("tex3ds")
    }

    if not all(tools.values()):
        print("Dependencies are missing!")
        return

    directory = Path(__file__).resolve().parent
    outputTheToml = False

    tempDir = directory / "temp"
    romfsDir = tempDir / "romfs"
    smdhPath = tempDir / "smdh.smdh"
    outputDir = directory / "output"

    tempDir.mkdir(parents=True, exist_ok=True)
    outputDir.mkdir(parents=True, exist_ok=True)

    if not tomlPath:
        tomlPath = directory / "default.toml"
        outputTheToml = True

    with open(tomlPath, "r", encoding="utf-8") as file:
        toml = file.read()

    for key, data in fields.items():
        if data['inputValue'] == '':
            print('Field \''+data['displayName']+'\' Not Defined.')
            return

    if isfile(fields['projectpath']['inputValue']+"/main.lua"):
        print("<< Main.lua exists. >>")
    else:
        print("<< Project Directory does not contain 'main.lua'. >>")
        return

    print('<< Running image conversion. >>')
    do_convert(search(fields['projectpath']['inputValue']), {"c": '', "mv": False}, tools["tex3ds"])

    print('<< Compressing project directory. >>')
    shutil.rmtree(romfsDir, ignore_errors=True)
    romfsDir.mkdir(parents=True, exist_ok=True)
    copy_directory_contents(fields['romfspath']['inputValue'], str(romfsDir))
    create_love_file(fields['projectpath']['inputValue'])

    print('<< Bundling Project >>')
    tempRomfsPath = str(romfsDir)
    smdhPath = str(smdhPath)
    o3dsxPath = str(outputDir / f"{fields['projectname']['inputValue']}_{fields['projectversion']['inputValue']}.3dsx")

    result = subprocess.run([
        tools["smdhtool"],
        "--create",
        fields["projectname"]["inputValue"], # name
        fields["description"]["inputValue"], # long description
        fields["projectauthor"]["inputValue"], # author
        fields["iconpath"]["inputValue"], # icon
        smdhPath
        ], capture_output=True, text=True)

    if result.returncode != 0:
        print("smdhtool threw an error!")
        print(f">> {result.stderr}")
        print("<< Bundling aborted. >>")
        return

    result = subprocess.run([
        tools["3dsxtool"],
        fields["elfpath"]["inputValue"], # lovepotion.elf
        o3dsxPath, # output.3dsx
        f"--smdh={smdhPath}", # input.elf
        f"--romfs={tempRomfsPath}"
        ], capture_output=True, text=True)

    if result.returncode != 0:
        print("3dsxtool threw an error!")
        print(f">> {result.stderr}")
        print("<< Bundling aborted. >>")
        return

    print('<< Done. >>')

    print("<< Updating lovebrew.toml >>")
    finalToml = tomlkit.parse(toml)
    finalToml["metadata"]["title"] = fields["projectname"]["inputValue"]
    finalToml["metadata"]["author"] = fields["projectauthor"]["inputValue"]
    finalToml["metadata"]["description"] = fields["description"]["inputValue"]
    finalToml["metadata"]["version"] = fields["projectversion"]["inputValue"]

    # Write data for LP Packager
    lpPackagerTable = tomlkit.table()
    lpPackagerTable.add("projectpath", fields["projectpath"]["inputValue"])
    lpPackagerTable.add("elfpath", fields["elfpath"]["inputValue"])
    lpPackagerTable.add("romfspath", fields["romfspath"]["inputValue"])

    finalToml["LP_Packager_Data"] = lpPackagerTable

    finalToml = tomlkit.dumps(finalToml)

    if outputTheToml:
        Path(outputDir / "lovebrew.toml").write_text(finalToml, encoding="utf-8")
    else:
        Path(tomlPath).write_text(finalToml, encoding="utf-8")

    print("Done! Find your output 3dsx here:")
    print(o3dsxPath)

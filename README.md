This is a local packager program for Lovepotion on 3DS.
Instead of having to do the CLI yourself, or going to the Lovebrew Online Bundler, you can package your 3dsx on your local machine.

![Screenshot of the program](lp_packager_screenshot.png)

# How it works
- Obtain your lovepotion.elf from any GitHub action from [Lovepotion](https://github.com/lovebrew/lovepotion), and make sure to grab it's accompanying romfs directory (located at 'platform/ctr/romfs' in the code)
- run main.py
- Simply fill out the fields, and then select "Bundle!"
- Or, you can load a lovebrew.toml file if you already used it for the online bundler before.
- The program will then output the final .3dsx executable file, and also a lovebrew.toml file if one wasn't loaded at the start.

# Requirements
- Python
- tkinter (usually distributed with standard python installs)
- [tomlkit](https://pypi.org/project/tomlkit/)
- tex3ds, smdhtool, and 3dsxtool. These are included in an install of [devkitPro](https://devkitpro.org/wiki/Getting_Started) that is setup for 3DS development.

# Notes
- The program will try to read from C:\devkitPro\tools\bin\ on Windows if it cannot find the tools in PATH. If your devkitPro install location is somewhere else, add the programs to your PATH variable.
- I don't know Python well i'm so sorry :seething:

# Acknowledgements
- [Lovepotion / Lovebrew Team](https://lovebrew.org/)
- [devkitPro](https://devkitpro.org/)

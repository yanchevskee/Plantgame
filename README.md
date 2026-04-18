### Flora at Fray is a turn-based strategy game featuring plant-based warriors. Players take turns moving units or attacking according to unique movesets available to different units.

The game was created using PyGame.


#### Setup (Windows):

1. install Python 3.11.9 
	https://www.python.org/downloads/
2. in terminal, install pygame library
	`pip install pygame`

#### Running the game (Windows):

1. in the folder p run command:
  `python3 .\main.py`

To create an executable:

1. Download Pyinstaller
   `pip install pyinstaller`
3. Inside this folder run:
	`python -m PyInstaller main.py --onefile --noconsole`
4. Move the executable main.exe from dist directory to the current directory or run
	`move "dist\main.exe" .`
The program should now run without any .py files.
	`./main.exe`
	
Ownership & Distribution:

	I am providing the code (all .py files) open source available under Creative Commons.
	All image files / art assets are of my authorship and are reserved by me.

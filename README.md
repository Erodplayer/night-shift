## night-shift
My attempt at making my own FNAF-style game in python

## Demo
Demo Video: https://youtu.be/OokJt1W83gU

## GitHub Repository
GitHub Repo: https://github.com/Erodplayer/night-shift

## Description
Night Shift is a FNAF-style survival game made with Python and Pygame. You're a security guard who has to survive from 12 AM until 6 AM (about 90 seconds in real time) while two creatures wander through a building. You can open a camera monitor to check seven rooms and see where the creatures are, close the left and right doors to keep them out, and turn on a light to see if one is standing in a doorway. Everything you use drains power, so you have to decide what is worth using. If a creature reaches an open door, or the power runs out, the game is over. If you last until 6 AM, you win.

I built the game's mechanics first using simple colored shapes as placeholders for the rooms and creatures, so the game could be playable before any final art was added, though time caught up with me and I wasn't able to add those assets

## Files
- `src/project.py` - the whole game. It has a `main` function, an `Enemy` class with methods for moving, retreating, and resetting, and functions for starting and ending the game, updating power and enemies, drawing each screen, and handling mouse and keyboard input.
- `requirements.txt` - the library the project needs (`pygame`).
- `proposal.md` - my original project proposal.
- `README.md` - this file.

## How to Run
1. Install the library: `pip install -r requirements.txt`
2. From the repository folder, run: `python src/project.py`
3. Press ENTER on the title screen to start.

## Controls
- Click **Left Door** or **Right Door** to close or open a door.
- Click **Left Light** or **Right Light** to turn a light on or off. A light lets you see a creature standing in an open doorway.
- Click **Cameras** (or press SPACE) to open the camera monitor, then click a room name to switch cameras. Click **Close Cameras** or press SPACE to go back to the office.
- Press ENTER to start the game or to play again after winning or losing.

## How the Game Works
- Rooms are stored in a dictionary that lists which rooms each one connects to and is related to and such. Each creature waits for a timer, then randomly picks one of the connected rooms to move to.
- When a creature reaches the left or right door, it waits for its timer once more. If that door is closed it goes back down the hall, and if the door is open the player loses.
- Power drops every second. Each thing in use (closed doors, lights on, the camera monitor) makes it drop faster.
- The clock moves one hour every 15 seconds. At 6 AM the player wins.
- A game state value switches between the title screen, the game, and the win or lose screen.
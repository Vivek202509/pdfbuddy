import sys
import os

# Add your project directory to the sys.path
INTERP = os.path.join(os.environ['HOME'], 'virtualenv', 'market', '3.9', 'bin', 'python3')
if sys.executable != INTERP:
    os.execl(INTERP, INTERP, *sys.argv)

# Set up the application path
cwd = os.getcwd()
sys.path.insert(0, cwd)

# Import Flask app
from app import app as application

if __name__ == '__main__':
    application.run()

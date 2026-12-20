"""Settings for pytest: the project settings with ENV=test."""
import os

# Set before the import, because conf.settings reads it
os.environ['ENV'] = 'test'

from conf.settings import *  # noqa: E402,F401,F403

#!/usr/bin/env python3
"""Story reels: auto_publish with its own GitHub release for the fallback video links, so that the two channels never
overwrite each other's files."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pipeline import auto_publish  # noqa: E402

auto_publish.TAG = 'story-videos'

if __name__ == '__main__':
    sys.exit(auto_publish.run_shorts.main())

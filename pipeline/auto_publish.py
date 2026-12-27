#!/usr/bin/env python3
"""Auto Reels only: run_shorts with one more video link (Google Drive first; if it fails, a GitHub release asset) and
without Buffer: the workflow posts the finished video through Zernio in a later step."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pipeline import run_shorts  # noqa: E402

TAG = 'auto-videos'   # one release holds all auto videos, so it takes only one place in the release list
KEEP = 10
drive = run_shorts.host_video


def gh(*args):
    return subprocess.run(['gh'] + list(args), capture_output=True, text=True, timeout=600)


def release_link(video):
    """Public download link of the video as a release asset, '' on failure (never raises)."""
    try:
        name = 'auto-%s-%s.mp4' % (os.environ.get('GITHUB_RUN_NUMBER', '0'), os.environ.get('GITHUB_RUN_ATTEMPT', '1'))
        copy = os.path.join(os.path.dirname(os.path.abspath(video)), name)
        if os.path.exists(copy):
            os.remove(copy)
        os.link(video, copy)
        gh('release', 'create', TAG, '--title', 'Auto Reels videos', '--notes', 'Upload links for Auto Reels', '--latest=false')   # fails if it exists
        r = gh('release', 'upload', TAG, copy, '--clobber')
        if r.returncode != 0:
            run_shorts.log('GitHub release upload failed: ' + r.stderr[:200])
            return ''
        old = gh('release', 'view', TAG, '--json', 'assets', '--jq', '.assets | sort_by(.createdAt) | reverse | .[%d:][].name' % KEEP)
        for asset in old.stdout.split():
            gh('release', 'delete-asset', TAG, asset, '--yes')
        url = 'https://github.com/%s/releases/download/%s/%s' % (os.environ['GITHUB_REPOSITORY'], TAG, name)
        run_shorts.log('GitHub release link: ' + url)
        return url
    except Exception as e:  # noqa
        run_shorts.log('GitHub release upload failed: ' + str(e)[:200])
        return ''


def no_buffer(*args, **kw):
    return {'post_ids': {'not used (Zernio posts in a later step)': ''}, 'errors': [], 'warnings': []}


run_shorts.host_video = lambda video: drive(video) or release_link(video)
run_shorts.publish_to_buffer = no_buffer

if __name__ == '__main__':
    sys.exit(run_shorts.main())

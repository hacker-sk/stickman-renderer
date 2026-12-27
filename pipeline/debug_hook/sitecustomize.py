"""Python loads this at the start of every process that has this folder on PYTHONPATH (auto reels workflow): it
starts the debug recorder when DEBUG_DIR is set."""
import importlib.util
import os
import sys

if os.environ.get('DEBUG_DIR'):
    try:
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        spec = importlib.util.spec_from_file_location('auto_reels_debug', os.path.join(here, 'auto_reels_debug.py'))
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        module.start()
    except Exception as ex:  # noqa
        sys.stderr.write('[debug] recorder not started: %s\n' % ex)

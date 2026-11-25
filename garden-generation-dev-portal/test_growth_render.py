"""Check rendering failures cannot be reported as completed results."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import growth_web

class RenderJobTests(unittest.TestCase):
    def test_complete_requires_fresh_blender_run_and_all_outputs(self):
        with TemporaryDirectory() as directory:
            output = Path(directory)
            calls = []
            def execute(command, **kwargs):
                calls.append(command)
                if command[0] == 'blender':
                    for day in range(8):
                        (output / f'day-{day}.png').write_bytes(b'png')
                    (output / 'garden.blend').write_bytes(b'blend')
            with patch('growth_web.subprocess.run', side_effect=execute):
                growth_web.render_result(output, 'blender')
            self.assertEqual(json.loads((output / 'status.json').read_text())['state'], 'complete')
            self.assertEqual([command[0] for command in calls], ['node', 'blender'])
            self.assertIn(str(growth_web.TOOL / 'render_growth_scene.py'), calls[1])

    def test_missing_frames_fail_even_if_blender_exits_successfully(self):
        with TemporaryDirectory() as directory, patch('growth_web.subprocess.run'):
            output = Path(directory)
            growth_web.render_result(output, 'blender')
            self.assertEqual(json.loads((output / 'status.json').read_text())['state'], 'failed')

    def test_process_failure_exposes_failed_state(self):
        with TemporaryDirectory() as directory, patch('growth_web.subprocess.run', side_effect=OSError('unavailable')):
            output = Path(directory)
            growth_web.render_result(output, 'blender')
            self.assertEqual(json.loads((output / 'status.json').read_text())['state'], 'failed')

if __name__ == '__main__':
    unittest.main()

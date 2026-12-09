"""Render a tiny 24 fps edit and check the Short renderer keeps every planned frame."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

RENDERER = Path(__file__).resolve().parents[1] / 'scripts/render_drama_short.py'
FPS = 30


def ff(*args):
    return subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, args)], capture_output=True, text=True)


def probe(path, entries, stream):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', stream, '-count_frames',
                          '-show_entries', entries, '-of', 'default=nw=1:nk=1', str(path)],
                         capture_output=True, text=True).stdout.split()
    return [float(x) for x in out]


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'needs ffmpeg and ffprobe')
class ShortRendererTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='short render ')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def make_media(self):
        src, vo = self.root / 'source.mp4', self.root / 'vo.wav'
        # 24 fps source with audio, the case that used to lose one frame per shot.
        done = ff('-f', 'lavfi', '-i', 'testsrc2=size=320x180:rate=24:duration=40',
                  '-f', 'lavfi', '-i', 'sine=frequency=440:duration=40', '-c:v', 'libx264',
                  '-pix_fmt', 'yuv420p', '-c:a', 'aac', src)
        self.assertEqual(done.returncode, 0, done.stderr)
        done = ff('-f', 'lavfi', '-i', 'sine=frequency=220:duration=12', '-ar', 48000, vo)
        self.assertEqual(done.returncode, 0, done.stderr)
        return src, vo

    def test_single_shots_keep_exact_frames_from_a_24_fps_source(self):
        spec = importlib.util.spec_from_file_location('short_renderer', RENDERER)
        renderer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(renderer)
        src, _ = self.make_media()
        # Start/length pairs that came out one frame short before the read-ahead fix.
        cases = [(27.514, 3.9), (25.764, 1.1), (21.558, 43 / 30), (25.088, 94 / 30), (10.852, 103 / 30)]
        for i, (start, dur) in enumerate(cases):
            out = self.root / f'shot{i}.mp4'
            shot = {'src_in': start, 'duration': dur, 'x_pos': 0.5, 'keep_orig_audio': i % 2 == 0}
            renderer.render_shot(str(src), shot, str(out), 256, FPS, False, i, 'libx264')
            self.assertEqual(probe(out, 'stream=nb_read_frames', 'v:0'), [float(round(dur * FPS))], (start, dur))
            if shot['keep_orig_audio']:
                self.assertLess(abs(probe(out, 'stream=duration', 'a:0')[0] - dur), 1 / FPS + 0.01, (start, dur))

    def test_every_planned_frame_survives_hard_cuts_dissolves_and_kept_audio(self):
        src, vo = self.make_media()
        shot = lambda t, d, **kw: {'src_in': t, 'duration': d, 'x_pos': 0.5, **kw}
        manifest = {
            'source_video': str(src), 'vo_audio': str(vo), 'size': 256, 'fps': FPS,
            'default_xfade': 0.2,
            'shots': [shot(0.0, 2.0, xfade=0), shot(2.5, 2.1, xfade=0.2),
                      shot(5.0, 1.9, xfade=0), shot(7.0, 2.0, xfade=0.2, keep_orig_audio=True),
                      shot(9.5, 2.3, xfade=0.2)],
            'captions': [{'start': 0.5, 'end': 3.0, 'text': 'Test caption.'}],
        }
        (self.root / 'timeline.json').write_text(json.dumps(manifest), encoding='utf-8')
        out = self.root / 'out.mp4'
        done = subprocess.run([sys.executable, str(RENDERER), '--manifest', str(self.root / 'timeline.json'),
                               '--output', str(out), '--cpu'], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr[-1500:])
        # Worked by hand: shots are 60, 63, 57, 60 and 69 frames. A dissolve starts a joined group and
        # overlaps 6 frames (0.2 s); xfade 0 starts a new group. [60+63-6] + [57+60-6+69-6] = 291.
        self.assertEqual(probe(out, 'stream=nb_read_frames', 'v:0'), [291.0])
        self.assertLess(abs(probe(out, 'format=duration', 'v:0')[-1] - 291 / FPS), 0.1)
        report = json.loads(done.stdout[done.stdout.index('{'):done.stdout.rindex('}') + 1])
        self.assertTrue(report['timeline_ok'], report)
        self.assertEqual(report['frames_expected'], 291)


if __name__ == '__main__':
    unittest.main()

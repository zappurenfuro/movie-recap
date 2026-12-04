"""Offline installer checks; run with python -m unittest discover -s tests."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, REPO / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


installer = load('movie_recap_install', 'install.py')
runtime = load('movie_recap_runtime', 'runtime_setup.py')


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='movie-recap-test-')
        self.addCleanup(self.temporary.cleanup)
        self.project = Path(self.temporary.name) / 'project with spaces'

    def invoke(self, *args):
        return self.invoke_raw('--yes', '--publishing', 'local', *args)

    def invoke_raw(self, *args):
        with patch('sys.argv', ['install.py', '--project', str(self.project), *args]), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return installer.main()

    def test_noninteractive_requires_installation_consent(self):
        with patch('sys.stdin.isatty', return_value=False), patch.object(installer, 'setup_runtime') as setup:
            with self.assertRaises(SystemExit):
                self.invoke_raw('--publishing', 'local')
            setup.assert_not_called()
        self.assertFalse(self.project.exists())

    def test_yes_alone_does_not_authorize_publishing(self):
        with patch('sys.stdin.isatty', return_value=False), patch.object(installer, 'setup_runtime') as setup:
            with self.assertRaises(SystemExit):
                self.invoke_raw('--yes')
            setup.assert_not_called()
        self.assertFalse(self.project.exists())

    def test_declining_installation_writes_nothing(self):
        with patch('sys.stdin.isatty', return_value=True), patch('builtins.input', return_value='no'), patch.object(installer, 'setup_runtime') as setup:
            self.assertEqual(self.invoke_raw(), 1)
            setup.assert_not_called()
        self.assertFalse(self.project.exists())

    def test_interactive_choices_are_separate_and_youtube_is_pending(self):
        with patch('sys.stdin.isatty', return_value=True), patch('builtins.input', side_effect=['yes', 'yes']) as question:
            self.assertEqual(self.invoke_raw('--skill-only'), 0)
            self.assertEqual(question.call_count, 2)
        state = json.loads((self.project / '.movie-recap/setup.json').read_text())
        self.assertEqual(state, {'publishing': 'youtube_pending_signin'})
        self.assertFalse((self.project / '.movie-recap/publishing.md').exists())

    def test_existing_private_preferences_preserved_on_update(self):
        private = self.project / '.movie-recap/publishing.md'
        private.parent.mkdir(parents=True)
        private.write_text('Private approved destination', encoding='utf8')
        with patch('sys.stdin.isatty', return_value=False):
            self.assertEqual(self.invoke_raw('--yes', '--skill-only'), 0)
        self.assertEqual(private.read_text(), 'Private approved destination')
        self.assertFalse((private.parent / 'setup.json').exists())
        self.assertEqual(self.invoke_raw('--yes', '--skill-only', '--publishing', 'local'), 0)
        self.assertEqual(json.loads((private.parent / 'setup.json').read_text()), {'publishing': 'local'})
        self.assertEqual(private.read_text(), 'Private approved destination')

    def test_pending_publishing_not_saved_on_runtime_failure(self):
        with patch.object(installer, 'setup_runtime', side_effect=RuntimeError('offline')):
            self.assertEqual(self.invoke_raw('--yes', '--publishing', 'youtube'), 1)
        self.assertFalse(self.project.exists())

    def test_dry_run_does_not_download_or_write(self):
        with patch.object(installer, 'setup_runtime') as setup:
            self.assertEqual(self.invoke_raw('--dry-run'), 0)
            setup.assert_not_called()
        self.assertFalse(self.project.exists())

    def test_skill_only_idempotency_and_backed_up_update(self):
        with patch.object(installer, 'setup_runtime') as setup:
            self.assertEqual(self.invoke('--skill-only'), 0)
            self.assertEqual(self.invoke('--skill-only'), 0)
            setup.assert_not_called()
        a = self.project / '.agents/skills/movie-recap/SKILL.md'
        b = self.project / '.claude/skills/movie-recap/SKILL.md'
        self.assertEqual(a.read_bytes(), b.read_bytes())
        a.write_text('custom edit', encoding='utf8')
        with self.assertRaises(SystemExit):
            self.invoke('--skill-only')
        self.assertEqual(a.read_text(), 'custom edit')
        self.assertEqual(self.invoke('--skill-only', '--update'), 0)
        self.assertEqual(a.read_bytes(), b.read_bytes())
        self.assertEqual(next(a.parent.glob('SKILL.md.backup-*')).read_text(), 'custom edit')

    def test_failed_runtime_does_not_install_skill(self):
        with patch.object(installer, 'setup_runtime', side_effect=RuntimeError('offline')):
            self.assertEqual(self.invoke(), 1)
        self.assertFalse(self.project.exists())

    def test_helpers_installed_and_conflicts_preflighted(self):
        self.assertEqual(self.invoke('--skill-only'), 0)
        for app in ['.agents', '.claude']:
            folder = self.project / app / 'skills/movie-recap'
            self.assertEqual((folder / 'scripts/run_jobs.py').read_bytes(), (REPO / 'scripts/run_jobs.py').read_bytes())
            self.assertTrue((folder / 'references/production.md').is_file())
            for bundled in ('scripts/render_drama_short.py', 'references/drama-short-recap.md'):
                self.assertEqual((folder / bundled).read_bytes(), (REPO / bundled).read_bytes())
        helper = self.project / '.agents/skills/movie-recap/scripts/run_jobs.py'
        helper.write_text('custom helper', encoding='utf8')
        with self.assertRaises(SystemExit):
            self.invoke('--skill-only')
        self.assertEqual(helper.read_text(), 'custom helper')
        self.assertEqual(self.invoke('--skill-only', '--update'), 0)
        self.assertEqual(next(helper.parent.glob('run_jobs.py.backup-*')).read_text(), 'custom helper')

    def test_verified_runtime_is_registered_for_both_apps(self):
        value = {'status': 'ready', 'manifest_path': str(Path(self.temporary.name) / 'runtime.json')}
        with patch.object(installer, 'setup_runtime', return_value=value):
            self.assertEqual(self.invoke(), 0)
        for app in ['.agents', '.claude']:
            import json
            self.assertEqual(json.loads((self.project / app / 'skills/movie-recap/runtime.json').read_text()), value)

    def test_download_checksum_prevents_replacing_existing_file(self):
        target = Path(self.temporary.name) / 'model.onnx'
        target.write_bytes(b'existing model')
        good = b'valid model bytes'
        with patch.object(runtime.urllib.request, 'urlopen', side_effect=lambda *a, **k: io.BytesIO(b'bad')), patch.object(runtime.time, 'sleep'), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(RuntimeError):
                runtime.download_asset(target, len(good), hashlib.sha256(good).hexdigest())
        self.assertEqual(target.read_bytes(), b'existing model')

    def test_verified_download_is_reused(self):
        target = Path(self.temporary.name) / 'voices.bin'
        data = b'valid voice data'
        digest = hashlib.sha256(data).hexdigest()
        with patch.object(runtime.urllib.request, 'urlopen', side_effect=lambda *a, **k: io.BytesIO(data)) as network, contextlib.redirect_stdout(io.StringIO()):
            runtime.download_asset(target, len(data), digest)
            runtime.download_asset(target, len(data), digest)
            self.assertEqual(network.call_count, 1)
        self.assertEqual(target.read_bytes(), data)


if __name__ == '__main__':
    unittest.main()

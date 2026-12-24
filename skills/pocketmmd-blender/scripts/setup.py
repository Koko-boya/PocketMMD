#!/usr/bin/env python3
"""setup.py [--install] : checks the PC toolchain for PocketMMD (Blender edition) and prints what is missing.

  --install   also pip-installs the missing Python libraries (numpy scipy librosa soundfile pillow), official PyPI only.

Prints BLENDER=<path> when Blender is found: use that full path in the blender commands of SKILL.md."""
import sys, os, shutil, subprocess, importlib.util, glob, platform
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ok = True

def bad(msg):
    global ok; ok = False; print('MISSING', msg)

# Python libraries (sync.py)
libs = {'numpy': 'numpy', 'scipy': 'scipy', 'librosa': 'librosa', 'soundfile': 'soundfile', 'PIL': 'pillow'}
miss = [p for m, p in libs.items() if importlib.util.find_spec(m) is None]
if miss and '--install' in sys.argv:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', *miss], check=False)
    miss = [p for m, p in libs.items() if importlib.util.find_spec(m) is None]
print('python', platform.python_version(), '| libraries:', 'ok' if not miss else '')
if miss: bad('python libraries: ' + ' '.join(miss) + '  (run setup.py --install)')

# ffmpeg (sync.py decodes the song with it)
if shutil.which('ffmpeg'): print('ffmpeg:', shutil.which('ffmpeg'))
else: bad('ffmpeg. Windows: winget install Gyan.FFmpeg | macOS: brew install ffmpeg | Linux: sudo apt install ffmpeg  (then open a new terminal)')

# Blender
def blender_paths():
    if os.environ.get('BLENDER'): yield os.environ['BLENDER']
    if shutil.which('blender'): yield shutil.which('blender')
    if os.name == 'nt':
        import winreg
        for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            for base in (r'Software\Microsoft\Windows\CurrentVersion\Uninstall', r'Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall'):
                try: k = winreg.OpenKey(hive, base)
                except OSError: continue
                for i in range(winreg.QueryInfoKey(k)[0]):
                    try:
                        s = winreg.OpenKey(k, winreg.EnumKey(k, i))
                        if 'blender' in str(winreg.QueryValueEx(s, 'DisplayName')[0]).lower():
                            yield os.path.join(winreg.QueryValueEx(s, 'InstallLocation')[0], 'blender.exe')
                    except OSError: pass
        yield from sorted(glob.glob(r'C:\Program Files\Blender Foundation\Blender*\blender.exe'), reverse=True)
        yield r'C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
    elif sys.platform == 'darwin': yield '/Applications/Blender.app/Contents/MacOS/Blender'
    else: yield from ('/usr/bin/blender', '/snap/bin/blender', os.path.expanduser('~/blender/blender'))

B = next((p for p in blender_paths() if p and os.path.isfile(p)), None)
if not B:
    bad('Blender 4.2 or newer: https://www.blender.org/download/  (or set BLENDER to blender.exe)')
else:
    probe = ("import bpy,addon_utils,sys\n"
             "print('PMMD version', bpy.app.version_string)\n"
             "try:\n bpy.ops.mmd_tools.import_model.get_rna_type(); print('PMMD mmd_tools yes')\n"
             "except Exception: print('PMMD mmd_tools no')\n"
             "print('PMMD mcp', 'yes' if any(k in m.__name__ for m in addon_utils.modules() for k in ('blender_mcp','mcp_for_blender')) else 'no')\n")
    r = subprocess.run([B, '-b', '--python-expr', probe], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300)
    info = dict(l.split(' ', 2)[1:] for l in r.stdout.splitlines() if l.startswith('PMMD ') and l.count(' ') >= 2)
    print('BLENDER=' + B); print('blender version:', info.get('version', '?'))
    v = tuple(int(x) for x in info.get('version', '0.0').split('.')[:2])
    if v < (4, 2): bad('Blender 4.2 or newer (found %s)' % info.get('version'))
    if info.get('mmd_tools') != 'yes': bad(f'MMD Tools add-on. Install it with:  "{B}" -c extension install -s -e mmd_tools   (or Edit > Preferences > Get Extensions > MMD Tools)')
    else: print('MMD Tools: enabled')
    if info.get('mcp') != 'yes': bad('MCP for Blender add-on (https://github.com/ahujasid/mcp-for-blender, formerly blender-mcp). Install it with:  uvx mcp-for-blender install-addon')
    else: print('MCP for Blender add-on: installed. In Blender: 3D view > sidebar (N) > MCP for Blender > Connect to MCP server')

print('MCP server for Claude Code (once):  claude mcp add blender -- uvx mcp-for-blender   (or uvx mcp-for-blender setup; needs uv: https://docs.astral.sh/uv/)',
      '| uvx found' if shutil.which('uvx') else '| uvx NOT found')
print('RESULT', 'ready' if ok else 'fix the MISSING lines above')

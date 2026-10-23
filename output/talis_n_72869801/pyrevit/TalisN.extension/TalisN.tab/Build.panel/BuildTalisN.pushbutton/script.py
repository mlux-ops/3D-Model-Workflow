# -*- coding: utf-8 -*-
"""In-session entry point for the Talis N 72869801 bar faucet family builder (Route B).

Use when `pyrevit run` cannot start its own Revit (0xe06d7363 at startup, House of
Troy 2026-09-23). The builder path is resolved from this file's own location, so the
RFA is written to <this checkout>/output/talis_n_72869801/ whichever checkout the
extension was registered from. The builder only creates, saves and closes its own new
documents and never touches open models.
"""
import os

__title__ = 'Build\nTalis N'
__doc__ = 'Build and verify the hansgrohe Talis N bar faucet 72869801 family (output/talis_n_72869801).'

_here = os.path.dirname(os.path.abspath(__file__))
_run_dir = os.path.normpath(os.path.join(_here, '..', '..', '..', '..', '..'))
_builder = os.path.join(_run_dir, 'source', 'build_talis.py')
_scope = dict(globals())
_scope.update({'__file__': _builder, '__name__': '__main__'})
with open(_builder, 'rb') as _source:
    exec(compile(_source.read(), _builder, 'exec'), _scope)
print('Talis N build finished. RFA: ' + os.path.join(_run_dir, 'Hansgrohe_Talis_N_Bar_Faucet_72869801_Steel_Optic_R2025.rfa'))
print('Now run source/verify_talis.py for the independent verdict.')

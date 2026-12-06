# -*- coding: utf-8 -*-
# Run: abaqus cae noGUI=assemble_cae_database.py
#
# Results are NOT stored inside a .cae file. From the same CAE session, open
# c8_<T>.odb in Visualization. Use Display Group by instance LATTICE-1 to
# show the lattice alone. Use ODB Display Options > Mirror/Pattern about
# the XZ plane (y=0) to show the full symmetric part.
#
# Import the existing inputs; keep SKIN and LATTICE as separate mesh parts.
# Jobs are created for later use and are never submitted by this script.
from __future__ import print_function

import os


PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    if '__file__' in globals() else os.getcwd()
)
ROOT = os.path.join(PROJECT_ROOT, 'cycles', 'cycle8_real_lattice')  # __file__ may be undefined in CAE noGUI
TYPES = ('gyroid', 'diamond', 'iwp', 'schwarzp')
TAG = os.environ.get('C8_TAG', '')   # '_test' -> <type>_test folders, cycle8_test.cae


def main():
    assert os.path.isdir(ROOT), 'Missing cycle 8 directory: %s' % ROOT
    inputs = [(t, os.path.join(ROOT, t + TAG, 'c8_' + t + '.inp')) for t in TYPES]
    inputs = [(t, path) for t, path in inputs if os.path.isfile(path)]
    assert inputs, 'No c8_<type>.inp files found under %s' % ROOT
    # Keep import logs, journals, and any subsequent job output in the cycle folder.
    os.chdir(ROOT)
    from abaqus import mdb
    from abaqusConstants import PERCENTAGE
    import caeModules  # register CAE model/mesh/job commands in a noGUI session

    for kind, path in inputs:
        assert os.path.isfile(path), 'Missing required input file: %s' % path
        name = str('C8_' + kind + TAG)
        model = mdb.ModelFromInputFile(name=name, inputFileName=str(path))
        for part_name in ('SKIN', 'LATTICE'):
            assert part_name in model.parts, 'Missing part %s in %s' % (part_name, name)
            part = model.parts[part_name]
            assert len(part.nodes) > 0 and len(part.elements) > 0, \
                'Empty imported mesh part %s in %s' % (part_name, name)
        mdb.Job(name=str('c8_' + kind + TAG + '_cae'), model=name,
                numCpus=4, numDomains=4, memory=90, memoryUnits=PERCENTAGE)

    if 'Model-1' in mdb.models and len(mdb.models) > 1:
        del mdb.models['Model-1']
    print('Models: ' + ', '.join(str(n) for n in sorted(mdb.models.keys())))
    for name in sorted(mdb.models.keys()):
        model = mdb.models[str(name)]
        print(str(name) + ':')
        for part_name in sorted(model.parts.keys()):
            part = model.parts[str(part_name)]
            print('  %s: %d nodes, %d elements' % (str(part_name), len(part.nodes), len(part.elements)))
    path = os.path.join(ROOT, 'cycle8%s.cae' % TAG)
    mdb.saveAs(pathName=str(path))
    print('Saved ' + path)


main()

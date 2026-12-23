"""Two or three objects in one Blender run (one wait for the lock): blender/objects/run.sh jar robot"""
import sys, os, runpy, traceback
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.dirname(H)]
for n in next(a[6:] for a in sys.argv if a.startswith('names=')).split(','):
    try: runpy.run_path(f'{H}/{n}.py', run_name='__main__')
    except Exception: traceback.print_exc(); print(f'FAILED {n} rror:', flush=True)

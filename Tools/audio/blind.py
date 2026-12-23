"""Blind copies for the listener: python3 Tools/audio/blind.py <out dir> <key file> files…  (name before the first '-' = the group)"""
import json, os, random, subprocess, sys
out, key, *fs = sys.argv[1:]; os.makedirs(out, exist_ok=True); G = {}; K = {}
for f in fs: G.setdefault(os.path.basename(f).split('-')[0], []).append(f)
for g, l in G.items():
    random.shuffle(l)
    for i, f in enumerate(l):
        n = f'{g}-{chr(65 + i)}.wav'; K[n] = os.path.basename(f)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ac', '1', '-ar', '24000', '-c:a', 'pcm_s16le', f'{out}/{n}'], check=True, stdin=subprocess.DEVNULL)
json.dump(K, open(key, 'w'), indent=1); print(len(K), 'files')

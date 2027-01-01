"""Runs commands of the simulator and keeps what they say: one job for the Mac or the gaming PC in the render queue. See sim/measure.py.

    blender -b -P sim/farm_job.py -- NAME "sim council-ring -n 1000" ...      writes build/art/sim/NAME.json

The programs come along in build/mac and build/windows, because the queue's sandbox on the Mac keeps the compiler out.
"""
import json, os, pathlib, subprocess, sys, tempfile


def play(root, programs, command, threads):
    """A table with a line for every army, or what `duel` prints."""
    name, *rest = command.split()
    calm = [] if sys.platform == "win32" else ["nice", "-n", "15"]  # on the PC the queue already starts everything with low priority
    with tempfile.TemporaryDirectory(dir=root) as d:
        csv = pathlib.Path(d) / "out.csv"
        p = subprocess.run([*calm, str(programs / name), *rest, *(["--csv", str(csv)] if name != "duel" else [])], cwd=root, check=True,
                           capture_output=True, text=True, env={**os.environ, "BLOOD_THREADS": str(threads)})
        return csv.read_text() if name != "duel" else p.stdout


def main():
    name, *commands = sys.argv[sys.argv.index("--") + 1:]
    root = pathlib.Path.cwd()
    programs = root / {"darwin": "build/mac", "win32": "build/windows"}[sys.platform]
    threads = int(os.environ.get("BLOOD_THREADS") or max(os.cpu_count() // 2, 1))
    to = root / f"build/art/sim/{name}.json"
    to.parent.mkdir(parents=True)
    to.write_text(json.dumps({c: play(root, programs, c, threads) for c in commands}))
    print("DONE", name)


if __name__ == "__main__": main()

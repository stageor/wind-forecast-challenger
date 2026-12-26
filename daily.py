# robot on github runs this file every evening
import subprocess
import sys

programs = ["forecast.py"]

if __name__ == "__main__":
    for program in programs:
        print("run", program, flush=True)
        subprocess.run([sys.executable, program], check=True)

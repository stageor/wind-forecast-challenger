# robot on github runs this file every evening
import subprocess
import sys

if __name__ == "__main__":
    # when forecast fails, robot becomes red and i get email
    subprocess.run([sys.executable, "forecast.py"], check=True)

    # score and check can wait one day, so problem there must not stop forecast
    for program in ["score.py", "check.py"]:
        print(flush=True)
        answer = subprocess.run([sys.executable, program])
        if answer.returncode != 0:
            print("::warning::" + program, "has problem, forecast is safe. next evening it tries again")

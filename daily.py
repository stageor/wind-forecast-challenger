# robot on github runs this file every evening
import subprocess
import sys

if __name__ == "__main__":
    # when forecast fails, robot becomes red and i get email
    subprocess.run([sys.executable, "forecast.py"], check=True)

    # score can wait one day, so problem there must not stop forecast
    print(flush=True)
    answer = subprocess.run([sys.executable, "score.py"])
    if answer.returncode != 0:
        print("score has problem, forecast is safe. next evening it tries again")

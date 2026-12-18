"""Run the interactive study simulator."""
def main():
    try:
        from simulation.visualizer import run
    except ModuleNotFoundError as exc:
        if exc.name=="pygame":
            raise SystemExit("Chua cai Pygame. Chay: python -m pip install -r requirements.txt") from exc
        raise
    run()

if __name__=="__main__": main()

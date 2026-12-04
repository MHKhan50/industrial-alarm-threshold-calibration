import argparse,json
from pathlib import Path
from .scenarios import SCENARIOS
from .orchestrator import PlantGuardOrchestrator
from .benchmark import run_benchmark
def main():
    p=argparse.ArgumentParser(prog="plantguard"); sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("demo"); b=sub.add_parser("benchmark"); b.add_argument("--output",default="")
    a=p.parse_args()
    if a.cmd=="demo":
        s=SCENARIOS[0]; result=PlantGuardOrchestrator().run(s["equipment"],s["signals"])
    else:
        result=run_benchmark()
        if a.output:
            f=Path(a.output); f.parent.mkdir(parents=True,exist_ok=True); f.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()

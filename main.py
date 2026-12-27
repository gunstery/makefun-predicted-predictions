# entrypoint: copy bind receipt to output
import os, shutil
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "PREDICTED.json")
dst = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(dst, exist_ok=True)
shutil.copyfile(src, os.path.join(dst, "PREDICTED.json"))
print("PREDICTED.json copied")

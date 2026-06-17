## Setup on a new machine

```
git clone https://github.com/ericinawise/flatcolor3mf.git
cd flatcolor3mf
python -m venv venv

# Windows
venv\Scripts\pip install torch torchvision --index-url https://download.pytorch.org/whl/cu126
venv\Scripts\pip install -r requirements.txt

# No NVIDIA GPU / CUDA 12.6 driver available -> use CPU build instead (slower):
# venv\Scripts\pip install torch torchvision
```

Then download the SAM2 checkpoint (not in git, ~900MB):

```
mkdir checkpoints
curl -L -o checkpoints/sam2.1_hiera_large.pt https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_large.pt
```

Run the server:

```
venv\Scripts\python.exe -m uvicorn app.app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000.

Note: keep the screen unlocked / display awake while a job is processing -- pyrender opens a real OpenGL window per render job, and Windows falls back to a software GL driver (missing `ARB_pixel_format`) when the session is locked/asleep, which makes rendering fail.

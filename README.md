# mm_project — Setup & Run Instructions

This README explains how to set up a Python virtual environment, install required packages (CPU-only PyTorch and other libraries), verify the installation, and run the project.

## Prerequisites
- Ubuntu/Debian-based Linux (commands use apt). Adjust package manager for other distributions.
- Sudo access to install system packages.
- A terminal (bash, zsh).

## Quick setup (copy and paste)

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
python3 --version
pip3 --version

mkdir -p ~/mm_project
cd ~/mm_project
mkdir -p game data data/frames data/logs dataset models notebooks

python3 -m venv mmenv
source mmenv/bin/activate
pip install --upgrade pip

# Install CPU-only PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Install other libraries
pip install pygame pillow transformers datasets
```

## Verify installation

Check PyTorch is using CPU:

```bash
python3 -c "import torch; print(torch.device('cuda' if torch.cuda.is_available() else 'cpu'))"
# Expected output: cpu
```

Check pygame version:

```bash
python3 -c "import pygame; print(pygame.version.ver)"
# Expected output: e.g. 2.5.0
```

Run a pygame example to verify pygame is functional:

```bash
python3 -m pygame.examples.aliens
```

## Run the project
From the project root (~/mm_project) with the virtual environment activated:

```bash
source mmenv/bin/activate   # if not already active
python3 main.py
```

## Notes & troubleshooting
- If you see errors installing pygame, you may need additional system libraries, e.g.:
  - sudo apt install libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev libportmidi-dev libavformat-dev libavcodec-dev libswscale-dev
- If you need GPU support for PyTorch, install the appropriate CUDA-enabled wheel from https://pytorch.org instead of the CPU index URL.
- To exit the virtual environment:
  - deactivate
- If main.py is not present, ensure you have the correct project files in ~/mm_project or update the path when running.

## License / Attribution
Add license and project-specific documentation here as needed.
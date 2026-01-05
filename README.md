<!-- final command to compile in linux -->

pyinstaller --onefile --windowed \
  --name="YOLOAnnotator" \
  --add-data="venv/lib/python3.13/site-packages/PIL:PIL" \
  --hidden-import=PIL \
  --hidden-import=PIL._tkinter_finder \
  --hidden-import=PIL._imaging \
  --clean \
  anotador_local.py
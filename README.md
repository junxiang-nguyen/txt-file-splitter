Split a large .txt file into multiple smaller files (default: ~30,000 words per file).
Splits occur only at line breaks to ensure paragraphs remain intact.

Usage (Windows):
- Drag and drop the .txt file onto `chia_txt.py`, or
- Run: `python chia_txt.py "path\\to\\file.txt" [words_per_file]`
- Alternatively, simply run `python chia_txt.py` and paste the file path when prompted.

The output files will be saved in a folder named `<filename>_parts`, located next to the original file:
filename_part01.txt, filename_part02.txt, ...

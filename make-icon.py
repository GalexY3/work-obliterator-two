"""Draw the TWO mascot and optional games-folder icon. Requires Pillow to regenerate."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw

SIZES = [(n, n) for n in (16, 24, 32, 48, 64, 128, 256)]

def mascot():
    image = Image.new("RGBA", (256, 256))
    d = ImageDraw.Draw(image)
    ink = "#181821"
    d.rounded_rectangle((4, 4, 252, 252), 54, fill=ink, outline="#484456", width=4)
    d.polygon([(43,134),(65,86),(87,26),(110,79),(129,75),(145,79),(173,27),
               (194,89),(214,135),(210,184),(194,223),(166,211),(88,213),(63,224),(53,181)],
              fill="#f3f68b", outline=ink, width=5)
    for left, top, right, bottom, pupil in [(35,94,105,159,68),(151,94,221,159,185)]:
        d.ellipse((left,top,right,bottom), fill="#fffdf3", outline=ink, width=6)
        d.ellipse((pupil-8,top+23,pupil+8,top+43), fill=ink)
    d.line([(122,137),(133,148)],fill=ink,width=5)
    d.line([(133,137),(122,148)],fill=ink,width=5)
    crystal = [(130,149),(160,169),(151,209),(128,231),(101,211),(96,183)]
    d.polygon(crystal, fill="#7d70ee", outline=ink, width=4)
    d.polygon([(130,154),(156,171),(124,186),(101,182)],fill="#85e1fb")
    d.polygon([(124,186),(156,171),(147,207),(128,226)],fill="#aa69fa")
    d.polygon([(102,183),(124,186),(128,226),(105,208)],fill="#f48fca")
    for x in (94, 160):
        d.ellipse((x-17,177,x+17,205),fill="#f3f68b",outline=ink,width=5)
    return image

def games():
    image = Image.new("RGBA",(256,256))
    d = ImageDraw.Draw(image)
    d.rounded_rectangle((5,5,251,251),55,fill="#1f1b30",outline="#4b416d",width=4)
    d.rounded_rectangle((35,73,222,193),24,fill="#8063d4")
    d.rounded_rectangle((35,59,114,94),14,fill="#8063d4")
    d.rounded_rectangle((37,89,220,191),22,fill="#b09af4")
    d.rounded_rectangle((57,113,199,177),30,fill="#27243c")
    d.rounded_rectangle((84,127,99,163),4,fill="#e1fff7")
    d.rounded_rectangle((74,137,109,152),4,fill="#e1fff7")
    d.ellipse((153,133,168,148),fill="#92f5de")
    d.ellipse((171,146,186,161),fill="#ffd1ef")
    return image

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(__file__).parent)
    parser.add_argument("--games", type=Path)
    args = parser.parse_args()
    icon = mascot()
    icon.save(args.out / "icon.png")
    icon.save(args.out / "two.ico",sizes=SIZES)
    if args.games:
        games().save(args.games,sizes=SIZES)

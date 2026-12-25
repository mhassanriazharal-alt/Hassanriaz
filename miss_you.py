import os, random, shutil, sys, time
from PIL import Image, ImageOps, ImageEnhance

# ===== Yahan apni marzi se badlein =====
PHOTO = "photo.png"            # aap ki photo ka naam
MESSAGE = "Miss You \u2665"       # neeche likha jane wala message
STYLE = "01"                   # "01" = binary, ya " .:-=+*#%@" try karein
BLUE = False                   # True = neela rang (pehli video jaisa)
# =======================================

def load_image(path):
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGBA")
    black = Image.new("RGBA", img.size, (0, 0, 0, 255))
    img = Image.alpha_composite(black, img).convert("L")
    return ImageEnhance.Contrast(ImageOps.autocontrast(img)).enhance(1.2)

def make_art(img, max_w, max_h):
    # terminal ka akshar lamba hota hai, is liye height aadhi
    scale = min(max_w / img.width, max_h * 2 / img.height)
    w, h = max(1, int(img.width * scale)), max(1, int(img.height * scale / 2))
    px = img.resize((w, h)).load()
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            v = px[x, y]
            if v < 25:
                row.append((" ", 0))
            elif set(STYLE) <= {"0", "1"}:
                row.append((random.choice(STYLE), v))
            else:
                row.append((STYLE[v * (len(STYLE) - 1) // 255], v))
        rows.append(row)
    return rows

def color(v):
    r, g, b = (v // 3, v * 2 // 3, v) if BLUE else (v, v, v)
    return f"\033[38;2;{r};{g};{b}m"

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else PHOTO
    if not os.path.exists(path):
        sys.exit(f"Photo nahi mili: {path}")
    os.system("")  # Windows mein colors on karta hai
    sys.stdout.reconfigure(encoding="utf-8")
    cols, lines = shutil.get_terminal_size()
    art = make_art(load_image(path), cols - 1, lines - 3)
    width = len(art[0])
    left = (cols - width) // 2

    print("\033[2J\033[H\033[?25l", end="")
    try:
        for row in art:
            print(" " * left + "".join(color(v) + c for c, v in row))
            time.sleep(0.07)
        msg_row = len(art) + 2
        print(f"\033[{msg_row};{max(1, (cols - len(MESSAGE)) // 2)}H\033[1;38;2;255;40;110m", end="")
        for ch in MESSAGE:
            print(ch, end="", flush=True)
            time.sleep(0.12)
        print("\033[0m", end="")

        # chamakte hue hearts (sirf khali jagah par)
        empty = [(y, x) for y, row in enumerate(art) for x in range(cols - 1)
                 if not 0 <= x - left < width or row[x - left][0] == " "]
        shown = []
        while empty:
            y, x = random.choice(empty)
            sym = random.choice(["\u2665", "*", "."])
            print(f"\033[{y+1};{x+1}H\033[38;2;255;{random.randint(40,180)};150m{sym}", end="", flush=True)
            shown.append((y, x))
            if len(shown) > 40:
                oy, ox = shown.pop(0)
                print(f"\033[{oy+1};{ox+1}H ", end="")
            time.sleep(0.08)
        input()
    except KeyboardInterrupt:
        pass
    finally:
        print(f"\033[0m\033[?25h\033[{lines};1H")

if __name__ == "__main__":
    main()

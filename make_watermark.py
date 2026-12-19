from PIL import Image, ImageDraw, ImageFont

img = Image.new("L", (32, 32), 0)
draw = ImageDraw.Draw(img)
for fp in ["C:/Windows/Fonts/simhei.ttf", "C:/Windows/Fonts/msyh.ttc",
           "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"]:
    try:
        font = ImageFont.truetype(fp, 26)
        break
    except OSError:
        font = ImageFont.load_default()
draw.text((2, 0), "云", fill=255, font=font)
img.save("watermark.png")
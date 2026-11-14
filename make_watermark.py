from PIL import Image, ImageDraw, ImageFont

img = Image.new("L", (32, 32), 0)          # 黑色背景
draw = ImageDraw.Draw(img)
font = ImageFont.truetype("C:/Windows/Fonts/simhei.ttf", 28)   # 黑体，字号28
draw.text((2, 0), "云", fill=255, font=font)                   # 白色字
img.save("watermark.png")
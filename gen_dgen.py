from PIL import Image, ImageDraw, ImageFont
import sqlite3
import random

def make_dgen (im, text_up, text_down):
    layer = Image.new("RGBA", (1280, 1024), (0, 0, 0, 0))
    frame = Image.open("C:/Users/lolke/Desktop/prohui/photo_phy/frame.png")

    start_pos_pic = (118, 74)
    resized_img = im.resize((1045, 706))
    
    layer.paste(resized_img, start_pos_pic)
    layer.paste(frame, (0, 0), frame)

    add_text = ImageDraw.Draw(layer)

    up_level_font = ImageFont.truetype("times.ttf", size = 78)
    low_level_font = ImageFont.truetype("arial.ttf", size = 38)

    text_width1 = add_text.textlength(text_up, font = up_level_font)  # Ширина текста
    text_height1 = up_level_font.size  # Высота шрифта
    # Центрирование по горизонтали
    x1 = (1280 - text_width1) // 2
    y1 = (879 - text_height1)
    add_text.text((x1, y1), text_up, fill=(255, 255, 255), font=up_level_font)

    text_width2 = add_text.textlength(text_down, font = low_level_font)  # Ширина текста
    text_height2 = up_level_font.size  # Высота шрифта
    x2 = (1280 - text_width2) // 2
    y2 = (945 - text_height2 // 2)
    add_text.text((x2, y2), text_down, fill=(255, 255, 255), font=low_level_font)
    
    #layer.show()
    return layer


db_ms = sqlite3.Connection("database_chat.db")
cursor = db_ms.cursor()

cursor.execute("SELECT COUNT(*) FROM messages;")
count_of_mess = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM photos;")
count_of_photos = cursor.fetchone()[0]


num_photo = random.randint(1, count_of_photos)
cursor.execute("SELECT path FROM photos WHERE id = "+ str(num_photo) + ";")
dirty_path_img = cursor.fetchall()
clean_img_path = dirty_path_img[0][0]

img = Image.open(clean_img_path)


num_mess1 = random.randint(1, count_of_mess)
cursor.execute("SELECT text FROM messages WHERE id = "+ str(num_mess1) + ";")
text1 = cursor.fetchall()
try:
    en_text1 = text1[0][0].encode('latin1').decode('utf-8')
except UnicodeEncodeError:
     en_text1 = text1[0][0]


num_mess2 = random.randint(1, count_of_mess)
cursor.execute("SELECT text FROM messages WHERE id = "+ str(num_mess2) + ";")
text2 = cursor.fetchall()
try:
    en_text2 = text2[0][0].encode('latin1').decode('utf-8')
except UnicodeEncodeError:
     en_text2 = text2[0][0]

d_gen = make_dgen(img, en_text1, en_text2)
d_gen = d_gen.convert('RGB')
d_gen.save("output.jpg")

import os
from gtts import gTTS
from moviepy import *
from PIL import Image, ImageDraw, ImageFont
import textwrap

# Output directory
OUTPUT_DIR = "video_gen"
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# Dialogue Data
# Format: (Text, Gender/Color)
dialogue = [
    ("In my pencil case, I have ...", "girl"),
    ("I guess this is your pencil case.", "boy"),
    ("Yes, you are right.", "girl")
]

# Settings
WIDTH, HEIGHT = 1280, 720
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SIZE = 70

def create_image_clip(text, speaker_type, duration):
    # Colors
    if speaker_type == "girl":
        bg_color = (255, 182, 193) # Pink
        text_color = (0, 0, 0)
    else:
        bg_color = (173, 216, 230) # Light Blue
        text_color = (0, 0, 0)
    
    # Create Image using PIL
    img = Image.new('RGB', (WIDTH, HEIGHT), color=bg_color)
    draw = ImageDraw.Draw(img)
    
    # Font
    try:
        font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    except:
        font = ImageFont.load_default()
    
    # Wrap text
    margin = 100
    # Estimate chars per line roughly
    chars_per_line = (WIDTH - 2 * margin) // (FONT_SIZE // 2)
    lines = textwrap.wrap(text, width=25) # Hardcoded wrap for large font
    
    # Draw text centered
    # Calculate total text height
    # ascent, descent = font.getmetrics()
    # line_height = ascent + descent
    bbox = font.getbbox("Ay")
    line_height = bbox[3] - bbox[1] + 20
    
    total_height = len(lines) * line_height
    y_text = (HEIGHT - total_height) // 2
    
    for line in lines:
        # text_width = font.getlength(line)
        bbox_line = font.getbbox(line)
        text_width = bbox_line[2] - bbox_line[0]
        x_text = (WIDTH - text_width) // 2
        draw.text((x_text, y_text), line, font=font, fill=text_color)
        y_text += line_height

    # Save temp image
    temp_img_path = os.path.join(OUTPUT_DIR, f"temp_{hash(text)}.png")
    img.save(temp_img_path)
    
    # Create Clip
    clip = ImageClip(temp_img_path).with_duration(duration)
    return clip

def generate_audio(text, index):
    tts = gTTS(text=text, lang='en')
    filename = os.path.join(OUTPUT_DIR, f"audio_{index}.mp3")
    tts.save(filename)
    return filename

clips = []

print("Generating clips...")
for i, (text, speaker) in enumerate(dialogue):
    print(f"Processing line {i+1}: {text}")
    
    # Generate Audio
    audio_path = generate_audio(text, i)
    
    # Load Audio to get duration
    audio_clip = AudioFileClip(audio_path)
    duration = audio_clip.duration + 0.5 # Add padding
    
    # Create Video Clip (Image)
    video_clip = create_image_clip(text, speaker, duration)
    video_clip = video_clip.with_audio(audio_clip)
    
    clips.append(video_clip)

print("Concatenating clips...")
final_video = concatenate_videoclips(clips)

output_path = os.path.join(OUTPUT_DIR, "dialogue_video.mp4")
print(f"Writing video to {output_path}...")
# Use libx264 codec for compatibility, fps=24
final_video.write_videofile(output_path, fps=24, codec='libx264')

print("Done!")

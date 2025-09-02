import subprocess

subprocess.run([
    'ffmpeg', '-y', '-i', 'input.mp4',
    '-t', '59',
    '-vf', 'scale=400:400',
    'output.mp4'
])

#from moviepy import *
#clip = VideoFileClip("input.mp4")
#clip_gov = clip.resized(height = 600, width = 500)
#clip_gov.write_gif("test.gif")
#clip.preview(fps=300, audio=False)



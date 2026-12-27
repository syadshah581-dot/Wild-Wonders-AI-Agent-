import os
import json
import urllib.parse
import urllib.request
import subprocess
import textwrap
import time

PROJECT = "Wild Wonders AI Agent"
OUTPUT = "wildlife_video.mp4"
TOPIC = "Amazing facts about the blue whale"

def get_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "WildWondersAgent/1.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))

def get_images():
    query = urllib.parse.quote("blue whale")
    url = (
        "https://commons.wikimedia.org/w/api.php"
        "?action=query&generator=search"
        "&gsrsearch=file:" + query +
        "&gsrnamespace=6&gsrlimit=5"
        "&prop=imageinfo&iiprop=url"
        "&iiurlwidth=1280&format=json"
    )

    data = get_json(url)
    pages = data.get("query", {}).get("pages", {})
    images = []

    for page in pages.values():
        info = page.get("imageinfo", [{}])[0]
        image_url = info.get("thumburl") or info.get("url")
        if image_url:
            images.append(image_url)

    return images

def download(url, filename):
    req = urllib.request.Request(
        url, headers={"User-Agent": "WildWondersAgent/1.0"}
    )
    with urllib.request.urlopen(req, timeout=40) as r:
        with open(filename, "wb") as f:
            f.write(r.read())

def make_video():
    images = get_images()

    if not images:
        raise Exception("No suitable images found.")

    files = []

    for i, url in enumerate(images[:5]):
        name = f"image_{i}.jpg"
        download(url, name)
        files.append(name)

    script = (
        "The blue whale is the largest animal on Earth. "
        "It lives in oceans around the world. "
        "Its enormous body can reach incredible lengths. "
        "Despite its size, it mainly feeds on tiny creatures "
        "called krill. The blue whale is a remarkable wonder "
        "of the natural world. Protecting ocean life is important."
    )

    from gtts import gTTS

    speech = gTTS(text=script, lang="en")
    speech.save("narration.mp3")

    with open("slides.txt", "w", encoding="utf-8") as f:
        for name in files:
            f.write(
                "file '" + name + "'\n"
                "duration 5\n"
            )
        f.write("file '" + files[-1] + "'\n")

    subprocess.run([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", "slides.txt",
        "-i", "narration.mp3",
        "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,"
               "pad=1280:720:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-shortest",
        OUTPUT
    ], check=True)

    print("VIDEO CREATED:", OUTPUT)

if __name__ == "__main__":
    make_video()

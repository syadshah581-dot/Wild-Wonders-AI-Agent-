import os
import json
import urllib.parse
import urllib.request
import subprocess

OUTPUT = "wildlife_video.mp4"

SCRIPT = (
    "The blue whale is the largest animal on Earth. "
    "It lives in oceans around the world. "
    "Despite its enormous size, it feeds mainly on tiny "
    "sea creatures called krill. Blue whales produce "
    "powerful sounds that travel long distances underwater. "
    "These amazing animals are an important part of ocean life. "
    "Protecting the oceans helps protect blue whales."
)

HEADERS = {
    "User-Agent": "WildWondersAI/1.0 (educational video project)"
}


def get_json(url):
    request = urllib.request.Request(url, headers=HEADERS)

    with urllib.request.urlopen(request, timeout=40) as response:
        return json.loads(response.read().decode("utf-8"))


def search_images(query):
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srnamespace": "6",
        "srlimit": "15",
        "format": "json"
    }

    url = (
        "https://commons.wikimedia.org/w/api.php?"
        + urllib.parse.urlencode(params)
    )

    data = get_json(url)
    results = data.get("query", {}).get("search", [])

    titles = [item["title"] for item in results]

    if not titles:
        return []

    image_params = {
        "action": "query",
        "titles": "|".join(titles),
        "prop": "imageinfo",
        "iiprop": "url|mime",
        "iiurlwidth": "1280",
        "format": "json"
    }

    image_url = (
        "https://commons.wikimedia.org/w/api.php?"
        + urllib.parse.urlencode(image_params)
    )

    image_data = get_json(image_url)
    pages = image_data.get("query", {}).get("pages", {})

    images = []

    for page in pages.values():
        info_list = page.get("imageinfo", [])

        if not info_list:
            continue

        info = info_list[0]
        mime = info.get("mime", "")

        if not mime.startswith("image/"):
            continue

        url = info.get("thumburl") or info.get("url")

        if url:
            images.append({
                "title": page.get("title", "Unknown"),
                "url": url,
                "source": info.get("descriptionurl", "")
            })

    return images


def get_images():
    searches = [
        "blue whale",
        "Balaenoptera musculus",
        "blue whale ocean"
    ]

    for term in searches:
        print("Searching:", term)

        try:
            images = search_images(term)

            if images:
                print("Images found:", len(images))
                return images

        except Exception as error:
            print("Search problem:", error)

    raise Exception("No images found from Wikimedia Commons.")


def download_image(url, filename):
    request = urllib.request.Request(url, headers=HEADERS)

    with urllib.request.urlopen(request, timeout=60) as response:
        content = response.read()

    if len(content) < 1000:
        raise Exception("Image file is too small.")

    with open(filename, "wb") as file:
        file.write(content)


def make_video():
    print("Starting video creation")

    images = get_images()
    downloaded = []
    credits = []

    for index, item in enumerate(images[:5]):
        filename = "image_" + str(index) + ".jpg"

        try:
            download_image(item["url"], filename)
            downloaded.append(filename)

            credits.append(
                item["title"] + " | " + item["source"]
            )

            print("Downloaded:", filename)

        except Exception as error:
            print("Image download error:", error)

    if not downloaded:
        raise Exception("Could not download any images.")

    print("Creating narration")

    from gtts import gTTS

    speech = gTTS(text=SCRIPT, lang="en")
    speech.save("narration.mp3")

    with open("slides.txt", "w", encoding="utf-8") as file:
        for filename in downloaded:
            file.write("file '" + filename + "'\n")
            file.write("duration 6\n")

        file.write("file '" + downloaded[-1] + "'\n")

    with open("image_credits.txt", "w", encoding="utf-8") as file:
        file.write("\n".join(credits))

    print("Creating MP4")

    subprocess.run([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", "slides.txt",
        "-i", "narration.mp3",
        "-vf",
        "scale=1280:720:force_original_aspect_ratio=decrease,"
        "pad=1280:720:(ow-iw)/2:(oh-ih)/2,"
        "format=yuv420p",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-pix_fmt", "yuv420p",
        "-shortest",
        OUTPUT
    ], check=True)

    if not os.path.exists(OUTPUT) or os.path.getsize(OUTPUT) < 10000:
        raise Exception("Video output is missing or too small.")

    print("VIDEO CREATED SUCCESSFULLY:", OUTPUT)


if __name__ == "__main__":
    make_video()

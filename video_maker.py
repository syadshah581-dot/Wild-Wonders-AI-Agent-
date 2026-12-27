import os
import json
import urllib.parse
import urllib.request
import urllib.error
import subprocess
import time

OUTPUT = "wildlife_video.mp4"

SCRIPT = (
    "نیلی وہیل دنیا کا سب سے بڑا جانور ہے۔ "
    "یہ سمندروں میں رہتی ہے اور اس کی خوراک چھوٹی سمندری مخلوقات "
    "جنہیں کرل کہا جاتا ہے، پر مشتمل ہوتی ہے۔ "
    "نیلی وہیل کی آواز بہت طاقتور ہوتی ہے اور پانی میں دور تک سفر کرتی ہے۔ "
    "یہ حیرت انگیز جانور سمندری زندگی کا ایک اہم حصہ ہے۔ "
    "سمندروں کی حفاظت کرنا نیلی وہیل کی حفاظت کے لیے بھی ضروری ہے۔"
)

SEARCH_TERMS = [
    "blue whale underwater",
    "blue whale swimming ocean",
    "whales underwater"
]

HEADERS = {
    "User-Agent": "WildWondersAI/1.0"
}


def get_json(url):
    request = urllib.request.Request(
        url,
        headers=HEADERS
    )

    with urllib.request.urlopen(
        request,
        timeout=60
    ) as response:
        return json.loads(
            response.read().decode("utf-8")
        )


def download_file(url, filename, minimum_size=1000):
    request = urllib.request.Request(
        url,
        headers=HEADERS
    )

    with urllib.request.urlopen(
        request,
        timeout=180
    ) as response:
        content = response.read()

    if len(content) < minimum_size:
        raise Exception(
            "Downloaded file is too small: " + filename
        )

    with open(filename, "wb") as file:
        file.write(content)


def search_pixabay_videos(query):
    api_key = os.environ.get("PIXABAY_API_KEY")

    if not api_key:
        raise Exception("PIXABAY_API_KEY is missing.")

    params = {
        "key": api_key,
        "q": query,
        "video_type": "film",
        "category": "animals",
        "safesearch": "true",
        "order": "popular",
        "per_page": 8
    }

    url = (
        "https://pixabay.com/api/videos/?"
        + urllib.parse.urlencode(params)
    )

    data = get_json(url)

    videos = []

    for item in data.get("hits", []):
        streams = item.get("videos", {})

        video = (
            streams.get("medium")
            or streams.get("small")
            or streams.get("large")
        )

        if not video:
            continue

        video_url = video.get("url")

        if not video_url:
            continue

        videos.append({
            "url": video_url,
            "page": item.get("pageURL", ""),
            "user": item.get("user", "Unknown"),
            "id": item.get("id")
        })

    return videos


def get_video_results():
    all_videos = []
    used_ids = set()

    for term in SEARCH_TERMS:
        print("Searching real videos:", term)

        try:
            results = search_pixabay_videos(term)

            for video in results:
                if video["id"] not in used_ids:
                    used_ids.add(video["id"])
                    all_videos.append(video)

            if len(all_videos) >= 5:
                break

            time.sleep(2)

        except Exception as error:
            print("Pixabay search error:", error)

    if not all_videos:
        raise Exception(
            "No real wildlife videos found on Pixabay."
        )

    print("Real video results:", len(all_videos))

    return all_videos[:5]


def download_videos(videos):
    downloaded = []
    credits = []

    for index, video in enumerate(videos):
        filename = "wildlife_clip_" + str(index) + ".mp4"

        try:
            print("Downloading real video:", filename)

            download_file(
                video["url"],
                filename,
                10000
            )

            downloaded.append(filename)

            credits.append(
                "Pixabay contributor: "
                + video["user"]
                + " | "
                + video["page"]
            )

        except Exception as error:
            print("Video download failed:", error)

    if not downloaded:
        raise Exception(
            "Could not download any real video clips."
        )

    with open(
        "video_credits.txt",
        "w",
        encoding="utf-8"
    ) as file:
        file.write("\n".join(credits))

    return downloaded


def create_urdu_voice():
    api_key = os.environ.get("JSF_API_KEY", "").strip()
    voice_id = os.environ.get("JSF_VOICE_ID", "").strip()

    if not api_key:
        raise Exception("JSF_API_KEY secret is missing.")

    if not voice_id:
        raise Exception("JSF_VOICE_ID secret is missing.")

    if not api_key.startswith("jsf_"):
        raise Exception(
            "JSF API key format is incorrect. "
            "Check the JSF_API_KEY GitHub secret."
        )

    if not voice_id.startswith("jsf_"):
        raise Exception(
            "Voice ID format is incorrect. "
            "Check the JSF_VOICE_ID GitHub secret."
        )

    print("Generating narration using your cloned voice")
    print("Sending request to JSF Labs...")

    payload = {
        "text": SCRIPT,
        "voice_id": voice_id,
        "speed": 1,
        "model": "jsf_fi"
    }

    request = urllib.request.Request(
        "https://www.jsflabs.io/api/v1/text-to-speech",
        data=json.dumps(
            payload,
            ensure_ascii=False
        ).encode("utf-8"),
        headers={
            "x-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(
            request,
            timeout=180
        ) as response:
            response_text = response.read().decode("utf-8")

    except urllib.error.HTTPError as error:
        error_body = error.read().decode(
            "utf-8",
            errors="replace"
        )

        print("JSF Labs HTTP ERROR:", error.code)
        print("JSF Labs RESPONSE:", error_body)

        raise Exception(
            "JSF Labs rejected the voice request. "
            "See the RESPONSE above for the exact reason."
        )

    except urllib.error.URLError as error:
        raise Exception(
            "Could not connect to JSF Labs: "
            + str(error.reason)
        )

    try:
        result = json.loads(response_text)
    except json.JSONDecodeError:
        raise Exception(
            "JSF Labs returned invalid JSON: "
            + response_text[:1000]
        )

    print("JSF Labs response received.")

    audio_url = (
        result.get("data", {}).get("audio_url")
        or result.get("audio_url")
    )

    if not audio_url:
        print(
            "JSF Labs response:",
            json.dumps(result, ensure_ascii=False)
        )

        raise Exception(
            "JSF Labs did not provide an audio URL."
        )

    print("Downloading cloned voice audio...")

    download_file(
        audio_url,
        "narration.mp3",
        1000
    )

    print("Cloned voice downloaded successfully.")


def get_audio_duration():
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            "narration.mp3"
        ],
        capture_output=True,
        text=True,
        check=True
    )

    return float(result.stdout.strip())


def get_video_duration(clip):
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            clip
        ],
        capture_output=True,
        text=True,
        check=True
    )

    return float(result.stdout.strip())


def create_video_list(clips, audio_duration):
    playlist = []
    total_duration = 0

    clip_durations = {}

    for clip in clips:
        try:
            clip_durations[clip] = get_video_duration(clip)
        except Exception as error:
            print("Invalid video clip:", clip, error)

    valid_clips = [
        clip for clip in clips
        if clip in clip_durations
        and clip_durations[clip] > 0
    ]

    if not valid_clips:
        raise Exception(
            "No valid video clips could be processed."
        )

    while total_duration < audio_duration + 2:
        for clip in valid_clips:
            playlist.append(clip)
            total_duration += clip_durations[clip]

            if total_duration >= audio_duration + 2:
                break

        if len(playlist) > 30:
            raise Exception(
                "Not enough video footage for narration."
            )

    with open(
        "video_list.txt",
        "w",
        encoding="utf-8"
    ) as file:
        for clip in playlist:
            file.write(
                "file '" + os.path.abspath(clip) + "'\n"
            )

    print("Total footage seconds:", total_duration)


def make_video():
    print("================================")
    print("WILD WONDERS VIDEO SYSTEM")
    print("Real moving wildlife footage")
    print("================================")

    videos = get_video_results()

    clips = download_videos(videos)

    create_urdu_voice()

    audio_duration = get_audio_duration()

    print("Narration duration:", audio_duration)

    create_video_list(
        clips,
        audio_duration
    )

    print("Editing real video footage...")

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", "video_list.txt",
            "-i", "narration.mp3",
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-vf",
            "scale=1280:720:force_original_aspect_ratio=increase,"
            "crop=1280:720,"
            "fps=30,"
            "format=yuv420p",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "23",
            "-c:a", "aac",
            "-b:a", "128k",
            "-shortest",
            "-movflags", "+faststart",
            OUTPUT
        ],
        check=True
    )

    if (
        not os.path.exists(OUTPUT)
        or os.path.getsize(OUTPUT) < 10000
    ):
        raise Exception("Final video was not created.")

    print("================================")
    print("VIDEO CREATED SUCCESSFULLY")
    print(OUTPUT)
    print("================================")


if __name__ == "__main__":
    make_video()

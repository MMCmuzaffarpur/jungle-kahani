"""Saari settings yahin hain. Yahan badlo, baaki code ko haath mat lagao."""

CONFIG = {
    "channel_name": "Jungle Kahani",
    "mascot_name": "Chintu Bandar",
    "language": "Hindi",              # story ki bhasha (Devanagari mein likhi jayegi)

    # Roz in mein se random ek length chuni jayegi (minutes)
    "durations": [10, 15, 20],
    "seconds_per_scene": 45,          # ek scene ~45 sec ka (~110 Hindi words)

    # Awaaz (edge-tts, free). Hindi: hi-IN-SwaraNeural (female), hi-IN-MadhurNeural (male)
    "voices": ["hi-IN-SwaraNeural", "hi-IN-MadhurNeural"],
    "tts_rate": "-8%",                # bachchon ke liye thodi dheemi

    # Video
    "width": 1280,
    "height": 720,
    "fps": 30,
    "crf": 23,
    "preset": "veryfast",

    # Shorts / Reels
    "shorts_count": 3,                # YouTube Shorts (30-58 sec)
    "shorts_len": (30, 58),
    "reels_count": 3,                 # Instagram/Facebook Reels (60-85 sec)
    "reels_len": (60, 85),

    # Upload
    "youtube_privacy": "public",
    "made_for_kids": True,            # bachchon ka content: YouTube rule ke hisaab se True hi rakho
    "platforms": {
        "youtube": True,
        "youtube_shorts": True,
        "instagram": True,
        "facebook": True,
    },

    # Image style (Pollinations free image API)
    "image_style": (
        "3D Pixar style cute animal cartoon, soft lighting, vibrant colors, lush "
        "green jungle, children's storybook illustration, highly detailed, no text"
    ),
}

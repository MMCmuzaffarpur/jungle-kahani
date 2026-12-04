"""Saari settings yahin hain. Yahan badlo, baaki code ko haath mat lagao."""

CONFIG = {
    "channel_name": "Jungle Kahani",
    "mascot_name": "Chintu Bandar",
    "language": "Hindi",              # story ki bhasha (Devanagari mein likhi jayegi)

    # Roz in mein se random ek length chuni jayegi (minutes)
    # Jab tak YouTube channel phone se verify nahi hota, 15 min se lambi video hata di jati hai.
    "durations": [10],            # verify ke baad [10, 15, 20] kar do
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
        "instagram": False,       # Meta setup ke baad True karo
        "facebook": False,
    },

    # Image style (Pollinations free image API)
    "image_style": (
        "3D Pixar style cute animal cartoon, soft lighting, vibrant colors, lush "
        "green jungle, children's storybook illustration, highly detailed, no text"
    ),

    # ---------- Daily 10-20 sec 3D Shorts (main_short.py) ----------
    "short": {
        "shots": 3,                       # 3 shots x ~5 sec = ~15 sec
        "clip_seconds": 5.0,
        "image_size": (720, 1280),        # 9:16 first-frame image
        # Clip banane ke tareeke, is order mein try honge: fal (paid, best), hf (free, kabhi-kabhi fail), kenburns (sirf tasveer)
        "providers": ["fal", "hf", "kenburns"],
        "fal_model": "fal-ai/wan/v2.2-5b/image-to-video",
        "fal_frames": 121,                # 121 frames @ 24 fps = ~5 sec
        "fal_fps": 24,
        "hf_space": "KingNish/wan2-2-fast",
        "allow_kenburns_fallback": True,  # False karoge to AI clip na bane to upload hi nahi hoga
        "tags_extra": ["hindi kahani", "kids story", "jungle kahani", "3d cartoon", "hindi cartoon"],
        # Roz wahi kirdaar aate hain, taaki bachche unhe pehchanein (subscriber badhne mein madad karta hai)
        "characters": (
            "Chintu Bandar: cute 3D cartoon brown monkey, big round shiny eyes, cream face, small green explorer hat. "
            "Gajju Haathi: baby grey elephant, huge floppy ears, yellow scarf. "
            "Mithi Chidiya: tiny round blue bird with a red beak. "
            "Sheru Sher: friendly young lion cub with a fluffy golden mane."
        ),
    },
}

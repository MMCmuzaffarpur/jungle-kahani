# 🐒 Jungle Kahani Agent

Roz ek nayi Hindi jungle kahani (10/15/20 min) → animated video (lip-sync mascot) → thumbnail → SEO →
3 YouTube Shorts + 3 Reels → YouTube / Instagram / Facebook par auto-upload. Sab free tools, GitHub Actions par.

## Daily 2 x 3D Shorts (10-20 sec) - `shorts.yml`
Roz 12:00 PM aur 7:00 PM IST par ek-ek Short banti aur upload hoti hai: nayi mini-kahani, 9:16 AI image, **AI se chalta hua clip**, Hindi awaaz, caption, music, SEO title/description/tags.

Clip banane ke tareeke (`agent/config.py` -> `short.providers`, is order mein try hote hain):
| Tareeka | Secret | Kharcha | Note |
|---|---|---|---|
| `fal` | `FAL_KEY` (fal.ai) | Paid. Page par ek clip ~$0.15 likha tha; 2 Shorts x 3 clips = ~$0.9/din (~Rs 80). Frames badhane par price badal sakta hai, fal.ai par dekh lo | Sabse behtar aur bharosemand |
| `hf` | `HF_TOKEN` (huggingface.co) | Free | ZeroGPU quota kam hai (free account ~5 min GPU/din), isliye roz 1 Short se zyada nahi chalega; Space busy/band ho sakta hai |
| `kenburns` | - | Free | AI nahi, sirf tasveer par zoom. `allow_kenburns_fallback = False` karoge to ye band |

Secrets: `GEMINI_API_KEY`, `POLLINATIONS_API_KEY`, `YT_*` + (`FAL_KEY` aur/ya `HF_TOKEN`).
Test: Actions -> **Daily 3D Shorts** -> Run workflow (`no_upload = true`) -> Artifacts mein `short.mp4`.
Local offline test: `python main_short.py --test`.

## Pipeline (lambi video, `daily.yml`, ab sirf haath se)

| Step | Kaun karta hai | Free? |
|---|---|---|
| Kahani + SEO + analytics diagnosis | Gemini API (free tier) | ✅ |
| Hindi voice-over | edge-tts (fallback: gTTS) | ✅ |
| Scene images (Pixar-3D-style) | Pollinations (bina key), na mile to PIL jungle | ✅ |
| Animation + lip-sync | ffmpeg Ken-Burns pan + Chintu Bandar (mooh awaaz ke volume se) | ✅ |
| Background music | `assets/music/` ke mp3 ya auto-generated lori | ✅ |
| Thumbnail | PIL | ✅ |
| Shorts/Reels (9:16) | ffmpeg | ✅ |
| Upload | YouTube Data API, Meta Graph API | ✅ |
| Roz chalana | GitHub Actions cron | ✅ (public repo unlimited; private mein 2000 min/mahina) |

## Setup (ek baar, ~1 ghanta)

1. **Repo banao** (GitHub) aur ye poora folder push karo. Workflow ko chalane ke liye repo ka
   *Settings → Actions → General → Workflow permissions → Read and write* rakho.
2. **Gemini key**: https://aistudio.google.com/apikey → secret `GEMINI_API_KEY`.
   **Image key (Pollinations)**: https://enter.pollinations.ai par login karke API key banao → secret `POLLINATIONS_API_KEY`.
   (Bina key ke AI images nahi aati, sirf basic jungle drawing banti hai. Fail hone par log mein wajah likhi aati hai.)
3. **YouTube**:
   - console.cloud.google.com → naya project → *YouTube Data API v3* + *YouTube Analytics API* enable.
   - OAuth consent screen (External) + OAuth client "Desktop app" → `client_secret.json` download.
   - Apne computer par: `pip install -r requirements.txt && python scripts/get_youtube_token.py client_secret.json`
   - Secrets: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
   - ⚠️ **Zaroori:** naye/unverified API project se upload hui videos YouTube **private lock** kar deta hai.
     Fix: [API Services Audit form](https://support.google.com/youtube/contact/yt_api_form) bharo (aur OAuth app ko "Testing" se "In production" karo,
     warna refresh token 7 din mein expire hota hai). Audit pass hone tak videos private rahengi.
   - Roz ka quota 10,000 units; ek upload = 1600. Default 1 long + 3 shorts = 6400 ✅ (zyada shorts mat badhao).
4. **Instagram + Facebook Reels**:
   - Instagram *Professional (Business/Creator)* account ko Facebook Page se link karo.
   - developers.facebook.com → app → permissions: `instagram_content_publish`, `pages_manage_posts`, `pages_read_engagement`, `pages_show_list`, `business_management`.
   - Long-lived **Page access token** nikalo. Secrets: `IG_USER_ID`, `FB_PAGE_ID`, `FB_PAGE_TOKEN`.
   - Meta app "Live" mode mein hona chahiye (ya aap app ke admin/tester ho).
5. **Test**: Actions tab → *Daily Jungle Kahani* → *Run workflow* → `no_upload = true`. Artifact download karke dekho. Sab theek ho to `false`.

Local test (bina internet/keys): `python main.py --test`

## Settings
`agent/config.py` — voice, duration, shorts/reels count, kids flag, platform on/off, image style.
Apni royalty-free music `assets/music/` mein daalo (Pixabay / YouTube Audio Library).

## "View/Subscriber kyu nahi aa rahe?"
Har Ravivaar `agent/analytics.py` chalta hai: pichhle 28 din ke stats (views, avg view %, subs per video) padh kar
`reports/diagnosis.md` likhta hai aur `state/learnings.txt` update karta hai — agli kahaniyan usi se seekhti hain.

## Sach jo pehle jaan lo
- **Asli 3D + lip-sync** (SadTalker/Wav2Lip/Blender) ko GPU chahiye; GitHub free runner (2 CPU) par roz 15 min ka video nahi banega.
  Isliye yahan **Pixar-style 3D-look AI images + 2D mascot lip-sync** hai. Upgrade: Colab/Kaggle GPU par SadTalker ya Hugging Face Spaces.
- **Har scene ki image alag AI se** aati hai, kirdaar thoda badal sakte hain (prompt mein look likha hota hai par consistency perfect nahi).
- **Kids content**: `made_for_kids=True` par YouTube comments/notifications band kar deta hai aur ads limited hote hain. Sahi declaration zaroori hai, galat karne par channel par action ho sakta hai.
- **AI content**: upload mein "synthetic media" flag set hai. Roz ek hi template ka AI spam YouTube "inauthentic/mass-produced content" mein aa sakta hai (monetization reject).
  Kahaniyon mein variety rakho, kabhi-kabhi apni awaaz/edit jodo.
- **Subscribers/views ki guarantee koi code nahi deta.** Isme SEO, thumbnail, consistent upload aur weekly feedback loop hai; baaki content ki quality par hai.
- Instagram/Facebook upload code API docs ke hisaab se likha hai, par mere paas aapke tokens nahi the, isliye live test nahi hua. Pehle ek reel par try karo.

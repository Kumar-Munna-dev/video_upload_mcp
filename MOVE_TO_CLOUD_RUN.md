# 🚚 Render se Google Cloud Run par shift karna (step by step)

> ✅ **Shift ho gaya (23 Nov 2026).** Step 1-5, 7, 8 ho chuke: service public (sirf API key se), Instagram cover on,
> `render_client.py` + teeno skills + `CLAUDE.md` Cloud Run par, test pass, Render suspended.
> 🟡 Bacha: **Step 6** (claude.ai connector mein naya address `connector_url.txt` se).

Is guide ke baad aapka **ek hi server** hoga: Google Cloud Run.
Render band ho jaayega. Har step ke baad ✅ **check** hai: woh pass ho, tabhi aage badho.

**Aapka Cloud Run server:**
```
https://autimate-mcp-559325411060.asia-south1.run.app
```
Service `autimate-mcp` · project `project-5da1a3a3-b570-4755-8f1` · region `asia-south1`

> Code pehle se Cloud Run par chal raha hai (GitHub push = auto deploy), aur saare 9 accounts wahan set hain.
> Ab bas **darwaza kholna** hai aur **har jagah naya address** daalna hai.

⏱️ Kul time: ~20 minute.

---

## Step 1: Service public karo (darwaza kholo) 🚪

Abhi Cloud Run **private** hai: Google login ke bina koi andar nahi aa sakta (claude.ai, doosre AI, Instagram bhi nahi).
Public karne ke baad bhi har kaam ke liye aapki **API key** chahiye. Bina key ke `wrong or missing API key` aata hai.

**Console se (aasaan):**
1. Browser mein kholo: [console.cloud.google.com/run](https://console.cloud.google.com/run?project=project-5da1a3a3-b570-4755-8f1)
2. **autimate-mcp** par click karo.
3. Upar **Security** tab kholo.
4. **Authentication** mein **Allow public access** chuno.
5. **Save** dabao.

**Ya PC se (ek command):**
```bash
gcloud run services add-iam-policy-binding autimate-mcp --region asia-south1 --project project-5da1a3a3-b570-4755-8f1 --member=allUsers --role=roles/run.invoker
```

✅ **Check:** browser mein kholo:
`https://autimate-mcp-559325411060.asia-south1.run.app/health`
→ `{"ok":true}` dikhna chahiye. (Bina key ke bas itna hi dikhta hai. Account ke naam sirf key ke saath.)

✅ **Check 2 (darwaza bina chaabi ke band hai?):**
`https://autimate-mcp-559325411060.asia-south1.run.app/social`
→ `{"error":"wrong or missing API key"}` aana chahiye. 👍

> ❗ Agar error aaye *"One or more users named in the policy do not belong to a permitted customer"*, to project par
> organisation ki policy lagi hai. Console → **IAM & Admin → Organization policies** → *Domain restricted sharing*.
> Ise aap hi badal sakte ho, ya mujhse puchho.

---

## Step 2: Instagram cover (thumbnail) wapas chalu karo 🖼️

Private server se Instagram cover nahi le sakta tha, isliye humne `COVER_LINKS=off` rakha tha. Ab chalu karo:
```bash
gcloud run services update autimate-mcp --region asia-south1 --project project-5da1a3a3-b570-4755-8f1 --update-env-vars COVER_LINKS=on
```
(~1 minute lagta hai: "Done." aane tak ruko.)

✅ **Check:** Console → autimate-mcp → **Revisions** → sabse nayi revision ke **Variables** mein `COVER_LINKS = on`.

---

## Step 3: PC ka `render_client.py` 💻

Kuch nahi karna. ✅ `render_client.py` ab **default Cloud Run** use karta hai, aur khud pehchaan leta hai ki server public hai ya private.

✅ **Check:** is folder (`D:\PYTHON\youtube-mcp`) mein:
```bash
python render_client.py social
```
```bash
python render_client.py channels
```
→ 6 Instagram/Facebook + 3 YouTube, sab `"ok": true`.

> Purane terminal mein `YT_SERVER` set kiya tha to naya terminal kholo, ya `set YT_SERVER=` (khali) chalao.

---

## Step 4: Teeno skills ka address badlo 🎬

Yeh skills video banakar upload karti hain. Teeno files mein **ek line** badalni hai:

| Skill | File |
|---|---|
| Pixel Katha 3D | `C:\Users\KumarMunna\.claude\skills\pixel-katha-3d\config.json` |
| Riddles Pixo | `C:\Users\KumarMunna\.claude\skills\riddles-pixo\config.json` |
| ScieLifeIndia | `C:\Users\KumarMunna\.claude\skills\scielife-india\config.json` |

Har file Notepad / VS Code mein kholo, yeh dhoondo:
```json
"server": "https://youtube-mcp-5wk1.onrender.com",
```
aur badal kar yeh karo:
```json
"server": "https://autimate-mcp-559325411060.asia-south1.run.app",
```
Save karo. (`api_key_file` wali line **mat** chhedo.)

✅ **Check:** teeno files mein `onrender` shabd ab nahi hona chahiye (Ctrl+F se dhoondo).

---

## Step 5: Global CLAUDE.md badlo 📝

File: `C:\Users\KumarMunna\.claude\CLAUDE.md`

Usme yeh line hai:
```
   - Server: https://youtube-mcp-5wk1.onrender.com. The API key is in `D:/PYTHON/youtube-mcp/apikey.txt`.
   - The free server may take about a minute to wake up. `render_client.py channels` lists the connected channels.
```
Badal kar yeh karo:
```
   - Server: https://autimate-mcp-559325411060.asia-south1.run.app (Google Cloud Run). The API key is in `D:/PYTHON/youtube-mcp/apikey.txt`.
   - It may take ~20 seconds to wake up. `render_client.py channels` lists the connected channels.
```
Aur **"If something breaks"** wale hisse mein:
```
then paste the new `<account>.json` into Render → Environment → `YOUTUBE_TOKEN_<ACCOUNT>`.
```
ko badal kar:
```
then put the new `<account>.json` text into Cloud Run → autimate-mcp → Edit & deploy new revision → Variables → `YOUTUBE_TOKEN_<ACCOUNT>`.
```
Aur `Sarvam error: check SARVAM_API_KEY on Render` mein **Render** ko **Cloud Run** kar do.

Upar wale hisse mein bhi do jagah "Render server" likha hai. Dono mein **Render** ko **Cloud Run** kar do:
- `4. **The voice comes from my Render server**` → `my Cloud Run server`
- `5. **Upload ONLY through my Render server**` → `my Cloud Run server`

✅ **Check:** file mein `onrender` ya `Render` sirf wahan bache jahan aap jaanbujh kar rakhna chahte ho.

---

## Step 6: AI connector ka address badlo 🤖

1. [`apikey.txt`](apikey.txt) se apni API key copy karo.
2. Naya address banao (`<API_KEY>` ki jagah key chipkao):
   ```
   https://autimate-mcp-559325411060.asia-south1.run.app/<API_KEY>/mcp
   ```
3. **claude.ai** → Settings → **Connectors** → purana (Render wala) connector → **Remove**.
4. **Add custom connector** → naam (jaise `video-uploader`) → naya address → **Add**.
5. Yahi naya address `C:\Users\KumarMunna\.youtube-mcp\connector_url.txt` mein bhi purane ki jagah save kar do.
6. Doosre AI (Cursor, VS Code…) mein bhi `url` badal do:
   `https://autimate-mcp-559325411060.asia-south1.run.app/mcp` + header `Authorization: Bearer <API_KEY>`

✅ **Check:** claude.ai ki nayi chat mein likho: **"social_accounts tool chalao"** → 6 accounts ✅.
Phir: **"channel_info chalao"** → 3 YouTube channels ✅.

---

## Step 7: Ek asli test 🧪

YouTube par **private** video (koi nahi dekhega):
```bash
python render_client.py upload switch-riddle.mp4 test.json
```
`test.json`:
```json
{"title": "Cloud Run test", "description": "test", "tags": ["test"], "privacy": "private", "account": "riddlespixo", "cover": "cover.jpg"}
```
✅ **Check:** jawab mein `"ok": true` aur `https://youtu.be/...` link. YouTube Studio mein video **private** dikhegi. Baad mein delete kar sakte ho.

> Instagram/Facebook test karna ho to yaad rakho: wahan post **turant public** hoti hai.

---

## Step 8: Render band karo 🛑 (sab ✅ hone ke baad hi)

1. [dashboard.render.com](https://dashboard.render.com) → **youtube-mcp** service.
2. **Settings** → neeche **Suspend Service** → confirm.
   (Suspend = band, lekin settings bachi rehti hain. Kuch gadbad ho to **Resume** se wapas.)
3. ~1 hafte sab theek chale to wahi jagah **Delete Service** kar sakte ho.

✅ **Check:** `https://youtube-mcp-5wk1.onrender.com/health` ab nahi khulta. Aur Step 6 wala claude.ai test phir bhi ✅ (kyunki ab Cloud Run chal raha hai).

> Suspend se pehle Render ke Environment ki values ki zarurat nahi: saare tokens PC par (`instagram.env`, `youtube.env`,
> `apikey.txt`) aur Cloud Run mein pehle se hain.

---

## Step 9: Aage se tokens sirf Cloud Run mein 🔑

Ab Render nahi hai, isliye **har naya / badla token sirf Cloud Run mein** jaata hai.

**Aasaan tarika (Console):**
Cloud Run → **autimate-mcp** → **Edit & deploy new revision** → **Variables & Secrets** → value badlo / **Add variable** → **Deploy**.

**PC se (seedhi value ke liye):**
```bash
gcloud run services update autimate-mcp --region asia-south1 --project project-5da1a3a3-b570-4755-8f1 --update-env-vars "API_KEY=nayi_key"
```

**YouTube token renew (har 7 din, jab tak Google app "Testing" mein hai):**
1. ```bash
   python youtube_mcp.py auth riddlespixo
   ```
2. `C:\Users\KumarMunna\.youtube-mcp\tokens\riddlespixo.json` ka poora text →
   Console → Edit & deploy new revision → Variables → `YOUTUBE_TOKEN_RIDDLESPIXO` → paste → **Deploy**.
3. ```bash
   python render_client.py channels
   ```

**Naya account:** wahi dabbe (`INSTAGRAM_ACCOUNT_<NAAM>`, `FACEBOOK_PAGE_<NAAM>`, `YOUTUBE_TOKEN_<NAAM>`), bas Cloud Run mein.
Naya revision deploy hote hi naya tool aa jaata hai.

---

## Kharcha (cost) 💰

Cloud Run ka free tier har mahine ~2 million requests aur kaafi CPU / memory time deta hai.
Server sirf request ke time chalta hai (min instances = 0). Aapke istemaal (din mein kuch videos) mein kharcha
aam taur par **₹0 ke kareeb** rehta hai. Phir bhi pakka karne ke liye:
Console → **Billing → Budgets & alerts** → budget ₹100 ka alert bana lo. Kharcha badhne par email aayega.

---

## Kuch gadbad? 🧰

| Dikkat | Hal |
|---|---|
| `/health` par 403 | Step 1 nahi hua / save nahi hua. Security tab dobara dekho |
| `wrong or missing API key` | address/header mein key galat. `apikey.txt` se dobara copy |
| claude.ai connector "can't connect" | address ke end mein `/mcp` hai? key beech mein sahi chipki? |
| Pehli request slow | server so raha tha (~20 s). Dobara try |
| Instagram cover nahi laga | Step 2 (`COVER_LINKS=on`) hua? |
| Naya token ke baad bhi purana error | "Deploy" dabaya? Nayi revision bani? (Revisions tab) |
| Wapas Render chahiye | Render → **Resume**, aur `set YT_SERVER=https://youtube-mcp-5wk1.onrender.com` |

Poori detail: [GUIDE.md](GUIDE.md) · aasaan guide: [README.md](README.md)

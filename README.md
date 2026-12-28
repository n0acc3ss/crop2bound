<div align="center">
  <a href="https://n0acc3ss.github.io/crop2bound/">
    <img src="banner_crop2bound.svg" width="720" alt="crop2bound — autocrop images to content bounds" />
  </a>
</div>

> Autocrop images to content bounds · Runs entirely in your browser · Android app available

---

## 🌐 Use the web app — no install needed!

**Open it here → [n0acc3ss.github.io/crop2bound](https://n0acc3ss.github.io/crop2bound/)**

Crop2Bounds is a one-trick pony that does its trick *very* well: it finds where your image's actual content ends and snips away the empty space around it. Perfect for screenshots with too much blank page, product photos floating in white, sprites padded with transparent pixels, or any picture drowning in emptiness. 🎏

Everything happens **inside your browser** — your images never leave your device, and it works fully offline once loaded. No sign-up, no upload, no nonsense.

### ✂️ What you can do with it

- **Batch it!** Toss in as many images as you like — pick, drag-and-drop, or share them straight from your gallery. PNG · WebP · JPG · GIF · BMP · TIFF · AVIF all welcome. 📚
- **Crop to transparency** — trims away transparent edges automatically.
- **Crop to color** — got a white (or any color) background instead of transparency? Pick the color, set a tolerance, and it trims that too. 🎨
- **Padding slider** — keep a little breathing room around your subject, 0–200 px. Exactly how much is up to you.
- **Choose your output** — PNG, WebP, JPG, or just match the input format.
- **🪄 Bonus trick: AI background removal** — optionally load a small on-device AI model (~40 MB, one-time download) and erase backgrounds entirely. Still 100% local, still free.
- **Take your results anywhere** — save each image individually, grab everything as a handy ZIP, copy to clipboard, or share via your device's share sheet. Plus per-image re-trim and Remove-BG touch-ups.

### 🕹️ How it works (30-second version)

1. **Add** your images — nothing is processed yet, take your time.
2. **Configure** — crop mode, padding, format… your images patiently wait as thumbnails.
3. **Press Process** ✨ — change a setting later? Just press again, no re-upload needed.
4. **Save / Share / ZIP** — done!

> 💡 Prefer a native Android experience? The same app ships as an APK — it even shows up in Android's share sheet when you share an image from your gallery. Build instructions are below.

---

## 💻 Use it from the command line

The same trimming power lives in **`crop2bound.py`** — a tiny, zero-setup script (needs only [Pillow](https://pillow.readthedocs.io)) that batch-crops all PNG/WebP images in a folder to their transparency bounds. Works on **Windows, macOS, Linux, and Android (Termux)** from one single file.

```bash
pip install Pillow        # the only dependency

python crop2bound.py                    # interactive: pick folders with your keyboard
python crop2bound.py INPUT_DIR          # crop all PNG/WebP images in place
python crop2bound.py INPUT_DIR -o OUT   # save cropped copies to another folder
python crop2bound.py INPUT_DIR -p 8     # keep an 8px breathing margin around the content
python crop2bound.py INPUT_DIR -r       # ...also trim images inside subfolders
```

- **Pick a folder the comfy way** — no flags needed: you get an arrow-key folder browser in Linux/macOS/Termux terminals, tab-completion on Windows when the optional [questionary](https://pypi.org/project/questionary/) package is installed, and a simple typed-path prompt otherwise. 🧭
- **Batch by default** — every PNG and WebP in the folder gets trimmed in one go; fully transparent images are skipped and reported.
- **Formats are respected** — PNG stays PNG, WebP stays WebP; originals are never touched when you use `-o`. Subfolder layouts are mirrored in the output when you use `-r`.

---

## 🛠️ Building the Android APK (for developers)

### What you get

| Feature | Status |
|---|:---:|
| **Crop to transparency bounds** | ✅ |
| **Crop to color bounds** _(color trim)_ | ✅ |
| **Padding control** | ✅ |
| **Output format select**<br>_(PNG / WebP / JPG / match input)_ | ✅ |
| **Share image TO app**<br>_(from Gallery, Files, etc.)_ | ✅ |
| **Share result OUT**<br>_(Android native share sheet)_ | ✅ |
| **Download options:**<ul><li>per image</li><li>ZIP all processed images</li></ul> | ✅ |
| AI background removal<br>_(optional, on-device)_ | ✅ |

---

### Prerequisites

Install these **once** on your machine:

1. **Node.js 18+** — https://nodejs.org
2. **Android Studio** (latest stable) — https://developer.android.com/studio
   - During install, make sure **Android SDK**, **Android SDK Platform**, and **Android Virtual Device** are checked
3. After Android Studio is installed, set the env variable:
   ```bash
   export ANDROID_SDK_ROOT=$HOME/Library/Android/sdk   # macOS
   export ANDROID_SDK_ROOT=%LOCALAPPDATA%\Android\Sdk  # Windows
   ```

---

### Build steps

### Step 1 — Install dependencies

```bash
cd crop2bounds-android/capacitor-project
npm install
```

### Step 2 — Add Android platform

```bash
npx cap add android
```

This creates the `android/` folder with a full Gradle project.

### Step 3 — Patch AndroidManifest.xml

After `cap add android`, **replace** the generated manifest with the one provided:

```bash
cp ../app/src/main/AndroidManifest.xml android/app/src/main/AndroidManifest.xml
```

This adds the critical **Share intent filter** that makes Crop2Bounds appear in
Android's share sheet when a user shares an image from their Gallery.

### Step 4 — Patch MainActivity.java

```bash
cp ../app/src/main/java/com/crop2bounds/MainActivity.java \
   android/app/src/main/java/com/crop2bounds/app/MainActivity.java
```

This handles the incoming share intent and forwards the content URI to the
web layer via Capacitor's event bridge.

### Step 5 — Copy FileProvider config

```bash
mkdir -p android/app/src/main/res/xml
cp ../app/src/main/res/xml/file_paths.xml \
   android/app/src/main/res/xml/file_paths.xml
```

### Step 6 — Sync web assets

```bash
npx cap sync android
```

### Step 7 — Build the debug APK

```bash
cd android
./gradlew assembleDebug
```

The APK will be at:
```
android/app/build/outputs/apk/debug/app-debug.apk
```

---

### Install on your Android device

### Option A — ADB (USB)

```bash
# Enable "USB debugging" in Android Settings → Developer Options first
adb install android/app/build/outputs/apk/debug/app-debug.apk
```

### Option B — Copy APK

1. Copy `app-debug.apk` to your phone
2. Tap it in Files app
3. Allow "Install unknown apps" when prompted

---

### Workflow

Nothing is processed until you say so — settings never re-render uploaded images behind your back.

1. **Add images** — pick, drop, or share them. They are staged as thumbnails; nothing is processed yet.
2. **Configure** — crop mode, background colour/tolerance, padding, output format, and (optionally) load the AI background-removal model. This panel appears once images are staged.
3. **Process** — press the button to run all staged images. Changing any setting afterwards marks the batch dirty; press again to reprocess with the new settings. No re-upload needed.
4. **Output** — every result has its own Copy / Share / Save buttons and per-image re-trim + Remove BG controls; the toolbar adds ZIP download and Clear all.

The AI model is a one-time download (~40 MB, browser-cached) from step 2. Load it when you want it; it is not required for plain cropping, and each result card decides whether to use it.

---

### How sharing works

```
User opens Gallery → selects image → taps Share
  └─> Android shows share sheet
        └─> "Crop to bounds" (Crop2Bounds) appears
              └─> User taps it
                    └─> MainActivity.handleIntent() fires
                          └─> content:// URI forwarded to JS
                                └─> handleSharedUri() reads file
                                      └─> image is STAGED (not processed yet)
                                            └─> user configures, presses Process
                                                  └─> result card appears
                                                        └─> user taps "↑ Share" or "↓ Save"
```

---

### Build a release APK (for distribution)

To build a signed release APK:

1. Generate a keystore:
   ```bash
   keytool -genkey -v -keystore crop2bounds.keystore \
     -alias crop2bounds -keyalg RSA -keysize 2048 -validity 10000
   ```

2. Add signing config to `android/app/build.gradle`:
   ```groovy
   android {
     signingConfigs {
       release {
         storeFile file('../../crop2bounds.keystore')
         storePassword 'YOUR_STORE_PASSWORD'
         keyAlias 'crop2bounds'
         keyPassword 'YOUR_KEY_PASSWORD'
       }
     }
     buildTypes {
       release {
         signingConfig signingConfigs.release
         minifyEnabled false
       }
     }
   }
   ```

3. Build:
   ```bash
   cd android && ./gradlew assembleRelease
   ```

---

### Project structure

```
crop2bounds-android/
├── capacitor-project/          ← Web app (Capacitor root)
│   ├── index.html              ← The app (crop-only, no BG removal)
│   ├── capacitor.config.json   ← Capacitor config
│   └── package.json            ← npm deps
│
└── app/
    └── src/main/
        ├── AndroidManifest.xml ← Share intent filter
        ├── java/com/crop2bounds/
        │   └── MainActivity.java  ← Intent handler
        └── res/
            ├── xml/file_paths.xml ← FileProvider paths
            └── values/strings.xml
```

---

### Troubleshooting

| Problem | Fix |
|---|---|
| `ANDROID_SDK_ROOT not set` | Export the variable (see Step 0) |
| `gradlew: permission denied` | `chmod +x android/gradlew` |
| Share sheet doesn't show app | Check `<intent-filter>` in manifest; re-install APK |
| White screen on launch | Check `webDir` in capacitor.config.json points to index.html directory |
| Image not loading from share | Ensure `READ_MEDIA_IMAGES` permission granted in Settings |

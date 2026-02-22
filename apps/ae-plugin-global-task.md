# Global Task: After Effects Plugin (Adobe CEP)

**MVP Status (Report):** ✅ Done for MVP: Reading comp + layers (position, scale, rotation, opacity, text, image filePath), writing to temp file, assembling ZIP (JSON + assets), POST to /api/v1/convert with X-API-Key, opening previewUrl, fields for API Base URL and API Key in the panel. Reading keyframes and easing (influence/speed) into JSON export is complete. ⏳ Remaining: Subscription verification via API, Text→Shapes (Create Shapes from Text).

---

## About the "Galika HTML5 Convertor" Project
This is a SaaS platform for the automatic conversion of animated banners from Adobe After Effects into production-ready HTML5/GSAP archives, optimized for strict Google Ads requirements (max file size 150 KB, embedded ClickTag, no unnecessary external requests). 

The main innovation of the project is **AI Refining**. Instead of manually editing code, the user (motion designer) sees a preview of the generated banner in the web interface and, using an AI chat (powered by Claude 3.5 Sonnet), precisely fixes timings, speed curves (easing), and other visual bugs using natural language.

---

## Module Task: AE Plugin (Data Extractor)

**Goal:** Create a custom plugin (CEP extension) for Adobe After Effects that acts as a "magic button" for the designer. The plugin must flawlessly read all necessary data from the timeline, optimize it, and send it to our server. We fundamentally refuse third-party tools like Bodymovin/Lottie to maintain 100% control over the data structure and avoid generating unnecessary bloat (filters, masks, hidden layers) that overweight the banner.

### Key Functionality to Implement:

1. **Interface (CEP Panel / Frontend):**
   - User authorization (subscription verification via our API).
   - "Convert & Publish to Web" button.
   - Progress indication for data collection and server upload.

2. **Timeline Reading (ExtendScript / JSX):**
   - Analyze the active composition (width, height, FPS, duration).
   - Iterate through all visible layers.
   - Read Keyframes for properties: `Position`, `Scale`, `Rotation`, `Opacity`.
   - **Crucially important:** Read speed curves (Bezier Handles / Easing) for each keyframe so the server can later translate them into `CustomEase` for GSAP.

3. **Assets Handling:**
   - **Text:** Automatically convert text layers into vector curves (Shape Layers / SVG) before export to maintain perfect text sharpness in HTML and avoid including heavy font files (`.woff2`).
   - **Images:** Locate paths to the source files of raster images (PNG, JPG) and copy them to a temporary local directory.

4. **Packaging & Communication:**
   - Form our own minimalistic JSON format.
   - Package the JSON and all collected images into a single `.zip` archive (using JS in the CEP panel).
   - Send a `multipart/form-data` POST request to the FastAPI server.
   - Receive the URL of the generated banner from the server and automatically open this link in the user's default browser.
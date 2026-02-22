# How to Test Galika HTML5 Convertor (MVP v1)

This guide will help you step-by-step to start both servers (Backend and Frontend) and test the export of animations from Adobe After Effects.

## 1. Starting the Servers

You need to open **two separate terminal windows** (or tabs).

### Terminal 1: Starting the API Server (FastAPI)
This server receives the `.zip` from the plugin, generates the GSAP code, and serves it to the web app.

1. Navigate to the backend folder:
   ```bash
   cd apps/api-server
   ```
2. Activate the Python virtual environment:
   ```bash
   source .venv/bin/activate
   ```
3. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```
   *Expected output: `Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)`*

### Terminal 2: Starting the Web App (Next.js)
This server is responsible for the dashboard and the banner preview.

1. Navigate to the web app folder:
   ```bash
   cd apps/web-app
   ```
2. Start the development server:
   ```bash
   npm run dev
   ```
   *Expected output: `Ready in ... on http://localhost:3000`*


## 2. Preparing Adobe After Effects

1. **Plugin Installation:** 
   Ensure that the `ae-plugin` folder is installed as a CEP Extension. 
   A quick method for Mac:
   ```bash
   ln -s "/Users/YOUR_USER/Documents/galika-html5-convertor/apps/ae-plugin" "/Library/Application Support/Adobe/CEP/extensions/galika-html5-convertor"
   ```
   *(or by configuring PlayerDebugMode in the registry/plist so AE allows unsigned plugins)*

2. **Open After Effects** and go to `Window > Extensions > Galika HTML5 Convertor`.

## 3. Creating a Test Composition in AE

To test our GSAP parser, create a very simple composition:
1. Create a composition 300x250, with a duration of 5 seconds.
2. Create a Shape Layer (a square) or import an image (e.g., a logo).
3. Expand the `Transform` properties of this layer:
   - Place a keyframe (stopwatch) on the **Position** property at 0 seconds.
   - Move to 2 seconds and move the square (this creates a second keyframe).
   - Place a keyframe on **Opacity** (100%) at 2 seconds.
   - Move to 3 seconds and change **Opacity** to 0% (it will fade out).
4. Leave the composition open and **active** (click on the timeline).

## 4. Conversion Process (Step-by-Step)

1. Open your browser and go to **http://localhost:3000**
2. On the dashboard page, enter:
   - **API Base URL**: `http://127.0.0.1:8000`
   - **API Key**: `test_token_123` *(or any other key you use for testing)*
3. Click **Save & load projects**. You should see an empty list.
4. Go to **After Effects** in the Galika Convertor panel:
   - Enter **the exact same** Base URL (`http://127.0.0.1:8000`) and API Key (`test_token_123`).
5. Click the **Convert to HTML5** button.

### What should happen:
- The plugin will quickly collect the data, pack the ZIP, and send it to `http://127.0.0.1:8000/api/v1/convert`.
- The AE Plugin will receive a response with the `previewUrl` and **automatically open** your browser to a page like `http://localhost:3000/project/8c7e-1234-...`
- On this page, an Iframe will load, inside which your square should animate using GSAP (Move + Fade) exactly as you animated it with keyframes in After Effects!
- You will also see a badge showing the banner's size (e.g., `120 KB (Valid Size)` or `180 KB (Exceeds 150KB Limit!)`).
- Click the **"Download banner.zip"** button to ensure the archive downloads. Inside, you will find `index.html`, `fallback.jpg`, and your optimized images.

## Troubleshooting

- If the banner in the Iframe is completely empty (just a black/white square): open the browser console (F12) and check for errors, such as GSAP syntax issues.
- If the plugin in AE says `Connection refused`: verify that the Python server is running (Terminal 1).

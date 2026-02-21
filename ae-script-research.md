# Adobe CEP & ExtendScript: План Дослідження для HTML5 Конвертора

Цей документ містить напрямки дослідження, ключові слова та готові промпти для глибокого аналізу (Deep Research) технологій створення плагінів для Adobe After Effects.

## Напрямки Дослідження (Roadmap)

Вам потрібно дослідити дві паралельні, але пов'язані технології:

1.  **Adobe CEP (Common Extensibility Platform):** Це "фронтенд" вашого плагіна. Фактично, це браузерне вікно (на базі Chromium/CEF), вбудоване прямо в інтерфейс After Effects. Тут ви пишете звичайний HTML, CSS та JavaScript (можна навіть React або Vue).
2.  **ExtendScript (JSX):** Це "бекенд" плагіна, який спілкується безпосередньо з движком After Effects. Це дуже старий діалект JavaScript (близький до стандарту ES3). Він має повний доступ до таймлайну, композицій, шарів та ключових кадрів.

**Як вони взаємодіють:** Ваш сучасний JS у CEP-панелі викликає функції старого ExtendScript через міст (`CSInterface.evalScript()`). ExtendScript виконує роботу в AE, збирає дані і повертає їх назад у CEP-панель як строку (зазвичай JSON).

---

## Ключові Слова для Google та YouTube

### Для базового розуміння CEP
*   "Adobe CEP extension tutorial"
*   "Create After Effects panel HTML5"
*   "CEP CSInterface guide"
*   "React Adobe CEP extension boilerplate" (якщо хочете писати UI плагіна на React)

### Для вивчення ExtendScript (Найважливіше для нас)
*   "After Effects ExtendScript get keyframes"
*   "AE scripting read layer properties"
*   "ExtendScript iterate through timeline"
*   "AE script export text to shapes" (для нашої фічі перетворення тексту в SVG)
*   "After Effects Scripting Guide PDF" (офіційна документація — ваш головний довідник)

### Для взаємодії та експорту
*   "Adobe CEP evalScript JSON"
*   "After Effects script export images"
*   "CEP extension make HTTP POST request" (як відправити зібраний ZIP на наш Python сервер)

---

## Промпт для Deep Research AI (ChatGPT, Claude, Perplexity)

Скопіюйте цей промпт і вставте його в потужну AI-модель з доступом до інтернету (або використайте його як основу для власного дослідження):

```text
Act as an expert Adobe ExtendScript and CEP (Common Extensibility Platform) developer. I am building a SaaS product that converts Adobe After Effects (.aep) timeline animations into highly optimized HTML5/GSAP web banners (under 150KB for Google Ads). 

Instead of relying on Bodymovin/Lottie, I want to build a custom AE Plugin (CEP panel) that acts as the "extractor". It should read the timeline, extract ONLY the necessary data, package it, and send it to my Python backend.

Please provide a comprehensive technical research report covering the following areas:

1. **Data Extraction (ExtendScript):** How exactly do I iterate through an active Composition and extract the following data for each layer into a JSON structure:
   - Position, Scale, Rotation, Opacity (start and end values).
   - The exact Keyframes and their Easing curves (Bezier handles) for these properties.

2. **Asset Handling:** 
   - How can the script automatically convert all Text layers into Shape layers (vector paths) before extraction?
   - How can I programmatically locate the source files of raster images used in the composition and copy them to a temporary local folder?

3. **CEP to Backend Communication:**
   - How does the modern JS inside the CEP panel trigger the ExtendScript, and how does it receive the large JSON object back?
   - Can the CEP panel (which has access to Node.js) zip the JSON and the copied images into a single `.zip` file?
   - How do I make a standard `multipart/form-data` HTTP POST request from the CEP panel to my external Python server to upload this ZIP?

4. **Boilerplates & Best Practices:** 
   - What are the best modern starter templates (boilerplates) for building a CEP panel in 2024/2025 (preferably using React or Vanilla JS with modern tooling like Vite/Webpack)?
   - What are the major "gotchas" or performance bottlenecks when reading hundreds of keyframes via ExtendScript?

Provide code snippets for the most critical ExtendScript parts (like reading a keyframe's bezier curve) and explain the architecture clearly.
```

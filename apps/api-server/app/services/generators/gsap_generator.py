from typing import List
from app.schemas.ae_export import AECompositionInput, LayerInput

def generate_index_html(comp: AECompositionInput) -> str:
    """Generate HTML5 banner from AECompositionInput using GSAP."""
    w = comp.width
    h = comp.height
    
    html_layers = _build_html_layers(comp.layers)
    gsap_script = _build_gsap_script(comp.layers)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="ad.size" content="width={w},height={h}">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{comp.name}</title>
    <!-- Use Google's official CDN for GSAP to save 70KB (does not count towards 150KB limit) -->
    <script src="https://s0.2mdn.net/ads/studio/cached_libs/gsap_3.11.5_min.js"></script>
    <script type="text/javascript">
        var clickTag = "http://www.google.com";
    </script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ display: flex; justify-content: center; align-items: center; min-height: 100vh; background: #222; overflow: hidden; }}
        #banner {{ 
            width: {w}px; 
            height: {h}px; 
            background: #ffffff; 
            position: relative; 
            overflow: hidden; 
            cursor: pointer; 
            transform-origin: top left;
        }}
        .layer {{
            position: absolute;
            top: 0;
            left: 0;
            transform-origin: center center;
            will-change: transform, opacity;
        }}
        .text-layer {{
            white-space: nowrap;
            /* Placeholder for text styling, normally would come from AE font data */
            font-family: Arial, sans-serif;
            font-size: 24px;
            color: #000;
        }}
        /* Fallback image style */
        .fallback {{
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            display: none;
        }}
        /* Show fallback if no JS */
        noscript .fallback {{
            display: block;
            z-index: 9999;
        }}
    </style>
</head>
<body>
    <div id="banner" onclick="handleClick()">
{html_layers}
        <!-- Fallback Image -->
        <noscript>
            <img class="fallback" src="fallback.jpg" alt="Fallback">
        </noscript>
    </div>
    <script>
        function handleClick() {{
            window.open(window.clickTag || "https://example.com", "_blank");
        }}
        
        // Wait for DOM
        document.addEventListener("DOMContentLoaded", function() {{
            var tl = gsap.timeline({{ defaults: {{ ease: "power1.inOut" }} }});
            
{gsap_script}
            
            // Start polite load: play animation
            tl.play();
        }});
    </script>
</body>
</html>
"""

def _build_html_layers(layers: List[LayerInput]) -> str:
    """Generate absolute positioned div elements for each layer."""
    html = ""
    # Process layers in reverse order so bottom layer in AE is bottom in DOM (first)
    for layer in reversed(layers):
        layer_id = f"layer-{layer.index}"
        
        # Initial styles from first frame (fallback if no GSAP)
        t = layer.transform
        init_x = t.position.value[0] if isinstance(t.position.value, list) else 0
        init_y = t.position.value[1] if isinstance(t.position.value, list) else 0
        init_scale_x = (t.scale.value[0] / 100) if isinstance(t.scale.value, list) else 1
        init_scale_y = (t.scale.value[1] / 100) if isinstance(t.scale.value, list) else 1
        init_rot = t.rotation.value if not isinstance(t.rotation.value, list) else 0
        init_op = (t.opacity.value / 100) if not isinstance(t.opacity.value, list) else 1
        
        # We set initial positions using CSS variables or inline styles so it looks right on frame 0
        style = (
            f"transform: translate({init_x}px, {init_y}px) "
            f"scale({init_scale_x}, {init_scale_y}) "
            f"rotate({init_rot}deg); "
            f"opacity: {init_op};"
        )
        
        if layer.type == 'image' and layer.filePath:
            # Assuming files are extracted to assets/ folder
            filename = layer.filePath.split('/')[-1].split('\\')[-1]
            img_path = f"assets/{filename}"
            html += f'        <img id="{layer_id}" class="layer" src="{img_path}" alt="{layer.name}" style="{style}">\n'
        elif layer.type == 'text' and layer.content:
            html += f'        <div id="{layer_id}" class="layer text-layer" style="{style}">{layer.content}</div>\n'
        else:
            # Solid or placeholder
            html += f'        <div id="{layer_id}" class="layer" style="{style} width: 100px; height: 100px; background: red;"></div>\n'
            
    return html

def _build_gsap_script(layers: List[LayerInput]) -> str:
    """Generate GSAP timeline code from keyframes."""
    script = ""
    
    # AE stores values as percentages for scale and opacity. GSAP uses 0-1 for opacity and 1.0 for scale=100%
    # Position in AE is absolute coordinates which we mapped to translate(x,y).
    
    for layer in layers:
        layer_id = f"#layer-{layer.index}"
        t = layer.transform
        
        script += f"            // Layer: {layer.name}\n"
        
        # We need to build a target object for GSAP for each timeframe
        # In a real scenario we'd group all properties by time, but for MVP we tween each separately
        
        if t.position.animated and t.position.keyframes:
            kfs = sorted(t.position.keyframes, key=lambda k: k.time)
            for i in range(len(kfs) - 1):
                start = kfs[i]
                end = kfs[i+1]
                dur = end.time - start.time
                if isinstance(end.value, list):
                    script += f"            tl.to('{layer_id}', {{ duration: {dur}, x: {end.value[0]}, y: {end.value[1]}, ease: 'power1.inOut' }}, {start.time});\n"
                    
        if t.scale.animated and t.scale.keyframes:
            kfs = sorted(t.scale.keyframes, key=lambda k: k.time)
            for i in range(len(kfs) - 1):
                start = kfs[i]
                end = kfs[i+1]
                dur = end.time - start.time
                if isinstance(end.value, list):
                    script += f"            tl.to('{layer_id}', {{ duration: {dur}, scaleX: {end.value[0]/100.0}, scaleY: {end.value[1]/100.0}, ease: 'power1.inOut' }}, {start.time});\n"
                    
        if t.rotation.animated and t.rotation.keyframes:
            kfs = sorted(t.rotation.keyframes, key=lambda k: k.time)
            for i in range(len(kfs) - 1):
                start = kfs[i]
                end = kfs[i+1]
                dur = end.time - start.time
                val = end.value if not isinstance(end.value, list) else end.value[0]
                script += f"            tl.to('{layer_id}', {{ duration: {dur}, rotation: {val}, ease: 'power1.inOut' }}, {start.time});\n"
                
        if t.opacity.animated and t.opacity.keyframes:
            kfs = sorted(t.opacity.keyframes, key=lambda k: k.time)
            for i in range(len(kfs) - 1):
                start = kfs[i]
                end = kfs[i+1]
                dur = end.time - start.time
                val = end.value if not isinstance(end.value, list) else end.value[0]
                script += f"            tl.to('{layer_id}', {{ duration: {dur}, opacity: {val/100.0}, ease: 'power1.inOut' }}, {start.time});\n"
                
    return script
